#!/usr/bin/env python3
"""Build the Fullset Atlas data, QA placeholder, and single-file offline page.

Writes (only inside the page task scope):
  deliverables/fullset/data/fullset.json
  deliverables/fullset/data/qa-status.json
  deliverables/fullset/index.html

Source of truth: deliverables/fullset/*/stats-full.json,
deliverables/fullset/*/lod-report-full.json, deliverables/fullset/*/manifest-full.csv,
and the media files on disk. Expected values from the Lead handoff are asserted so a
stale or changed input fails loudly instead of silently producing a wrong page.

Run: python3 work/fullset/page/build_page.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from html import escape as html_escape
from pathlib import Path

from PIL import Image

from common import (
    CAMPUSES,
    CAMPUS_META,
    DESIGN,
    FULLSET,
    HERE,
    RUN_ID,
    TASK_ID,
    WORK,
    fmt_int,
    fmt_pct,
    fmt_pct_label,
    load_json,
    probe_video,
    sha256_file,
)

OUT_DATA = FULLSET / "data" / "fullset.json"
OUT_QA = FULLSET / "data" / "qa-status.json"
OUT_HTML = FULLSET / "index.html"
TEMPLATE = HERE / "template.html"
QA_JSON = WORK / "qa" / "qa.json"
QA_ACCEPTANCE = HERE / "qa-lead-acceptance.json"

# Authoritative final values from the Lead handoff (2026-12-23 05:00).
EXPECTED_CAMPUS = {
    "lower": {
        "base_assets": 5625,
        "exc": 50,
        "below64": 2928,
        "ge64": 2647,
        "ge10k": 312,
        "existing_lod1": 40,
        "existing_lod2": 3,
        "new_lod1": 2553,
        "new_lod2": 309,
        "lod1_failures": 54,
        "lod2_failures": 0,
        "lod1_total": 2593,
        "lod2_total": 312,
        "objects_baseline": 5668,
        "objects_full": 8530,
        "coverage": 99.1759,
        "coverage_num": 13881457,
        "coverage_den": 13996804,
        "lod2_target_coverage": 100.0,
        "triage_changed": 5535,
        "bbox_retry": 0,
        "base_blend_bytes": 1023451200,
        "blend_bytes": 1523739352,
        "manifest_bytes": 2821943,
        "stats_bytes": 24519,
        "report_bytes": 47964,
        "blend_sha": "58e1879478a63f6411737e456cf9c9e79b0e5b7e9a0d9d594e413d8fe1441780",
        "manifest_sha": "bee1df1297844229d2bb23c4f501feac8524080fd6256f09cf517d70c12a1286",
    },
    "middle": {
        "base_assets": 2924,
        "exc": 7,
        "below64": 1916,
        "ge64": 1001,
        "ge10k": 113,
        "existing_lod1": 40,
        "existing_lod2": 3,
        "new_lod1": 954,
        "new_lod2": 102,
        "lod1_failures": 7,
        "lod2_failures": 8,
        "lod1_total": 994,
        "lod2_total": 105,
        "objects_baseline": 2967,
        "objects_full": 4023,
        "coverage": 99.793,
        "coverage_num": 10553384,
        "coverage_den": 10575278,
        "lod2_target_coverage": 88.2162,
        "triage_changed": 2877,
        "bbox_retry": 10,
        "base_blend_bytes": 2554865140,
        "blend_bytes": 3378910640,
        "manifest_bytes": 1346758,
        "stats_bytes": 19336,
        "report_bytes": 16796,
        "blend_sha": "b682f7a36ca81dd5ea324dac28d75915aad119b09067ca888d60b3440cab79a1",
        "manifest_sha": "ce5ca7675f63bdc8bf3bdf12b5fad66349d1abd3df7aff8496de6da33ff9a661",
    },
    "upper": {
        "base_assets": 3343,
        "exc": 15,
        "below64": 1541,
        "ge64": 1787,
        "ge10k": 208,
        "existing_lod1": 40,
        "existing_lod2": 3,
        "new_lod1": 1743,
        "new_lod2": 205,
        "lod1_failures": 4,
        "lod2_failures": 0,
        "lod1_total": 1783,
        "lod2_total": 208,
        "objects_baseline": 3386,
        "objects_full": 5334,
        "coverage": 99.94,
        "coverage_num": 59763396,
        "coverage_den": 59799301,
        "lod2_target_coverage": 100.0,
        "triage_changed": 3288,
        "bbox_retry": 24,
        "base_blend_bytes": 1867730696,
        "blend_bytes": 3130129996,
        "manifest_bytes": 1739113,
        "stats_bytes": 21367,
        "report_bytes": 34490,
        "blend_sha": "7d7c1360c3304b1fc8d524cea41804f0afb79cbb57cbc3821a4cb4564f53261c",
        "manifest_sha": "94f697d8bf3a405218fb7cdc673ca13b4301542f74f9b9e42ad63b283f58ec49",
    },
}

EXPECTED_TOTAL = {
    "base_assets": 11892,
    "exc": 72,
    "zones": 12,
    "ge64": 5435,
    "ge10k": 633,
    "below64": 6385,
    "existing_lod1": 120,
    "existing_lod2": 9,
    "new_lod1": 5250,
    "new_lod2": 616,
    "lod1_total": 5370,
    "lod2_total": 625,
    "lod1_failures": 65,
    "lod2_failures": 8,
    "objects_baseline": 12021,
    "objects_full": 17887,
    "triage_changed": 11700,
    "base_blend_bytes": 5446047036,
    "full_blend_bytes": 8032779988,
}

# Media contract: file, kind, campus, bytes, width, height, -- video extras below.
MEDIA_SPEC = {
    "cover.png": {"kind": "cover", "kind_zh": "封面", "campus": None, "bytes": 7676903, "width": 3600, "height": 1600},
    "lower-hero.png": {"kind": "hero", "kind_zh": "主视觉", "campus": "lower", "bytes": 3924844, "width": 2400, "height": 1200},
    "lower-hero-clean.png": {"kind": "hero_clean", "kind_zh": "主视觉（无字）", "campus": "lower", "bytes": 3842385, "width": 2400, "height": 1200},
    "lower-fullset.png": {"kind": "fullset", "kind_zh": "全量彩色", "campus": "lower", "bytes": 3844484, "width": 2400, "height": 1200},
    "lower-orbit.mp4": {"kind": "orbit", "kind_zh": "环绕视频", "campus": "lower", "bytes": 11542084, "width": 1600, "height": 900,
                        "duration": 10.0, "frames": 240, "fps": "24/1", "codec": "h264", "pix_fmt": "yuv420p", "audio": False},
    "lower-orbit-poster.png": {"kind": "poster", "kind_zh": "环绕海报", "campus": "lower", "bytes": 1847496, "width": 1600, "height": 900},
    "middle-hero.png": {"kind": "hero", "kind_zh": "主视觉", "campus": "middle", "bytes": 3634676, "width": 2400, "height": 1200},
    "middle-hero-clean.png": {"kind": "hero_clean", "kind_zh": "主视觉（无字）", "campus": "middle", "bytes": 3553942, "width": 2400, "height": 1200},
    "middle-fullset.png": {"kind": "fullset", "kind_zh": "全量彩色", "campus": "middle", "bytes": 3628409, "width": 2400, "height": 1200},
    "middle-orbit.mp4": {"kind": "orbit", "kind_zh": "环绕视频", "campus": "middle", "bytes": 11534201, "width": 1600, "height": 900,
                         "duration": 10.0, "frames": 240, "fps": "24/1", "codec": "h264", "pix_fmt": "yuv420p", "audio": False},
    "middle-orbit-poster.png": {"kind": "poster", "kind_zh": "环绕海报", "campus": "middle", "bytes": 1756484, "width": 1600, "height": 900},
    "upper-hero.png": {"kind": "hero", "kind_zh": "主视觉", "campus": "upper", "bytes": 3725291, "width": 2400, "height": 1200},
    "upper-hero-clean.png": {"kind": "hero_clean", "kind_zh": "主视觉（无字）", "campus": "upper", "bytes": 3642795, "width": 2400, "height": 1200},
    "upper-fullset.png": {"kind": "fullset", "kind_zh": "全量彩色", "campus": "upper", "bytes": 3695631, "width": 2400, "height": 1200},
    "upper-orbit.mp4": {"kind": "orbit", "kind_zh": "环绕视频", "campus": "upper", "bytes": 15142972, "width": 1600, "height": 900,
                        "duration": 10.0, "frames": 240, "fps": "24/1", "codec": "h264", "pix_fmt": "yuv420p", "audio": False},
    "upper-orbit-poster.png": {"kind": "poster", "kind_zh": "环绕海报", "campus": "upper", "bytes": 1822684, "width": 1600, "height": 900},
}

MEDIA_ORDER = [
    "cover.png",
    "lower-hero.png", "lower-hero-clean.png", "lower-fullset.png", "lower-orbit.mp4", "lower-orbit-poster.png",
    "middle-hero.png", "middle-hero-clean.png", "middle-fullset.png", "middle-orbit.mp4", "middle-orbit-poster.png",
    "upper-hero.png", "upper-hero-clean.png", "upper-fullset.png", "upper-orbit.mp4", "upper-orbit-poster.png",
]

def assert_eq(label: str, actual, expected) -> None:
    if actual != expected:
        raise SystemExit(f"EXPECTED-VALUE MISMATCH {label}: actual={actual!r} expected={expected!r}")


def load_qa_status(generated_at: str, generated_date: str) -> dict:
    """Derive the page QA summary from the independent QA JSON + lead acceptance."""
    for path in (QA_JSON, QA_ACCEPTANCE):
        if not path.is_file():
            raise SystemExit(f"QA evidence is missing: {path}")
    qa = load_json(QA_JSON)
    acceptance = load_json(QA_ACCEPTANCE)

    checks = qa.get("checks", {})
    scene = checks.get("scene_reopen", {})
    scene_counts = {campus: int(scene.get(campus, {}).get("total", 0)) for campus in CAMPUSES}
    scene_total = sum(scene_counts.values())
    media_checks = int(checks.get("media", {}).get("total", 0))
    page_checks = int(checks.get("page_docs_selftests", {}).get("total", 0))
    total_checks = int(checks.get("total_scripted_checks", 0))
    total_failed = int(checks.get("total_failed", -1))

    if qa.get("verdict") != "PASS WITH FINDINGS":
        raise SystemExit(f"unexpected QA verdict: {qa.get('verdict')!r}")
    if qa.get("blocking_failures"):
        raise SystemExit(f"QA reports blocking failures: {qa.get('blocking_failures')!r}")
    if (scene_counts.get("lower"), scene_counts.get("middle"), scene_counts.get("upper")) != (184, 187, 187):
        raise SystemExit(f"unexpected QA scene check counts: {scene_counts}")
    if media_checks != 64 or page_checks != 142 or total_checks != 764 or total_failed != 0:
        raise SystemExit(
            f"unexpected QA check totals: scene={scene_total} media={media_checks} page={page_checks} "
            f"total={total_checks} failed={total_failed}"
        )
    if scene_total + media_checks + page_checks != total_checks:
        raise SystemExit("QA check totals do not add up")
    if qa.get("deliverable_edits_by_qa") not in ([], None):
        raise SystemExit(f"QA reports deliverable edits: {qa.get('deliverable_edits_by_qa')!r}")
    if not acceptance.get("accepted_by_lead") or acceptance.get("accepted_findings") != ["F1", "F2"]:
        raise SystemExit("lead acceptance transcription does not accept F1 and F2")
    if acceptance.get("status") != "passed_with_findings" or acceptance.get("qa_passed") is not True:
        raise SystemExit("lead acceptance transcription has an unexpected QA status")

    qa_findings = {item["id"]: item for item in qa.get("findings", [])}
    findings = []
    for fid in ("F1", "F2"):
        if fid not in qa_findings:
            raise SystemExit(f"QA finding missing from qa.json: {fid}")
        finding = qa_findings[fid]
        accepted = acceptance.get("findings", {}).get(fid)
        if finding.get("severity") != "low" or finding.get("blocking") is not False:
            raise SystemExit(f"QA finding {fid} is not low/non-blocking")
        if not accepted or accepted.get("severity") != "low" or accepted.get("blocking") is not False:
            raise SystemExit(f"acceptance for {fid} is missing or not low/non-blocking")
        findings.append({
            "id": fid,
            "severity": "low",
            "blocking": False,
            "status": "accepted_by_lead",
            "accepted": True,
            "accepted_on": accepted.get("accepted_on"),
            "title_qa": finding.get("title"),
            "title_zh": accepted.get("title_zh"),
            "summary_zh": accepted.get("summary_zh"),
        })

    baseline = qa.get("baseline", {})
    if (
        baseline.get("baseline_sha256_check_rc") != 0
        or baseline.get("source_sha256_check_rc") != 0
        or baseline.get("baseline_files_ok") != 7
        or baseline.get("source_files_ok") != 7
        or baseline.get("baseline_scope_files_newer_than_run_start") not in ([], None)
    ):
        raise SystemExit(f"QA baseline/source evidence is not clean: {baseline}")

    page_summary = qa.get("page_summary", {})
    selftest = page_summary.get("selftest", {})
    baseline_selftest = page_summary.get("baseline_selftest", {})
    if page_summary.get("selftest_title") != "FULLSET_SELFTEST_PASS" or selftest.get("passed") is not True:
        raise SystemExit("QA page selftest does not report FULLSET_SELFTEST_PASS")
    if (
        selftest.get("images") != 7
        or selftest.get("videos") != 3
        or selftest.get("posters") != 3
        or selftest.get("localResources") != 34
    ):
        raise SystemExit(f"QA page selftest counts differ from the expected deliverable contract: {selftest}")
    for key in ("externalResources", "brokenImages", "missingSections", "missingCampusMedia"):
        if selftest.get(key) != []:
            raise SystemExit(f"QA page selftest has non-empty {key}: {selftest.get(key)!r}")
    if page_summary.get("baseline_selftest_title") != "RESULTS_SELFTEST_PASS" or baseline_selftest.get("passed") is not True:
        raise SystemExit("QA baseline results selftest did not pass")
    if baseline_selftest.get("externalResources") not in (0, []):
        raise SystemExit("QA baseline results selftest reports external resources")

    coverage = {}
    expected_coverage = {"lower": 99.1759, "middle": 99.793, "upper": 99.94}
    for campus in CAMPUSES:
        value = float(qa.get("campuses", {}).get(campus, {}).get("full", {}).get("coverage_percent", -1))
        if abs(value - expected_coverage[campus]) > 1e-9:
            raise SystemExit(f"QA coverage mismatch for {campus}: {value!r}")
        coverage[campus] = value

    qa_date = str(qa.get("generated_at", ""))[:10]
    return {
        "schema": "fullset-page-qa-status/1.0",
        "generated_at": generated_at,
        "generated_date": generated_date,
        "generated_by": "work/fullset/page/build_page.py",
        "generated_from": [
            "work/fullset/qa/qa.json",
            "work/fullset/page/qa-lead-acceptance.json",
        ],
        "status": "passed_with_findings",
        "verdict": "PASS WITH FINDINGS",
        "qa_passed": True,
        "qa_completed": True,
        "blocking_failures": 0,
        "run_id": qa.get("run_id"),
        "task": qa.get("task"),
        "reviewer": qa.get("reviewer"),
        "qa_generated_at": qa.get("generated_at"),
        "qa_date": qa_date,
        "checks": {
            "scene_reopen": {
                "lower": scene_counts["lower"],
                "middle": scene_counts["middle"],
                "upper": scene_counts["upper"],
                "total": scene_total,
                "failed": 0,
            },
            "media": {"total": media_checks, "failed": 0},
            "page_docs_selftests": {"total": page_checks, "failed": 0},
            "total_scripted_checks": total_checks,
            "total_failed": total_failed,
        },
        "baseline_integrity": {
            "baseline_sha256": "7/7 OK",
            "source_sha256": "7/7 OK",
            "baseline_files_ok": 7,
            "source_files_ok": 7,
            "baseline_scope_files_checked_for_mtime": baseline.get("baseline_scope_files_checked_for_mtime"),
            "newer_than_run_start": baseline.get("baseline_scope_files_newer_than_run_start") or [],
            "files_hashed": baseline.get("files_hashed"),
        },
        "coverage_recomputed": coverage,
        "page_selftest": {
            "title": page_summary.get("selftest_title"),
            "images": selftest.get("images"),
            "videos": selftest.get("videos"),
            "posters": selftest.get("posters"),
            "localResources": selftest.get("localResources"),
            "externalResources": selftest.get("externalResources"),
            "brokenImages": selftest.get("brokenImages"),
            "missingSections": selftest.get("missingSections"),
            "missingCampusMedia": selftest.get("missingCampusMedia"),
            "baseline_results_selftest": page_summary.get("baseline_selftest_title"),
        },
        "findings": findings,
        "lead_acceptance": {
            "accepted": True,
            "accepted_on": acceptance.get("accepted_on"),
            "source": acceptance.get("source"),
            "no_rebuild_required": acceptance.get("no_rebuild_required"),
        },
        "qa_edits_to_deliverables": 0,
        "qa_edits_note_zh": "QA 只写入 work/fullset/qa/**，未编辑任何交付物、基线或 source 文件。",
        "report_paths": {
            "markdown": "work/fullset/qa/QA.md",
            "json": "work/fullset/qa/qa.json",
        },
        "evidence_dir": "work/fullset/qa/",
        "u1_refresh_scope": acceptance.get("u1_refresh_scope"),
        "u1_refresh_note_zh": "QA 完成后本页任务只刷新 QA 状态、QA 文案与随之变化的文件哈希；LOD、媒体、基线、source 与 QA 证据文件均未修改。",
        "what_qa_verified_zh": [
            "独立重开 3 个基线 + 3 个全量 .blend（只读、串行），核对 LOD0 / 旧 LOD1/LOD2 / 新 LOD、材质/UV/法线/bbox/矩阵、共享网格与失败名单",
            "重算 LOD1 covered 三角面覆盖（99.1759% / 99.7930% / 99.9400%）与三院分诊闭环",
            "基线 baseline.sha256 与 source.sha256 各 7/7；mtime 清点无夜间运行后改动；43 文件哈希清点",
            "13 PNG + 3 MP4 的哈希、尺寸、ffprobe 与 ffmpeg 完整解码；标题 OCR；循环/运动检查",
            "页面 ?selftest=1、基线 results.html?selftest=1、本地引用、文档链接与关键数字",
        ],
    }


def classify_failure(reason: str) -> str:
    reason = (reason or "").strip()
    if "tri_cap" in reason:
        return "tri_cap"
    if "bbox_drift" in reason:
        return "bbox_drift"
    if "normals" in reason:
        return "normals"
    return "other"


def failure_reasons(report: dict, lod: int) -> dict:
    counter = Counter(classify_failure(item.get("reason", "")) for item in report.get("failures", []) if item.get("lod") == lod)
    return dict(sorted(counter.items()))


def campus_files(campus: str) -> dict:
    stats = load_json(FULLSET / campus / "stats-full.json")
    report = load_json(FULLSET / campus / "lod-report-full.json")
    meta = CAMPUS_META[campus]
    expected = EXPECTED_CAMPUS[campus]

    base = stats["base"]
    full = stats["full"]
    targets = report["targets"]
    counts = {
        "base_assets": base["object_counts"]["lod0_objects"],
        "exc": stats["triage"]["reasons"].get("exc_kept", 0),
        "below64": stats["triage"]["reasons"].get("below_fullset_lod1_min_triangles_64", 0),
        "ge64": targets["lod1_targets"],
        "ge10k": targets["lod2_targets"],
        "existing_lod1": base["object_counts"]["lod1_objects"],
        "existing_lod2": base["object_counts"]["lod2_objects"],
        "new_lod1": full["object_counts"]["new_lod1_objects"],
        "new_lod2": full["object_counts"]["new_lod2_objects"],
        "lod1_failures": report["new_lod_counts"]["lod1_failures"],
        "lod2_failures": report["new_lod_counts"]["lod2_failures"],
        "lod1_total": full["object_counts"]["lod1_objects_total"],
        "lod2_total": full["object_counts"]["lod2_objects_total"],
        "objects_baseline": base["object_counts"]["objects_total"],
        "objects_full": full["object_counts"]["objects_total"],
    }
    counts["objects_added"] = counts["objects_full"] - counts["objects_baseline"]

    cov = full["coverage"]
    coverage = {
        "definition": cov["definition"],
        "numerator": cov["numerator_lod0_triangles_with_lod1"],
        "denominator": cov["denominator_non_exc_lod0_triangles"],
        "ratio": cov["ratio"],
        "percent": cov["percent"],
        "required_min_percent": cov["required_min_percent"],
        "ok": cov["ok"],
        "target_coverage_percent": cov["target_coverage_percent"],
        "lod2_target_coverage_percent": cov["lod2_target_coverage_percent"],
    }

    reasons_lod1 = failure_reasons(report, 1)
    reasons_lod2 = failure_reasons(report, 2)
    failure_ids_lod1 = [item["asset_id"] for item in report["failures"] if item["lod"] == 1]
    failure_ids_lod2 = [item["asset_id"] for item in report["failures"] if item["lod"] == 2]
    failures = {
        "lod1": counts["lod1_failures"],
        "lod2": counts["lod2_failures"],
        "reasons_lod1": reasons_lod1,
        "reasons_lod2": reasons_lod2,
        "lod1_asset_ids": failure_ids_lod1,
        "lod2_asset_ids": failure_ids_lod2,
        "list_count": len(report.get("failures", [])),
    }
    counts["triage_changed"] = stats["triage"].get("lod0_objects_with_changed_triage_fields", 0)
    counts["bbox_retry"] = int(stats.get("protected_bbox_retry", {}).get("accepted_objects", 0))

    # Validate the expected authoritative values before writing anything.
    checks = {
        **{key: counts[key] for key in counts},
        "coverage": coverage["percent"],
        "coverage_num": coverage["numerator"],
        "coverage_den": coverage["denominator"],
        "lod2_target_coverage": coverage["lod2_target_coverage_percent"],
    }
    for key, expected_value in expected.items():
        if key in ("blend_bytes", "manifest_bytes", "stats_bytes", "report_bytes",
                   "base_blend_bytes", "blend_sha", "manifest_sha"):
            continue
        if key not in checks:
            raise SystemExit(f"no validation mapping for expected campus key: {key}")
        assert_eq(f"{campus}.{key}", checks[key], expected_value)

    # Files: bytes from disk; hashes from stats for blend/manifest, recomputed for JSON.
    blend_path = FULLSET / campus / meta["blend"]
    manifest_path = FULLSET / campus / "manifest-full.csv"
    stats_path = FULLSET / campus / "stats-full.json"
    report_path = FULLSET / campus / "lod-report-full.json"
    for path in (blend_path, manifest_path, stats_path, report_path):
        if not path.is_file():
            raise SystemExit(f"missing deliverable: {path}")

    blend_bytes = blend_path.stat().st_size
    manifest_bytes = manifest_path.stat().st_size
    stats_bytes = stats_path.stat().st_size
    report_bytes = report_path.stat().st_size
    assert_eq(f"{campus}.blend_bytes", blend_bytes, expected["blend_bytes"])
    assert_eq(f"{campus}.manifest_bytes", manifest_bytes, expected["manifest_bytes"])
    assert_eq(f"{campus}.stats_bytes", stats_bytes, expected["stats_bytes"])
    assert_eq(f"{campus}.report_bytes", report_bytes, expected["report_bytes"])
    assert_eq(f"{campus}.base_blend_bytes", base["blend"]["bytes"], expected["base_blend_bytes"])
    assert_eq(f"{campus}.full_blend_sha", full["blend"]["sha256"], expected["blend_sha"])
    assert_eq(f"{campus}.manifest_sha_report", full["manifest"]["sha256"], expected["manifest_sha"])
    manifest_sha = sha256_file(manifest_path)
    assert_eq(f"{campus}.manifest_sha_disk", manifest_sha, expected["manifest_sha"])
    assert_eq(f"{campus}.blend_sha_report", full["blend"]["sha256"], expected["blend_sha"])
    assert_eq(f"{campus}.blend_bytes_report", full["blend"]["bytes"], expected["blend_bytes"])
    assert_eq(f"{campus}.manifest_bytes_report", full["manifest"]["bytes"], expected["manifest_bytes"])

    files = {
        "blend": {
            "path": f"{campus}/{meta['blend']}",
            "project_path": f"deliverables/fullset/{campus}/{meta['blend']}",
            "bytes": blend_bytes,
            "sha256": full["blend"]["sha256"],
        },
        "manifest": {
            "path": f"{campus}/manifest-full.csv",
            "project_path": f"deliverables/fullset/{campus}/manifest-full.csv",
            "bytes": manifest_bytes,
            "sha256": manifest_sha,
        },
        "stats": {
            "path": f"{campus}/stats-full.json",
            "project_path": f"deliverables/fullset/{campus}/stats-full.json",
            "bytes": stats_bytes,
            "sha256": sha256_file(stats_path),
        },
        "report": {
            "path": f"{campus}/lod-report-full.json",
            "project_path": f"deliverables/fullset/{campus}/lod-report-full.json",
            "bytes": report_bytes,
            "sha256": sha256_file(report_path),
        },
    }

    # Manifest audit: row counts, each LOD0 exactly once, zones and triage closure.
    with open(manifest_path, "r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    lod_counts = Counter(row["lod"] for row in rows)
    assert_eq(f"{campus}.manifest_rows", len(rows), full["manifest"]["rows"])
    assert_eq(f"{campus}.manifest_lod0", lod_counts["0"], counts["base_assets"])
    assert_eq(f"{campus}.manifest_lod1", lod_counts["1"], counts["lod1_total"])
    assert_eq(f"{campus}.manifest_lod2", lod_counts["2"], counts["lod2_total"])
    assert_eq(f"{campus}.manifest_lod0_unique", len({row["object_name"] for row in rows if row["lod"] == "0"}), counts["base_assets"])
    is_lod_target_1 = sum(1 for row in rows if row["lod"] == "0" and row["is_lod_target"] == "1")
    assert_eq(f"{campus}.is_lod_target_rows", is_lod_target_1, counts["lod1_total"])
    zones = sorted({row["zone_id"] for row in rows if row.get("zone_id")})
    assert_eq(f"{campus}.zones", len(zones), 4)
    triage_sum = (
        counts["lod1_total"]
        + counts["lod1_failures"]
        + counts["below64"]
        + counts["exc"]
    )
    assert_eq(f"{campus}.triage_closure", triage_sum, counts["base_assets"])
    assert_eq(f"{campus}.failure_list_count", failures["list_count"], counts["lod1_failures"] + counts["lod2_failures"])

    # Builder-side records from the LOD tasks (read-only).
    assembly_path = WORK / campus / "assembly-report.json"
    if assembly_path.is_file():
        assembly = load_json(assembly_path)
        if not assembly.get("all_checks_ok"):
            raise SystemExit(f"assembly report is not all_checks_ok: {assembly_path}")
        assembly_summary = {"checks": len(assembly.get("checks", [])), "ok": True, "failed": len(assembly.get("checks_failed", []))}
    else:
        assembly_summary = None

    def load_optional(name: str, keys: dict):
        path = WORK / campus / name
        if not path.is_file():
            return None
        data = load_json(path)
        if not data.get("all_checks_ok"):
            raise SystemExit(f"builder check failed: {path}")
        result = {"checked": data.get("check_count"), "ok": True, "failed": data.get("failed_check_count", 0)}
        for key, source in keys.items():
            result[key] = data.get(source)
        return result

    independent_validation = load_optional("independent-validation.json", {})
    independent_consistency = load_optional("independent-consistency.json", {})

    validation = {
        "pipeline": {
            "all_checks_ok": stats["validation"]["all_checks_ok"],
            "check_count": stats["validation"]["check_count"],
            "failed_check_count": stats["validation"]["failed_check_count"],
            "report": stats["validation"]["report"],
        },
        "assembly_consistency": assembly_summary,
        "independent_validation": independent_validation,
        "independent_consistency": independent_consistency,
    }
    if not validation["pipeline"]["all_checks_ok"]:
        raise SystemExit(f"pipeline validation not ok: {campus}")

    campus_data = {
        "campus": campus,
        "code": meta["code"],
        "label_zh": meta["zh"],
        "label_en": meta["en"],
        "stats_path": f"deliverables/fullset/{campus}/stats-full.json",
        "report_path": f"deliverables/fullset/{campus}/lod-report-full.json",
        "counts": counts,
        "coverage": coverage,
        "failures": failures,
        "shared_mesh": full["shared_mesh"],
        "triage": stats["triage"],
        "attainment": stats["attainment"],
        "validation": validation,
        "qa_flags": stats.get("qa_flags", {}),
        "files": files,
        "zones": zones,
        "summary_zh": stats.get("summary_zh", ""),
    }
    return campus_data


def build_media() -> tuple[list, dict, list]:
    media_dir = FULLSET / "media"
    found = sorted(p.name for p in media_dir.iterdir() if p.is_file())
    expected_names = sorted(MEDIA_SPEC.keys())
    if found != expected_names:
        raise SystemExit(
            "media directory does not match the 16-file contract:\n"
            f"  missing: {sorted(set(expected_names) - set(found))}\n"
            f"  unexpected: {sorted(set(found) - set(expected_names))}"
        )

    # Cross-check the art task's own reports.
    art_media_report = load_json(WORK / "art" / "media-report.json")
    motion_verify = load_json(WORK / "art" / "orbits" / "motion-verify.json")
    verified_hashes = {}
    for name, info in art_media_report.get("files", {}).items():
        verified_hashes[name] = (info.get("bytes"), info.get("sha256"))
    for campus_data in motion_verify.get("campuses", {}).values():
        for name, info in campus_data.get("files", {}).items():
            verified_hashes[name] = (info.get("bytes"), info.get("sha256"))

    records = []
    for name in MEDIA_ORDER:
        spec = MEDIA_SPEC[name]
        path = media_dir / name
        digest = sha256_file(path)
        size = path.stat().st_size
        if size != spec["bytes"]:
            raise SystemExit(f"media bytes mismatch for {name}: {size} != {spec['bytes']}")
        if name in verified_hashes and verified_hashes[name][1] and digest != verified_hashes[name][1]:
            raise SystemExit(f"media sha256 differs from the art verification report for {name}")
        if name in verified_hashes and verified_hashes[name][0] not in (None, size):
            raise SystemExit(f"media bytes differ from the art verification report for {name}")
        record = {
            "name": name,
            "path": f"media/{name}",
            "project_path": f"deliverables/fullset/media/{name}",
            "kind": spec["kind"],
            "kind_zh": spec["kind_zh"],
            "campus": spec["campus"],
            "bytes": size,
            "sha256": digest,
            "width": spec["width"],
            "height": spec["height"],
        }
        if spec["kind"] == "orbit":
            probe = probe_video(path)
            streams = probe.get("streams", [])
            video_streams = [s for s in streams if s.get("codec_type") == "video"]
            audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
            if len(video_streams) != 1 or len(audio_streams) != 0:
                raise SystemExit(f"unexpected stream layout for {name}: {streams}")
            stream = video_streams[0]
            format_info = probe.get("format", {})
            actual = {
                "width": int(stream["width"]),
                "height": int(stream["height"]),
                "codec": stream["codec_name"],
                "pix_fmt": stream["pix_fmt"],
                "fps": stream["r_frame_rate"],
                "frames": int(stream["nb_frames"]),
                "duration": round(float(stream.get("duration", format_info.get("duration", 0))), 3),
                "audio": bool(audio_streams),
            }
            for key in ("width", "height", "codec", "pix_fmt", "fps", "frames", "duration", "audio"):
                expected_value = spec[key if key != "pix_fmt" else "pix_fmt"]
                if actual[key] != expected_value:
                    raise SystemExit(f"video {key} mismatch for {name}: {actual[key]} != {expected_value}")
            record.update(actual)
        else:
            with Image.open(path) as image:
                image.verify()
            with Image.open(path) as image:
                width, height = image.size
                mode = image.mode
            if (width, height) != (spec["width"], spec["height"]):
                raise SystemExit(f"image dimensions mismatch for {name}: {(width, height)} vs {(spec['width'], spec['height'])}")
            record.update({"width": width, "height": height, "mode": mode})
        records.append(record)

    totals = {
        "count": len(records),
        "images": sum(1 for r in records if r["kind"] != "orbit"),
        "videos": sum(1 for r in records if r["kind"] == "orbit"),
        "bytes": sum(r["bytes"] for r in records),
        "by_kind": {},
    }
    for record in records:
        totals["by_kind"].setdefault(record["kind"], {"count": 0, "bytes": 0})
        totals["by_kind"][record["kind"]]["count"] += 1
        totals["by_kind"][record["kind"]]["bytes"] += record["bytes"]
    return records, totals, found


def build_data() -> dict:
    campuses = {campus: campus_files(campus) for campus in CAMPUSES}
    media, media_totals, _found = build_media()

    totals = Counter()
    for data in campuses.values():
        for key in (
            "base_assets", "exc", "below64", "ge64", "ge10k", "existing_lod1", "existing_lod2",
            "new_lod1", "new_lod2", "lod1_failures", "lod2_failures", "lod1_total", "lod2_total",
            "objects_baseline", "objects_full", "objects_added", "triage_changed",
        ):
            totals[key] += data["counts"][key]
    zones = sum(len(data["zones"]) for data in campuses.values())
    totals["zones"] = zones
    totals["failures"] = totals["lod1_failures"] + totals["lod2_failures"]

    for key, expected in EXPECTED_TOTAL.items():
        if key in ("base_blend_bytes", "full_blend_bytes"):
            continue
        assert_eq(f"total.{key}", totals[key], expected)

    coverage_min = min(data["coverage"]["percent"] for data in campuses.values())
    assert_eq("total.coverage_min", round(coverage_min, 4), 99.1759)

    # Shared-mesh sums actually derived from the reports.
    shared = {"lod1": {}, "lod2": {}}
    for level in ("lod1", "lod2"):
        for key in ("new_objects", "new_unique_meshes", "shared_meshes", "shared_instances",
                    "decimations_saved_by_sharing",
                    "counted_new_lod_triangles", "unique_new_lod_mesh_triangles"):
            shared[level][key] = sum(data["shared_mesh"][level][key] for data in campuses.values())
        shared[level]["largest_shared_group"] = max(
            data["shared_mesh"][level]["largest_shared_group"] for data in campuses.values()
        )
    shared["decimations_saved"] = (
        shared["lod1"]["decimations_saved_by_sharing"] + shared["lod2"]["decimations_saved_by_sharing"]
    )
    shared["max_shared_group"] = max(
        shared["lod1"]["largest_shared_group"], shared["lod2"]["largest_shared_group"]
    )
    assert_eq("shared.lod1.new_objects", shared["lod1"]["new_objects"], 5250)
    assert_eq("shared.lod2.new_objects", shared["lod2"]["new_objects"], 616)
    assert_eq("shared.lod1.decimations_saved", shared["lod1"]["decimations_saved_by_sharing"], 643)
    assert_eq("shared.lod2.decimations_saved", shared["lod2"]["decimations_saved_by_sharing"], 331)
    assert_eq("shared.decimations_saved", shared["decimations_saved"], 974)
    assert_eq("shared.lod1.largest_shared_group", shared["lod1"]["largest_shared_group"], 57)
    assert_eq("shared.lod2.largest_shared_group", shared["lod2"]["largest_shared_group"], 57)

    reason_totals = Counter()
    for data in campuses.values():
        for level in ("lod1", "lod2"):
            for key, value in data["failures"][f"reasons_{level}"].items():
                reason_totals[key] += value

    # base blend bytes come from the base stats values (validated in campus_files via EXPECTED).
    base_blend_bytes = sum(EXPECTED_CAMPUS[c]["base_blend_bytes"] for c in CAMPUSES)
    full_blend_bytes = sum(data["files"]["blend"]["bytes"] for data in campuses.values())
    manifest_bytes = sum(data["files"]["manifest"]["bytes"] for data in campuses.values())
    stats_bytes = sum(data["files"]["stats"]["bytes"] for data in campuses.values())
    report_bytes = sum(data["files"]["report"]["bytes"] for data in campuses.values())
    assert_eq("total.base_blend_bytes", base_blend_bytes, EXPECTED_TOTAL["base_blend_bytes"])
    assert_eq("total.full_blend_bytes", full_blend_bytes, EXPECTED_TOTAL["full_blend_bytes"])

    now = datetime.now().astimezone()
    generated_at = now.isoformat(timespec="seconds")
    generated_date = now.strftime("%Y-%m-%d")

    qa = load_qa_status(generated_at, generated_date)

    baseline = {
        "checksum_file": "work/fullset/baseline.sha256",
        "files_checked": 7,
        "all_files_unchanged": all(
            data["validation"]["pipeline"]["all_checks_ok"] for data in campuses.values()
        ) and all(
            load_json(FULLSET / campus / "stats-full.json")["baseline_integrity"]["all_files_unchanged"]
            for campus in CAMPUSES
        ),
        "source": "stats-full.json baseline_integrity (7 files); re-checked by work/fullset/page/verify_page.py",
    }
    if not baseline["all_files_unchanged"]:
        raise SystemExit("baseline_integrity is not true in the stats files")

    status_ok = {
        "all_campus_pipeline_validations_ok": all(
            data["validation"]["pipeline"]["all_checks_ok"] for data in campuses.values()
        ),
        "all_campus_assemblies_ok": all(
            data["validation"]["assembly_consistency"]["ok"] for data in campuses.values()
            if data["validation"]["assembly_consistency"] is not None
        ),
        "independent_validation": {
            campus: (data["validation"]["independent_validation"]["checked"]
                     if data["validation"]["independent_validation"] else None)
            for campus, data in campuses.items()
        },
        "independent_consistency": {
            campus: (data["validation"]["independent_consistency"]["checked"]
                     if data["validation"]["independent_consistency"] else None)
            for campus, data in campuses.items()
        },
    }

    policy = {
        **load_json(FULLSET / "lower" / "stats-full.json")["policy"],
        "coverage_definition": load_json(FULLSET / "lower" / "stats-full.json")["full"]["coverage"]["definition"],
    }

    data = {
        "schema": "fullset-atlas-page-data/1.0",
        "run": RUN_ID,
        "task": TASK_ID,
        "rules_version": "fullset/1.0",
        "generated_at": generated_at,
        "generated_date": generated_date,
        "generated_by": "work/fullset/page/build_page.py",
        "language": "zh-CN",
        "source_of_truth": [
            "deliverables/fullset/{lower,middle,upper}/stats-full.json",
            "deliverables/fullset/{lower,middle,upper}/lod-report-full.json",
            "deliverables/fullset/{lower,middle,upper}/manifest-full.csv",
            "deliverables/fullset/{lower,middle,upper}/*_Campus_Full.blend",
            "deliverables/fullset/media/*",
            "work/fullset/art/media-report.json",
            "work/fullset/art/orbits/motion-verify.json",
            "work/fullset/qa/qa.json (QA verdict/check counts; mirrored in data/qa-status.json)",
        ],
        "policy": policy,
        "totals": {
            **{key: int(value) for key, value in totals.items()},
            "coverage_min_percent": round(float(coverage_min), 4),
            "coverage_required_percent": 99.0,
            "base_blend_bytes": base_blend_bytes,
            "full_blend_bytes": full_blend_bytes,
            "manifest_bytes": manifest_bytes,
            "stats_bytes": stats_bytes,
            "report_bytes": report_bytes,
            "shared_mesh": shared,
            "failures_by_reason": dict(sorted(reason_totals.items())),
        },
        "campuses": campuses,
        "media": media,
        "media_totals": media_totals,
        "qa": qa,
        "baseline_integrity": baseline,
        "builder_checks": status_ok,
    }
    # Extra consistency assertions on failure reasons.
    assert_eq("failures_by_reason.bbox_drift", reason_totals["bbox_drift"], 65)
    assert_eq("failures_by_reason.tri_cap", reason_totals["tri_cap"], 7)
    assert_eq("failures_by_reason.normals", reason_totals["normals"], 1)
    assert_eq("failures_by_reason.total", sum(reason_totals.values()), 73)

    return data


def failure_rows_html(data: dict) -> str:
    def reason_summary(reasons: dict) -> str:
        labels = {
            "bbox_drift": "bbox 漂移",
            "tri_cap": "三角比上限",
            "normals": "法线",
            "other": "其他",
        }
        parts = []
        for key in ("bbox_drift", "tri_cap", "normals", "other"):
            if reasons.get(key):
                parts.append(f"{labels[key]} {reasons[key]}")
        return "、".join(parts) if parts else "—"

    rows = []
    for campus in CAMPUSES:
        c = data["campuses"][campus]
        counts = c["counts"]
        reasons = c["failures"]
        rows.append(
            "              <tr>\n"
            f"                <th scope=\"row\">{c['label_zh']}</th>\n"
            f"                <td class=\"num\">{fmt_int(counts['lod1_failures'])}</td>\n"
            f"                <td class=\"num\">{fmt_int(counts['lod2_failures'])}</td>\n"
            f"                <td>LOD1：{reason_summary(reasons['reasons_lod1'])}；LOD2：{reason_summary(reasons['reasons_lod2'])}</td>\n"
            "              </tr>"
        )
    totals = data["totals"]
    total_reasons_lod1 = Counter()
    total_reasons_lod2 = Counter()
    for campus in CAMPUSES:
        total_reasons_lod1.update(data["campuses"][campus]["failures"]["reasons_lod1"])
        total_reasons_lod2.update(data["campuses"][campus]["failures"]["reasons_lod2"])
    rows.append(
        "              <tr class=\"total-row\">\n"
        "                <th scope=\"row\">合计</th>\n"
        f"                <td class=\"num\">{fmt_int(totals['lod1_failures'])}</td>\n"
        f"                <td class=\"num\">{fmt_int(totals['lod2_failures'])}</td>\n"
        f"                <td>LOD1：{reason_summary(total_reasons_lod1)}；LOD2：{reason_summary(total_reasons_lod2)}</td>\n"
        "              </tr>"
    )
    return "\n".join(rows)


def build_tokens(data: dict) -> dict:
    totals = data["totals"]
    shared = totals["shared_mesh"]
    tokens = {
        "generated_date": data["generated_date"],
        "failure_rows": failure_rows_html(data),
        "total.base": fmt_int(totals["base_assets"]),
        "total.exc": fmt_int(totals["exc"]),
        "total.zones": fmt_int(totals["zones"]),
        "total.ge64": fmt_int(totals["ge64"]),
        "total.ge10k": fmt_int(totals["ge10k"]),
        "total.below64": fmt_int(totals["below64"]),
        "total.existing_lod1": fmt_int(totals["existing_lod1"]),
        "total.existing_lod2": fmt_int(totals["existing_lod2"]),
        "total.new_lod1": fmt_int(totals["new_lod1"]),
        "total.new_lod2": fmt_int(totals["new_lod2"]),
        "total.lod1_total": fmt_int(totals["lod1_total"]),
        "total.lod2_total": fmt_int(totals["lod2_total"]),
        "total.lod1_failures": fmt_int(totals["lod1_failures"]),
        "total.lod2_failures": fmt_int(totals["lod2_failures"]),
        "total.failures": fmt_int(totals["failures"]),
        "total.objects_baseline": fmt_int(totals["objects_baseline"]),
        "total.objects_full": fmt_int(totals["objects_full"]),
        "total.objects_added": fmt_int(totals["objects_full"] - totals["objects_baseline"]),
        "total.triage_changed": fmt_int(totals["triage_changed"]),
        "total.coverage": fmt_pct(totals["coverage_min_percent"]),
        "total.coverage_required": fmt_pct(totals["coverage_required_percent"], 1),
        "total.base_blend_bytes": fmt_int(totals["base_blend_bytes"]),
        "total.full_blend_bytes": fmt_int(totals["full_blend_bytes"]),
        "total.decimations_saved": fmt_int(shared["decimations_saved"]),
        "total.decimations_saved_lod1": fmt_int(shared["lod1"]["decimations_saved_by_sharing"]),
        "total.decimations_saved_lod2": fmt_int(shared["lod2"]["decimations_saved_by_sharing"]),
        "total.decim_saved_lod1": fmt_int(shared["lod1"]["decimations_saved_by_sharing"]),
        "total.decim_saved_lod2": fmt_int(shared["lod2"]["decimations_saved_by_sharing"]),
        "total.new_lod1_unique": fmt_int(shared["lod1"]["new_unique_meshes"]),
        "total.new_lod2_unique": fmt_int(shared["lod2"]["new_unique_meshes"]),
        "total.shared_lod1_groups": fmt_int(shared["lod1"]["shared_meshes"]),
        "total.shared_lod1_instances": fmt_int(shared["lod1"]["shared_instances"]),
        "total.shared_lod2_groups": fmt_int(shared["lod2"]["shared_meshes"]),
        "total.shared_lod2_instances": fmt_int(shared["lod2"]["shared_instances"]),
        "total.max_shared_group": fmt_int(shared["max_shared_group"]),
        "total.fail_bbox": fmt_int(totals["failures_by_reason"].get("bbox_drift", 0)),
        "total.fail_tri_cap": fmt_int(totals["failures_by_reason"].get("tri_cap", 0)),
        "total.fail_normals": fmt_int(totals["failures_by_reason"].get("normals", 0)),
        "total.validation_checks": fmt_int(data["campuses"]["lower"]["validation"]["pipeline"]["check_count"]),
    }
    qa = data["qa"]
    qa_findings_blocks = []
    for finding in qa["findings"]:
        title = html_escape(finding.get("title_zh") or finding.get("title_qa") or finding["id"])
        summary = html_escape(finding.get("summary_zh") or "")
        qa_findings_blocks.append(
            '<div class="callout reveal">\n'
            f'  <span class="callout__label">FINDING {html_escape(finding["id"])} · {html_escape(str(finding["severity"]).upper())} · ACCEPTED · NON-BLOCKING</span>\n'
            f'  <p><strong>{title}。</strong>{summary}</p>\n'
            '</div>'
        )
    qa_checks = qa["checks"]
    qa_selftest = qa["page_selftest"]
    tokens.update({
        "qa.verdict": qa["verdict"],
        "qa.status": qa["status"],
        "qa.qa_passed": "true" if qa["qa_passed"] else "false",
        "qa.date": qa["qa_date"],
        "qa.total_checks": fmt_int(qa_checks["total_scripted_checks"]),
        "qa.failed_checks": fmt_int(qa_checks["total_failed"]),
        "qa.blocking_failures": fmt_int(qa["blocking_failures"]),
        "qa.scene_total": fmt_int(qa_checks["scene_reopen"]["total"]),
        "qa.scene_lower": fmt_int(qa_checks["scene_reopen"]["lower"]),
        "qa.scene_middle": fmt_int(qa_checks["scene_reopen"]["middle"]),
        "qa.scene_upper": fmt_int(qa_checks["scene_reopen"]["upper"]),
        "qa.media_checks": fmt_int(qa_checks["media"]["total"]),
        "qa.page_checks": fmt_int(qa_checks["page_docs_selftests"]["total"]),
        "qa.selftest_local_resources": fmt_int(qa_selftest["localResources"]),
        "qa.selftest_title": qa_selftest["title"],
        "qa.baseline_selftest_title": qa_selftest["baseline_results_selftest"],
        "qa.images": fmt_int(qa_selftest["images"]),
        "qa.videos": fmt_int(qa_selftest["videos"]),
        "qa.posters": fmt_int(qa_selftest["posters"]),
        "qa.baseline_ok": qa["baseline_integrity"]["baseline_sha256"],
        "qa.source_ok": qa["baseline_integrity"]["source_sha256"],
        "qa.mtime_files": fmt_int(qa["baseline_integrity"]["baseline_scope_files_checked_for_mtime"]),
        "qa.files_hashed": fmt_int(qa["baseline_integrity"]["files_hashed"]),
        "qa.coverage_lower": fmt_pct(qa["coverage_recomputed"]["lower"]),
        "qa.coverage_middle": fmt_pct(qa["coverage_recomputed"]["middle"]),
        "qa.coverage_upper": fmt_pct(qa["coverage_recomputed"]["upper"]),
        "qa.report_md": qa["report_paths"]["markdown"],
        "qa.report_json": qa["report_paths"]["json"],
        "qa.qa_edits": fmt_int(qa["qa_edits_to_deliverables"]),
        "qa.accepted_on": qa["lead_acceptance"]["accepted_on"],
        "qa.findings_html": "\n".join(qa_findings_blocks),
    })
    for campus in CAMPUSES:
        c = data["campuses"][campus]
        counts = c["counts"]
        cov = c["coverage"]
        files = c["files"]
        tokens.update({
            f"{campus}.base": fmt_int(counts["base_assets"]),
            f"{campus}.exc": fmt_int(counts["exc"]),
            f"{campus}.below64": fmt_int(counts["below64"]),
            f"{campus}.ge64": fmt_int(counts["ge64"]),
            f"{campus}.ge10k": fmt_int(counts["ge10k"]),
            f"{campus}.existing_lod1": fmt_int(counts["existing_lod1"]),
            f"{campus}.existing_lod2": fmt_int(counts["existing_lod2"]),
            f"{campus}.new_lod1": fmt_int(counts["new_lod1"]),
            f"{campus}.new_lod2": fmt_int(counts["new_lod2"]),
            f"{campus}.lod1_failures": fmt_int(counts["lod1_failures"]),
            f"{campus}.lod2_failures": fmt_int(counts["lod2_failures"]),
            f"{campus}.lod1_total": fmt_int(counts["lod1_total"]),
            f"{campus}.lod2_total": fmt_int(counts["lod2_total"]),
            f"{campus}.objects_full": fmt_int(counts["objects_full"]),
            f"{campus}.triage_changed": fmt_int(counts["triage_changed"]),
            f"{campus}.bbox_retry": fmt_int(counts["bbox_retry"]),
            f"{campus}.coverage": fmt_pct(cov["percent"]),
            f"{campus}.coverage_num": fmt_int(cov["numerator"]),
            f"{campus}.coverage_den": fmt_int(cov["denominator"]),
            f"{campus}.lod2_coverage_label": fmt_pct_label(cov["lod2_target_coverage_percent"]),
            f"{campus}.blend_size": fmt_int(files["blend"]["bytes"]),
            f"{campus}.manifest_size": fmt_int(files["manifest"]["bytes"]),
            f"{campus}.stats_size": fmt_int(files["stats"]["bytes"]),
            f"{campus}.report_size": fmt_int(files["report"]["bytes"]),
        })
    return tokens


def render(text: str, tokens: dict) -> str:
    def replace(match: re.Match) -> str:
        key = match.group(1).strip()
        if key not in tokens:
            raise SystemExit(f"template token has no value: {key}")
        return str(tokens[key])

    result = re.sub(r"\{\{\s*([A-Za-z0-9_.]+)\s*\}\}", replace, text)
    leftovers = sorted(set(re.findall(r"\{\{[^}]+\}\}", result)))
    if leftovers:
        raise SystemExit(f"unresolved template tokens: {leftovers}")
    return result


def build_page(data: dict) -> None:
    template = TEMPLATE.read_text(encoding="utf-8")
    css = (DESIGN / "atlas.css").read_text(encoding="utf-8")
    js = (DESIGN / "atlas.js").read_text(encoding="utf-8")
    # The design mock has a pending-link state; the final page has no pending links,
    # so drop its mock-only rules while keeping the rest of the design system intact.
    mock_pending_css = (
        "/* pending state is used by the design mock (build_mockup.py); harmless in final */\n"
        ".file-row.is-pending,\n"
        ".media-link.is-pending { cursor: not-allowed; opacity: .48; }\n"
        ".file-row.is-pending:hover,\n"
        ".media-link.is-pending:hover { background: transparent; transform: none; }\n"
    )
    css = css.replace(mock_pending_css, "")
    if "</style" in css.lower():
        raise SystemExit("atlas.css contains </style>; refusing to inline")
    if "</script" in js.lower():
        raise SystemExit("atlas.js contains </script>; refusing to inline")
    if "<!-- MOCK_BANNER -->" in template:
        raise SystemExit("template still has the mock banner marker")
    if "<link rel=\"stylesheet\" href=\"atlas.css\">" not in template:
        raise SystemExit("template is missing the atlas.css link")
    if "<script src=\"atlas.js\" defer></script>" not in template:
        raise SystemExit("template is missing the atlas.js script tag")

    html = render(template, build_tokens(data))
    html = html.replace(
        "<link rel=\"stylesheet\" href=\"atlas.css\">",
        "<style>\n" + css + "\n</style>",
        1,
    )
    html = html.replace(
        "<script src=\"atlas.js\" defer></script>",
        "<script>\n" + js + "\n</script>",
        1,
    )

    for banned in ("DESIGN MOCK", "MOCK_BANNER", "is-pending", "待生成"):
        if banned in html:
            raise SystemExit(f"mock placeholder remains in the final page: {banned}")
    if "{{" in html or "}}" in html:
        raise SystemExit("unresolved template braces remain in the final page")

    OUT_HTML.write_text(html, encoding="utf-8")


def main() -> None:
    (OUT_DATA.parent).mkdir(parents=True, exist_ok=True)
    data = build_data()
    OUT_DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_DATA.parent / "qa-status.json").write_text(
        json.dumps(data["qa"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    build_page(data)

    report = {
        "index_bytes": OUT_HTML.stat().st_size,
        "index_sha256": sha256_file(OUT_HTML),
        "data_bytes": OUT_DATA.stat().st_size,
        "qa_status_bytes": (OUT_DATA.parent / "qa-status.json").stat().st_size,
        "tokens": len(build_tokens(data)),
        "images_in_page": len(re.findall(r"<img\b", OUT_HTML.read_text(encoding="utf-8"))),
    }
    print("wrote", OUT_HTML)
    print("wrote", OUT_DATA)
    print("wrote", OUT_DATA.parent / "qa-status.json")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
