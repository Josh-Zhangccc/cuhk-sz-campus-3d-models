#!/usr/bin/env python3
"""Static + media + baseline verification for the Fullset Atlas deliverables.

Checks (all read-only):
  * every local href/src/poster in index.html resolves; no external/network resources
  * required sections, content images, video/source/poster counts
  * facts in data/fullset.json against stats-full.json / lod-report-full.json and disk
  * all 16 media files (PIL images, ffprobe + full ffmpeg decode for videos)
  * local Markdown links in README.md / REPORT.md
  * work/fullset/baseline.sha256 via sha256sum -c
  * the headless-Chrome ?selftest=1 capture and video metadata-load capture

Writes work/fullset/page/page-verify.json. Exit code 1 on any failure.
Run after: build_page.py, build_docs.py, verify_page.mjs.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from collections import Counter
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

from PIL import Image

from common import (
    CAMPUSES,
    FULLSET,
    HERE,
    ROOT,
    WORK,
    fmt_int,
    load_json,
    probe_video,
    sha256_file,
)

HTML_PATH = FULLSET / "index.html"
DATA_PATH = FULLSET / "data" / "fullset.json"
QA_PATH = FULLSET / "data" / "qa-status.json"
README_PATH = FULLSET / "README.md"
REPORT_PATH = FULLSET / "REPORT.md"
OUT = HERE / "page-verify.json"
QA_EVIDENCE = WORK / "qa" / "qa.json"

REQUIRED_IDS = ["top", "lower", "middle", "upper", "results", "files", "limits", "qa"]

faillog: list[str] = []


def check(checks: list, name: str, ok: bool, detail="") -> bool:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})
    if not ok:
        faillog.append(f"{name}: {detail}")
    return bool(ok)


def is_local_ref(value: str) -> bool:
    value = value.strip()
    if not value:
        return False
    if value.startswith("#"):
        return False
    if re.match(r"^(data:|blob:|mailto:|tel:|javascript:)", value, re.I):
        return False
    return True


def is_external_ref(value: str) -> bool:
    value = value.strip()
    if not value:
        return False
    if re.match(r"^(data:|blob:|mailto:|tel:|javascript:|#)", value, re.I):
        return False
    if value.startswith("//") or re.match(r"^https?:", value, re.I):
        return True
    return False


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.body_attrs = {}
        self.title_parts = []
        self._in_title = False
        self._in_style = False
        self._in_script = False
        self.css_chunks: list[str] = []
        self.text_parts: list[str] = []
        self.references: list[tuple[str, str]] = []
        self.images: list[dict] = []
        self.videos: list[dict] = []
        self.sources: list[dict] = []
        self.anchors: list[dict] = []
        self.forbidden_tags: list[str] = []
        self.meta_refresh: list[str] = []

    @staticmethod
    def _parse_srcset(value: str) -> list[str]:
        out = []
        for part in value.split(","):
            item = part.strip().split()
            if item:
                out.append(item[0])
        return out

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        attr = {key.lower(): value for key, value in attrs if value is not None}
        if "id" in attr:
            self.ids.add(attr["id"])
        if tag == "body":
            self.body_attrs = attr
        if tag == "title":
            self._in_title = True
        if tag == "style":
            self._in_style = True
        if tag == "script":
            self._in_script = True
        if tag in ("iframe", "object", "embed"):
            self.forbidden_tags.append(tag)
        if tag == "meta" and attr.get("http-equiv", "").lower() == "refresh":
            self.meta_refresh.append(attr.get("content", ""))
        if tag in ("img", "video", "source", "a", "link"):
            for name in ("src", "href", "poster"):
                if name in attr and attr[name] is not None:
                    self.references.append((f"{tag}[{name}]", attr[name]))
            if "srcset" in attr:
                for value in self._parse_srcset(attr["srcset"]):
                    self.references.append((f"{tag}[srcset]", value))
        if "style" in attr:
            self.css_chunks.append(attr["style"])
        if tag == "img":
            self.images.append({"src": attr.get("src"), "skip": "data-selftest-skip" in attr, "alt": attr.get("alt", "")})
        elif tag == "video":
            self.videos.append({"poster": attr.get("poster"), "src": attr.get("src")})
        elif tag == "source":
            self.sources.append({"src": attr.get("src"), "type": attr.get("type")})
        elif tag == "a":
            self.anchors.append({"href": attr.get("href")})

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag == "title":
            self._in_title = False
        if tag == "style":
            self._in_style = False
        if tag == "script":
            self._in_script = False

    def handle_data(self, data):
        if self._in_style:
            self.css_chunks.append(data)
        elif self._in_script:
            return
        elif self._in_title:
            self.title_parts.append(data)
            self.text_parts.append(data)
        else:
            self.text_parts.append(data)


def css_external_refs(css: str) -> list[str]:
    refs = []
    for match in re.finditer(r"@import\s+(?:url\()?\s*['\"]?([^;'\")\s]+)", css, re.I):
        if is_external_ref(match.group(1)):
            refs.append("@import " + match.group(1))
    for match in re.finditer(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", css, re.I):
        value = match.group(1).strip()
        if is_external_ref(value):
            refs.append("url(" + value + ")")
    return refs


def resolve_local(value: str) -> Path:
    raw = value.strip()
    raw = raw.split("#", 1)[0].split("?", 1)[0]
    raw = unquote(raw)
    return (FULLSET / raw).resolve()


def scan_html() -> dict:
    html = HTML_PATH.read_text(encoding="utf-8")
    parser = PageParser()
    parser.feed(html)
    parser.close()

    local_refs = {}
    external = []
    for source, value in parser.references:
        if is_external_ref(value):
            external.append(f"{source}={value}")
        if is_local_ref(value):
            resolved = resolve_local(value)
            local_refs.setdefault(str(resolved), {"refs": set(), "exists": resolved.exists()})
            local_refs[str(resolved)]["refs"].add(value)
    # URL-like things inside inline CSS.
    css = "\n".join(parser.css_chunks)
    for ref in css_external_refs(css):
        external.append("css:" + ref)
    for chunk in parser.meta_refresh:
        if re.search(r"https?://", chunk):
            external.append("meta-refresh=" + chunk)

    # srcset values could be external too; covered above.
    content_images = [img for img in parser.images if img["src"] and not img["skip"]]
    poster_refs = [v["poster"] for v in parser.videos if v.get("poster")]
    forbidden_tokens = [
        "DESIGN MOCK", "MOCK_BANNER", "is-pending", "待生成", "{{", "}}", "17,960", "5,315",
        "待独立 QA", "QA 尚未", "尚未执行", "占位", "placeholder", "pending",
    ]
    forbidden_found = [token for token in forbidden_tokens if token in html]
    for token in ("garden", "下园", "中园", "上园"):
        if token.lower() in html.lower():
            forbidden_found.append(token)

    text = " ".join(parser.text_parts)
    text = re.sub(r"\s+", " ", text)

    local_list = [
        {"path": key, "refs": sorted(value["refs"]), "exists": value["exists"]}
        for key, value in sorted(local_refs.items())
    ]
    missing_local = [item for item in local_list if not item["exists"]]

    required_attr = parser.body_attrs.get("data-selftest-required", "top,lower,middle,upper,results,files,limits")
    required = [part.strip() for part in required_attr.split(",") if part.strip()]
    missing_sections = [section for section in required if section not in parser.ids]
    min_images = int(parser.body_attrs.get("data-selftest-min-images", "7"))
    title = "".join(parser.title_parts).strip()

    # Numbers/strings that the page must state (derived from the authoritative stats).
    must_contain = [
        "三院全量优化 + Atlas",
        "11,892", "5,250", "616", "17,887", "12,021", "5,866", "5,370", "625",
        "6,385", "99.1759%", "99.7930%", "99.9400%", "88.2162%",
        "5,625", "2,553", "309", "2,593", "312", "8,530",
        "2,924", "954", "102", "994", "105", "4,023",
        "3,343", "1,743", "205", "1,783", "208", "5,334",
        "5,435", "633", "99.0%", "8,032,779,988", "5,446,047,036",
        "1,523,739,352", "3,378,910,640", "3,130,129,996",
        "2,821,943", "1,346,758", "1,739,113",
        "24,519", "19,336", "21,367", "47,964", "16,796", "34,490",
        "PASS WITH FINDINGS", "764", "558", "184", "187", "142", "F1", "F2", "7/7",
    ]
    missing_text = [token for token in must_contain if token not in text]

    reference_targets = sorted({ref for source, ref in parser.references if is_local_ref(ref)})
    content_img_sources = sorted({img["src"] for img in content_images})
    poster_sources = sorted(set(poster_refs))
    video_sources = sorted({source["src"] for source in parser.sources if source.get("src")})
    video_src_attr = sorted({video["src"] for video in parser.videos if video.get("src")})

    return {
        "title": title,
        "html_bytes": len(html.encode("utf-8")),
        "references": {
            "all_attributes": len(parser.references),
            "unique_local_refs": len(local_list),
            "local_refs": local_list,
            "missing_local": missing_local,
            "local_paths": sorted(local_refs.keys()),
        },
        "external_resources": sorted(set(external)),
        "body_attrs": parser.body_attrs,
        "required_ids": required,
        "missing_sections": missing_sections,
        "ids": sorted(parser.ids),
        "images": {
            "img_tags": len(parser.images),
            "content_images": len(content_images),
            "min_images": min_images,
            "content_sources": content_img_sources,
            "skipped": [img for img in parser.images if img["skip"]],
        },
        "videos": {
            "video_tags": len(parser.videos),
            "sources": video_sources,
            "video_src_attr": video_src_attr,
            "posters": poster_sources,
        },
        "anchors": len(parser.anchors),
        "forbidden_found": sorted(set(forbidden_found)),
        "missing_required_text": missing_text,
        "forbidden_tags": sorted(set(parser.forbidden_tags)),
        "meta_refresh": parser.meta_refresh,
    }


def scan_docs() -> dict:
    docs = {"files": {}, "missing_links": [], "external_links": [], "checked": 0}
    for path in (README_PATH, REPORT_PATH):
        if not path.is_file():
            docs["files"][path.name] = {"exists": False, "bytes": 0, "sha256": None}
            continue
        text = path.read_text(encoding="utf-8")
        docs["files"][path.name] = {
            "exists": True,
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }
        links = re.findall(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text)
        for target in links:
            if target.startswith("#"):
                continue
            if is_external_ref(target):
                docs["external_links"].append(f"{path.name}: {target}")
                continue
            docs["checked"] += 1
            if target.startswith("data:"):
                continue
            resolved = resolve_local(target)
            if not resolved.exists():
                docs["missing_links"].append({"doc": path.name, "href": target, "resolved": str(resolved)})
    return docs


def verify_data(checks: list) -> dict:
    if not DATA_PATH.is_file() or not QA_PATH.is_file():
        check(checks, "data files exist", False, "missing data/fullset.json or data/qa-status.json")
        return {}
    data = load_json(DATA_PATH)
    qa = load_json(QA_PATH)
    check(checks, "qa-status verdict", qa.get("status") == "passed_with_findings"
          and qa.get("qa_passed") is True and qa.get("verdict") == "PASS WITH FINDINGS",
          f"status={qa.get('status')!r} verdict={qa.get('verdict')!r} qa_passed={qa.get('qa_passed')!r}")
    qa_checks = qa.get("checks", {})
    check(checks, "qa-status check counts",
          qa_checks.get("total_scripted_checks") == 764 and qa_checks.get("total_failed") == 0
          and qa_checks.get("scene_reopen", {}).get("lower") == 184
          and qa_checks.get("scene_reopen", {}).get("middle") == 187
          and qa_checks.get("scene_reopen", {}).get("upper") == 187
          and qa_checks.get("media", {}).get("total") == 64
          and qa_checks.get("page_docs_selftests", {}).get("total") == 142,
          json.dumps(qa_checks, ensure_ascii=False)[:400])
    findings = qa.get("findings", [])
    check(checks, "qa-status accepted findings",
          len(findings) == 2 and [f.get("id") for f in findings] == ["F1", "F2"]
          and all(f.get("severity") == "low" and f.get("blocking") is False and f.get("accepted") is True
                  and f.get("status") == "accepted_by_lead" and f.get("accepted_on") == "2026-12-23"
                  for f in findings),
          json.dumps(findings, ensure_ascii=False)[:400])
    check(checks, "qa-status baseline/source 7/7",
          qa.get("baseline_integrity", {}).get("baseline_files_ok") == 7
          and qa.get("baseline_integrity", {}).get("source_files_ok") == 7,
          json.dumps(qa.get("baseline_integrity", {}), ensure_ascii=False))
    check(checks, "qa-status report paths",
          qa.get("report_paths", {}).get("markdown") == "work/fullset/qa/QA.md"
          and qa.get("report_paths", {}).get("json") == "work/fullset/qa/qa.json", "")
    check(checks, "qa-status data block matches qa-status.json", data.get("qa") == qa, "")
    if QA_EVIDENCE.is_file():
        qev = load_json(QA_EVIDENCE)
        check(checks, "qa-status derived from qa.json verdict",
              qev.get("verdict") == qa.get("verdict")
              and qev.get("checks", {}).get("total_scripted_checks") == qa_checks.get("total_scripted_checks")
              and qev.get("blocking_failures") == [], "")
        check(checks, "qa-status coverage matches QA recomputation",
              all(abs(float(qa.get("coverage_recomputed", {}).get(c, -1))
                      - float(qev["campuses"][c]["full"]["coverage_percent"])) < 1e-9 for c in CAMPUSES), "")
        check(checks, "qa-status page selftest matches QA capture",
              qev.get("page_summary", {}).get("selftest_title") == qa.get("page_selftest", {}).get("title")
              and qev.get("page_summary", {}).get("selftest", {}).get("localResources")
              == qa.get("page_selftest", {}).get("localResources"), "")
        check(checks, "qa-status accepted findings exist in qa.json",
              sorted(f.get("id") for f in qev.get("findings", [])) == ["F1", "F2"], "")
    else:
        check(checks, "qa.json evidence exists", False, str(QA_EVIDENCE))

    for campus in CAMPUSES:
        stats = load_json(FULLSET / campus / "stats-full.json")
        report = load_json(FULLSET / campus / "lod-report-full.json")
        c = data["campuses"][campus]
        counts = c["counts"]
        checks_expected = {
            "base_assets": stats["base"]["object_counts"]["lod0_objects"],
            "exc": stats["triage"]["reasons"].get("exc_kept", 0),
            "below64": stats["triage"]["reasons"].get("below_fullset_lod1_min_triangles_64", 0),
            "ge64": report["targets"]["lod1_targets"],
            "ge10k": report["targets"]["lod2_targets"],
            "existing_lod1": stats["base"]["object_counts"]["lod1_objects"],
            "existing_lod2": stats["base"]["object_counts"]["lod2_objects"],
            "new_lod1": stats["full"]["object_counts"]["new_lod1_objects"],
            "new_lod2": stats["full"]["object_counts"]["new_lod2_objects"],
            "lod1_failures": report["new_lod_counts"]["lod1_failures"],
            "lod2_failures": report["new_lod_counts"]["lod2_failures"],
            "lod1_total": stats["full"]["object_counts"]["lod1_objects_total"],
            "lod2_total": stats["full"]["object_counts"]["lod2_objects_total"],
            "objects_baseline": stats["base"]["object_counts"]["objects_total"],
            "objects_full": stats["full"]["object_counts"]["objects_total"],
            "triage_changed": stats["triage"].get("lod0_objects_with_changed_triage_fields", 0),
            "bbox_retry": int(stats.get("protected_bbox_retry", {}).get("accepted_objects", 0)),
        }
        for key, expected in checks_expected.items():
            check(checks, f"data {campus}.{key}", counts.get(key) == expected, f"{counts.get(key)!r} == {expected!r}")
        cov = stats["full"]["coverage"]
        check(checks, f"data {campus}.coverage numerator",
              c["coverage"]["numerator"] == cov["numerator_lod0_triangles_with_lod1"], "")
        check(checks, f"data {campus}.coverage denominator",
              c["coverage"]["denominator"] == cov["denominator_non_exc_lod0_triangles"], "")
        check(checks, f"data {campus}.coverage ratio",
              abs(c["coverage"]["percent"] - cov["percent"]) < 1e-9,
              f"{c['coverage']['percent']} vs {cov['percent']}")
        check(checks, f"data {campus}.coverage formula",
              abs(100.0 * cov["numerator_lod0_triangles_with_lod1"] / cov["denominator_non_exc_lod0_triangles"] - cov["percent"]) < 0.0001,
              "numerator/denominator*100")
        check(checks, f"data {campus}.lod2 target coverage",
              abs(c["coverage"]["lod2_target_coverage_percent"] - cov["lod2_target_coverage_percent"]) < 1e-9, "")

        # File hashes/sizes in data vs disk and stats.
        for key, filename in (("blend", None), ("manifest", "manifest-full.csv"),
                              ("stats", "stats-full.json"), ("report", "lod-report-full.json")):
            entry = c["files"][key]
            path = FULLSET / entry["path"]
            check(checks, f"data {campus}.{key} exists", path.is_file(), entry["path"])
            if path.is_file():
                check(checks, f"data {campus}.{key} bytes",
                      entry["bytes"] == path.stat().st_size,
                      f"{entry['bytes']} vs {path.stat().st_size}")
                # Do not re-hash multi-GB .blend files here (QA reopens them);
                # manifest/stats/reports are cheap and are re-hashed on disk.
                if key != "blend":
                    check(checks, f"data {campus}.{key} sha256",
                          entry["sha256"] == sha256_file(path), entry["sha256"])
            if key == "blend":
                check(checks, f"data {campus}.blend bytes vs stats",
                      entry["bytes"] == stats["full"]["blend"]["bytes"], "")
                check(checks, f"data {campus}.blend sha vs stats",
                      entry["sha256"] == stats["full"]["blend"]["sha256"], "")
            if key == "manifest":
                check(checks, f"data {campus}.manifest bytes vs stats",
                      entry["bytes"] == stats["full"]["manifest"]["bytes"], "")
                check(checks, f"data {campus}.manifest sha vs stats",
                      entry["sha256"] == stats["full"]["manifest"]["sha256"], "")

        # Failures derived from the report.
        def classify(reason: str) -> str:
            if "tri_cap" in reason:
                return "tri_cap"
            if "bbox_drift" in reason:
                return "bbox_drift"
            if "normals" in reason:
                return "normals"
            return "other"

        for lod, key in ((1, "reasons_lod1"), (2, "reasons_lod2")):
            counter = Counter(classify(item.get("reason", "")) for item in report["failures"] if item.get("lod") == lod)
            check(checks, f"data {campus}.{key}", dict(counter) == c["failures"][key],
                  f"{dict(counter)} vs {c['failures'][key]}")
        check(checks, f"data {campus}.failure ids",
              len(c["failures"]["lod1_asset_ids"]) == checks_expected["lod1_failures"]
              and len(c["failures"]["lod2_asset_ids"]) == checks_expected["lod2_failures"], "")
        check(checks, f"data {campus}.builder pipeline ok", stats["validation"]["all_checks_ok"] is True,
              f"{stats['validation']['check_count']} checks")
        check(checks, f"data {campus}.baseline flag", stats["baseline_integrity"]["all_files_unchanged"] is True, "")

    totals = data["totals"]
    summed = {
        "base_assets": sum(data["campuses"][c]["counts"]["base_assets"] for c in CAMPUSES),
        "exc": sum(data["campuses"][c]["counts"]["exc"] for c in CAMPUSES),
        "below64": sum(data["campuses"][c]["counts"]["below64"] for c in CAMPUSES),
        "ge64": sum(data["campuses"][c]["counts"]["ge64"] for c in CAMPUSES),
        "ge10k": sum(data["campuses"][c]["counts"]["ge10k"] for c in CAMPUSES),
        "existing_lod1": sum(data["campuses"][c]["counts"]["existing_lod1"] for c in CAMPUSES),
        "existing_lod2": sum(data["campuses"][c]["counts"]["existing_lod2"] for c in CAMPUSES),
        "new_lod1": sum(data["campuses"][c]["counts"]["new_lod1"] for c in CAMPUSES),
        "new_lod2": sum(data["campuses"][c]["counts"]["new_lod2"] for c in CAMPUSES),
        "lod1_failures": sum(data["campuses"][c]["counts"]["lod1_failures"] for c in CAMPUSES),
        "lod2_failures": sum(data["campuses"][c]["counts"]["lod2_failures"] for c in CAMPUSES),
        "lod1_total": sum(data["campuses"][c]["counts"]["lod1_total"] for c in CAMPUSES),
        "lod2_total": sum(data["campuses"][c]["counts"]["lod2_total"] for c in CAMPUSES),
        "objects_baseline": sum(data["campuses"][c]["counts"]["objects_baseline"] for c in CAMPUSES),
        "objects_full": sum(data["campuses"][c]["counts"]["objects_full"] for c in CAMPUSES),
    }
    for key, value in summed.items():
        check(checks, f"data total {key}", totals.get(key) == value, f"{totals.get(key)!r} == {value!r}")
    check(checks, "data total coverage min",
          abs(totals["coverage_min_percent"] - min(data["campuses"][c]["coverage"]["percent"] for c in CAMPUSES)) < 1e-9, "")
    check(checks, "data total new LOD1", totals["new_lod1"] == 5250, "")
    check(checks, "data total new LOD2", totals["new_lod2"] == 616, "")
    check(checks, "data total objects", totals["objects_full"] == 17887, "")
    check(checks, "data media count", data["media_totals"]["count"] == 16, "")
    check(checks, "data media files", len(data["media"]) == 16, "")
    check(checks, "data shared max group", data["totals"]["shared_mesh"]["max_shared_group"] == 57,
          str(data["totals"]["shared_mesh"]["max_shared_group"]))
    check(checks, "data shared largest groups",
          data["totals"]["shared_mesh"]["lod1"]["largest_shared_group"] == 57
          and data["totals"]["shared_mesh"]["lod2"]["largest_shared_group"] == 57, "")
    check(checks, "data baseline", data["baseline_integrity"]["all_files_unchanged"] is True, "")
    return data


def verify_media(checks: list, data: dict) -> dict:
    result = {"items": [], "images_verified": 0, "videos_verified": 0, "decode": []}
    for entry in data.get("media", []):
        path = FULLSET / entry["path"]
        if not path.is_file():
            check(checks, f"media exists {entry['path']}", False, "missing")
            continue
        size_ok = path.stat().st_size == entry["bytes"]
        hash_ok = sha256_file(path) == entry["sha256"]
        check(checks, f"media {entry['path']} bytes", size_ok, f"{entry['bytes']} vs {path.stat().st_size}")
        check(checks, f"media {entry['path']} sha256", hash_ok, "")
        if entry["kind"] == "orbit":
            probe = probe_video(path)
            streams = probe.get("streams", [])
            video = [s for s in streams if s.get("codec_type") == "video"]
            audio = [s for s in streams if s.get("codec_type") == "audio"]
            meta_ok = (
                len(video) == 1 and len(audio) == 0
                and int(video[0]["width"]) == 1600 and int(video[0]["height"]) == 900
                and video[0]["codec_name"] == "h264" and video[0]["pix_fmt"] == "yuv420p"
                and video[0]["r_frame_rate"] == "24/1" and int(video[0]["nb_frames"]) == 240
                and abs(float(video[0].get("duration", 0)) - 10.0) < 0.01
            )
            check(checks, f"media video metadata {entry['path']}", meta_ok, str(video[:1])[:200])
            proc = subprocess.run(
                ["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-f", "null", "-"],
                capture_output=True, text=True, timeout=180,
            )
            decode_ok = proc.returncode == 0 and not proc.stderr.strip()
            check(checks, f"media full ffmpeg decode {entry['path']}", decode_ok,
                  f"rc={proc.returncode} stderr={proc.stderr.strip()[:200]}")
            result["decode"].append({
                "path": entry["path"], "ok": decode_ok, "returncode": proc.returncode,
                "stderr": proc.stderr.strip()[:500],
            })
            result["videos_verified"] += 1
        else:
            try:
                with Image.open(path) as image:
                    image.verify()
                with Image.open(path) as image:
                    width, height = image.size
                meta_ok = (width, height) == (entry["width"], entry["height"])
            except Exception as exc:  # noqa: BLE001
                meta_ok = False
                width = height = None
                result["items"].append({"path": entry["path"], "error": str(exc)})
            check(checks, f"media image metadata {entry['path']}", meta_ok,
                  f"{width}x{height} expected {entry['width']}x{entry['height']}")
            result["images_verified"] += 1
        result["items"].append({
            "path": entry["path"], "kind": entry["kind"], "bytes": entry["bytes"],
            "size_ok": size_ok, "sha_ok": hash_ok,
        })
    return result


def verify_baseline(checks: list) -> dict:
    proc = subprocess.run(
        ["sha256sum", "-c", "work/fullset/baseline.sha256"],
        cwd=str(ROOT), capture_output=True, text=True,
    )
    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    ok_lines = [line for line in lines if line.endswith(": OK")]
    result = {
        "command": "sha256sum -c work/fullset/baseline.sha256",
        "returncode": proc.returncode,
        "files_checked": len(lines),
        "ok_count": len(ok_lines),
        "lines": lines,
        "stderr": proc.stderr.strip(),
    }
    check(checks, "baseline sha256sum -c", proc.returncode == 0 and len(ok_lines) == 7,
          f"rc={proc.returncode} ok={len(ok_lines)}/{len(lines)}")
    return result


def main() -> int:
    checks: list[dict] = []
    html_exists = HTML_PATH.is_file()
    if not html_exists:
        check(checks, "index.html exists", False, str(HTML_PATH))
        OUT.write_text(json.dumps({"schema": "fullset-page-verify/1.0", "passed": False, "failures": faillog}, ensure_ascii=False, indent=2) + "\n")
        return 1

    static = scan_html()
    check(checks, "index title present", bool(static["title"]), static["title"])
    check(checks, "external resources", not static["external_resources"], str(static["external_resources"]))
    check(checks, "local references resolve", not static["references"]["missing_local"],
          str(static["references"]["missing_local"])[:600])
    check(checks, "required ids", not static["missing_sections"], f"missing={static['missing_sections']}")
    check(checks, "all content image counts", static["images"]["content_images"] >= static["images"]["min_images"],
          f"{static['images']['content_images']} >= {static['images']['min_images']}")
    check(checks, "three video elements", static["videos"]["video_tags"] == 3, str(static["videos"]["video_tags"]))
    check(checks, "three video sources", len(static["videos"]["sources"]) == 3, str(static["videos"]["sources"]))
    check(checks, "three video posters", len(static["videos"]["posters"]) == 3, str(static["videos"]["posters"]))
    check(checks, "forbidden placeholders/targets absent", not static["forbidden_found"], str(static["forbidden_found"]))
    check(checks, "expected facts present in visible text", not static["missing_required_text"],
          str(static["missing_required_text"]))
    check(checks, "no embedded frames", not static["forbidden_tags"], str(static["forbidden_tags"]))
    check(checks, "no meta refresh", not static["meta_refresh"], str(static["meta_refresh"]))

    data = verify_data(checks)
    media = verify_media(checks, data) if data else {"items": [], "images_verified": 0, "videos_verified": 0}
    docs = scan_docs()
    check(checks, "README.md and REPORT.md exist", all(v["exists"] for v in docs["files"].values()),
          str({k: v["exists"] for k, v in docs["files"].items()}))
    check(checks, "doc local links resolve", not docs["missing_links"], str(docs["missing_links"])[:600])
    check(checks, "doc external links", not docs["external_links"], str(docs["external_links"])[:400])

    # Page media references are all verified media files.
    media_names = {entry["path"] for entry in data.get("media", [])} if data else set()
    referenced = set(static["images"]["content_sources"]) | set(static["videos"]["posters"]) | set(static["videos"]["sources"])
    check(checks, "page media refs in media manifest", referenced <= media_names,
          str(sorted(referenced - media_names)))

    # The page must link every major deliverable (12 campus files, 16 media files,
    # both docs and both data files). This is a superset of the loaded media refs.
    linked_paths = set(static["references"]["local_paths"])
    required_links = []
    if data:
        for campus in CAMPUSES:
            for key in ("blend", "manifest", "stats", "report"):
                required_links.append((FULLSET / data["campuses"][campus]["files"][key]["path"]).resolve())
        for entry in data.get("media", []):
            required_links.append((FULLSET / entry["path"]).resolve())
    required_links += [DATA_PATH.resolve(), QA_PATH.resolve(), README_PATH.resolve(), REPORT_PATH.resolve()]
    missing_links = [str(path) for path in required_links if str(path) not in linked_paths]
    check(checks, "page links every major deliverable", not missing_links,
          str(missing_links)[:800])

    # Chrome selftest + video metadata-load captures.
    selftest_path = HERE / "selftest-result.json"
    media_load_path = HERE / "media-load.json"
    selftest = None
    selftest_summary = {}
    if selftest_path.is_file():
        selftest = load_json(selftest_path)
        result = selftest.get("result") or {}
        current_sha = sha256_file(HTML_PATH)
        current = selftest.get("indexSha256") == current_sha
        basic = (
            selftest.get("title") == "FULLSET_SELFTEST_PASS"
            and result.get("passed") is True
            and current
        )
        check(checks, "Chrome selftest", basic,
              f"title={selftest.get('title')!r} passed={result.get('passed')!r} current_sha={current}")
        check(checks, "Chrome selftest no external resources", result.get("externalResources") == [], str(result.get("externalResources")))
        check(checks, "Chrome selftest no broken images", result.get("brokenImages") == [], str(result.get("brokenImages")))
        check(checks, "Chrome selftest no missing sections", result.get("missingSections") == [], str(result.get("missingSections")))
        check(checks, "Chrome selftest no missing campus media", result.get("missingCampusMedia") == [], str(result.get("missingCampusMedia")))
        check(checks, "Chrome selftest images", result.get("images") == 7, str(result.get("images")))
        check(checks, "Chrome selftest videos/posts", result.get("videos") == 3 and result.get("posters") == 3,
              f"videos={result.get('videos')} posters={result.get('posters')}")
        selftest_summary = {
            "title": selftest.get("title"),
            "passed": result.get("passed"),
            "images": result.get("images"),
            "posters": result.get("posters"),
            "videos": result.get("videos"),
            "externalResources": result.get("externalResources"),
            "brokenImages": result.get("brokenImages"),
            "missingSections": result.get("missingSections"),
            "missingCampusMedia": result.get("missingCampusMedia"),
            "index_sha_matches": current,
        }
    else:
        check(checks, "Chrome selftest capture exists", False, "work/fullset/page/selftest-result.json missing")

    media_load = None
    media_load_ok = False
    if media_load_path.is_file():
        media_load = load_json(media_load_path)
        videos = media_load.get("videos", [])
        media_load_ok = bool(media_load.get("ok")) and len(videos) == 3 and all(v.get("ok") for v in videos)
        check(checks, "Chrome video metadata loads", media_load_ok,
              json.dumps(videos, ensure_ascii=False)[:600])
    else:
        check(checks, "Chrome video metadata capture exists", False, "work/fullset/page/media-load.json missing")

    baseline = verify_baseline(checks)

    passed = not faillog
    page_file_hashes = {}
    for path in (HTML_PATH, README_PATH, REPORT_PATH, DATA_PATH, QA_PATH):
        if path.is_file():
            raw = path.read_bytes()
            page_file_hashes[str(path.relative_to(FULLSET))] = {
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
    result = {
        "schema": "fullset-page-verify/1.0",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "generated_by": "work/fullset/page/verify_page.py",
        "index": {
            "path": "deliverables/fullset/index.html",
            "bytes": HTML_PATH.stat().st_size,
            "sha256": sha256_file(HTML_PATH),
        },
        "page_files": page_file_hashes,
        "static": {
            "title": static["title"],
            "html_bytes": static["html_bytes"],
            "external_resources": static["external_resources"],
            "local_references": {
                "unique": static["references"]["unique_local_refs"],
                "all_attributes": static["references"]["all_attributes"],
                "missing": static["references"]["missing_local"],
                "items": static["references"]["local_refs"],
            },
            "required_ids": static["required_ids"],
            "missing_sections": static["missing_sections"],
            "content_images": static["images"]["content_images"],
            "img_tags": static["images"]["img_tags"],
            "video_tags": static["videos"]["video_tags"],
            "video_sources": static["videos"]["sources"],
            "video_posters": static["videos"]["posters"],
            "forbidden_found": static["forbidden_found"],
            "missing_required_text": static["missing_required_text"],
        },
        "data": {
            "schema": data.get("schema") if data else None,
            "totals": data.get("totals") if data else None,
            "media_count": data.get("media_totals", {}).get("count") if data else None,
        },
        "media": media,
        "docs": docs,
        "baseline": baseline,
        "selftest": selftest_summary,
        "media_load": media_load,
        "checks": checks,
        "failures": faillog,
        "passed": passed,
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"verify_page: {'PASS' if passed else 'FAIL'}  checks={len(checks)} failures={len(faillog)}")
    if faillog:
        for item in faillog[:40]:
            print("  FAIL:", item)
    else:
        print(
            "  local refs:", static["references"]["unique_local_refs"],
            "| local attrs:", static["references"]["all_attributes"],
            "| images:", static["images"]["content_images"],
            "| videos:", static["videos"]["video_tags"],
            "| docs links:", docs["checked"],
            "| media:", media["images_verified"], "images +", media["videos_verified"], "videos",
        )
        print("  baseline:", baseline["ok_count"], "/", baseline["files_checked"])
        print("  selftest:", json.dumps(selftest_summary, ensure_ascii=False))
    print("wrote", OUT)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
