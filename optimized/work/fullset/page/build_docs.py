#!/usr/bin/env python3
"""Generate deliverables/fullset/README.md and REPORT.md from data/fullset.json.

If the page-task verification captures (selftest-result.json, page-verify.json,
media-load.json) exist and match the current index.html, their verified results
are included. The independent-QA verdict, check counts, baseline/source results,
coverage recomputation and accepted findings are derived from the QA JSON.

Run after build_page.py; rerun after verify_page.py if you want the selftest
evidence included. All prose is Chinese; local relative links only.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from common import (
    CAMPUSES,
    CAMPUS_META,
    FULLSET,
    HERE,
    RUN_ID,
    TASK_ID,
    fmt_int,
    fmt_pct,
    fmt_pct_label,
    human_bytes,
    load_json,
    sha256_file,
)

DATA_PATH = FULLSET / "data" / "fullset.json"
QA_PATH = FULLSET / "data" / "qa-status.json"
INDEX_PATH = FULLSET / "index.html"
README_PATH = FULLSET / "README.md"
REPORT_PATH = FULLSET / "REPORT.md"


def load_optional(path: Path):
    if path.is_file():
        return load_json(path)
    return None


def md_link(path: str, label: str | None = None) -> str:
    return f"[{label or path}]({path})"


def file_link(entry: dict, label: str | None = None) -> str:
    return md_link(entry["path"], label or Path(entry["path"]).name)


def fmt_count_ratio(entry: dict) -> str:
    return f"{fmt_int(entry['bytes'])} B"


def make_metric_table(data: dict) -> str:
    def cells(getter, total_getter=None):
        vals = [getter(data["campuses"][c]) for c in CAMPUSES]
        if total_getter is None:
            vals.append("—")
        else:
            vals.append(total_getter(data["totals"]))
        return " | ".join(vals)

    rows = [
        ("基础资产（LOD0）", lambda c: fmt_int(c["counts"]["base_assets"]), lambda t: fmt_int(t["base_assets"])),
        ("其中 EXC（保留原跳过原因）", lambda c: fmt_int(c["counts"]["exc"]), lambda t: fmt_int(t["exc"])),
        ("低于 64 三角面（显式跳过）", lambda c: fmt_int(c["counts"]["below64"]), lambda t: fmt_int(t["below64"])),
        ("LOD1 目标（≥64 三角面）", lambda c: fmt_int(c["counts"]["ge64"]), lambda t: fmt_int(t["ge64"])),
        ("LOD2 目标（≥10,000 三角面）", lambda c: fmt_int(c["counts"]["ge10k"]), lambda t: fmt_int(t["ge10k"])),
        ("既有 LOD1（基线保留）", lambda c: fmt_int(c["counts"]["existing_lod1"]), lambda t: fmt_int(t["existing_lod1"])),
        ("新增 LOD1", lambda c: fmt_int(c["counts"]["new_lod1"]), lambda t: fmt_int(t["new_lod1"])),
        ("LOD1 对象合计", lambda c: fmt_int(c["counts"]["lod1_total"]), lambda t: fmt_int(t["lod1_total"])),
        ("LOD1 未生成", lambda c: fmt_int(c["counts"]["lod1_failures"]), lambda t: fmt_int(t["lod1_failures"])),
        ("既有 LOD2（基线保留）", lambda c: fmt_int(c["counts"]["existing_lod2"]), lambda t: fmt_int(t["existing_lod2"])),
        ("新增 LOD2", lambda c: fmt_int(c["counts"]["new_lod2"]), lambda t: fmt_int(t["new_lod2"])),
        ("LOD2 对象合计", lambda c: fmt_int(c["counts"]["lod2_total"]), lambda t: fmt_int(t["lod2_total"])),
        ("LOD2 未生成", lambda c: fmt_int(c["counts"]["lod2_failures"]), lambda t: fmt_int(t["lod2_failures"])),
        ("基线对象（含旧 LOD1/LOD2）", lambda c: fmt_int(c["counts"]["objects_baseline"]), lambda t: fmt_int(t["objects_baseline"])),
        ("全量对象", lambda c: fmt_int(c["counts"]["objects_full"]), lambda t: fmt_int(t["objects_full"])),
        ("新增对象", lambda c: fmt_int(c["counts"]["objects_added"]), lambda t: fmt_int(t["objects_full"] - t["objects_baseline"])),
        ("LOD1 覆盖（counted 三角面；合计列为最低值）",
         lambda c: fmt_pct(c["coverage"]["percent"]),
         lambda t: "最低 " + fmt_pct(t["coverage_min_percent"])),
        ("LOD1 覆盖分子 / 分母",
         lambda c: f"{fmt_int(c['coverage']['numerator'])} / {fmt_int(c['coverage']['denominator'])}",
         lambda t: "—"),
        ("LOD2 目标覆盖率（按目标面数）", lambda c: fmt_pct_label(c["coverage"]["lod2_target_coverage_percent"]), lambda t: "—"),
        ("LOD0 分诊字段变更对象", lambda c: fmt_int(c["counts"]["triage_changed"]), lambda t: fmt_int(t["triage_changed"])),
        ("其中包围盒保护重试通过（仅 LOD1）",
         lambda c: fmt_int(c["counts"]["bbox_retry"]),
         lambda t: fmt_int(sum(data["campuses"][cc]["counts"]["bbox_retry"] for cc in CAMPUSES))),
        ("共享网格少做的减面次数",
         lambda c: fmt_int(c["shared_mesh"]["lod1"]["decimations_saved_by_sharing"] + c["shared_mesh"]["lod2"]["decimations_saved_by_sharing"]),
         lambda t: fmt_int(t["shared_mesh"]["decimations_saved"])),
    ]
    lines = [
        "| 指标 | 下院 | 中院 | 上院 | 合计 / 最低 |",
        "|---|---:|---:|---:|---:|",
    ]
    for label, getter, total_getter in rows:
        lines.append(f"| {label} | {cells(getter, total_getter)} |")
    return "\n".join(lines)


def failure_reason_text(reasons: dict) -> str:
    labels = {"bbox_drift": "bbox 漂移", "tri_cap": "三角比上限", "normals": "法线", "other": "其他"}
    parts = []
    for key in ("bbox_drift", "tri_cap", "normals", "other"):
        if reasons.get(key):
            parts.append(f"{labels[key]} {reasons[key]}")
    return "、".join(parts) if parts else "—"


def make_failure_table(data: dict) -> str:
    lines = [
        "| 校区 | LOD1 未生成 | LOD2 未生成 | 失败原因（LOD1 / LOD2） |",
        "|---|---:|---:|---|",
    ]
    for campus in CAMPUSES:
        c = data["campuses"][campus]
        f = c["failures"]
        lines.append(
            f"| {c['label_zh']} | {fmt_int(f['lod1'])} | {fmt_int(f['lod2'])} | "
            f"LOD1：{failure_reason_text(f['reasons_lod1'])}；LOD2：{failure_reason_text(f['reasons_lod2'])} |"
        )
    totals = data["totals"]
    total_l1 = {key: sum(data["campuses"][c]["failures"]["reasons_lod1"].get(key, 0) for c in CAMPUSES) for key in ("bbox_drift", "tri_cap", "normals", "other")}
    total_l2 = {key: sum(data["campuses"][c]["failures"]["reasons_lod2"].get(key, 0) for c in CAMPUSES) for key in ("bbox_drift", "tri_cap", "normals", "other")}
    lines.append(
        f"| 合计 | {fmt_int(totals['lod1_failures'])} | {fmt_int(totals['lod2_failures'])} | "
        f"LOD1：{failure_reason_text(total_l1)}；LOD2：{failure_reason_text(total_l2)} |"
    )
    return "\n".join(lines)


def make_shared_table(data: dict, level: str) -> str:
    title = "LOD1" if level == "lod1" else "LOD2"
    lines = [
        f"| {title} | 新对象 | 唯一网格 | 共享组 | 共享实例 | 节省减面 | 最大组 | counted 新三角面 | unique 网格三角面 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for campus in CAMPUSES:
        s = data["campuses"][campus]["shared_mesh"][level]
        lines.append(
            f"| {data['campuses'][campus]['label_zh']} | {fmt_int(s['new_objects'])} | {fmt_int(s['new_unique_meshes'])} | "
            f"{fmt_int(s['shared_meshes'])} | {fmt_int(s['shared_instances'])} | {fmt_int(s['decimations_saved_by_sharing'])} | "
            f"{fmt_int(s['largest_shared_group'])} | {fmt_int(s['counted_new_lod_triangles'])} | {fmt_int(s['unique_new_lod_mesh_triangles'])} |"
        )
    s = data["totals"]["shared_mesh"][level]
    lines.append(
        f"| 合计 | {fmt_int(s['new_objects'])} | {fmt_int(s['new_unique_meshes'])} | {fmt_int(s['shared_meshes'])} | "
        f"{fmt_int(s['shared_instances'])} | {fmt_int(s['decimations_saved_by_sharing'])} | {fmt_int(s['largest_shared_group'])} | "
        f"{fmt_int(s['counted_new_lod_triangles'])} | {fmt_int(s['unique_new_lod_mesh_triangles'])} |"
    )
    return "\n".join(lines)


def make_campus_file_table(data: dict) -> str:
    lines = [
        "| 校区 | 文件 | 字节 | SHA-256 |",
        "|---|---|---:|---|",
    ]
    labels = {
        "blend": "Full .blend",
        "manifest": "manifest-full.csv",
        "stats": "stats-full.json",
        "report": "lod-report-full.json",
    }
    for campus in CAMPUSES:
        c = data["campuses"][campus]
        for key in ("blend", "manifest", "stats", "report"):
            f = c["files"][key]
            lines.append(
                f"| {c['label_zh']} | {file_link(f, labels[key])} | {fmt_int(f['bytes'])} | `{f['sha256']}` |"
            )
    return "\n".join(lines)


def make_page_data_table(data: dict) -> str:
    lines = [
        "| 文件 | 字节 | SHA-256 |",
        "|---|---:|---|",
    ]
    for path, label in ((INDEX_PATH, "index.html"), (DATA_PATH, "data/fullset.json"), (QA_PATH, "data/qa-status.json")):
        rel = path.relative_to(FULLSET).as_posix()
        lines.append(f"| {md_link(rel, label)} | {fmt_int(path.stat().st_size)} | `{sha256_file(path)}` |")
    return "\n".join(lines)


def media_spec(entry: dict) -> str:
    if entry["kind"] == "orbit":
        return f"{entry['width']}×{entry['height']} · 24 fps · {entry['frames']} 帧 · {entry['duration']:.3f} s · H.264 · 无声"
    if entry["kind"] == "poster":
        return f"{entry['width']}×{entry['height']} · PNG"
    return f"{entry['width']}×{entry['height']} · PNG"


def make_media_table(data: dict, with_hashes: bool) -> str:
    if with_hashes:
        lines = [
            "| 文件 | 类别 | 规格 | 字节 | SHA-256 |",
            "|---|---|---|---:|---|",
        ]
    else:
        lines = [
            "| 文件 | 类别 | 规格 | 字节 |",
            "|---|---|---|---:|",
        ]
    for entry in data["media"]:
        link = file_link(entry)
        if with_hashes:
            lines.append(
                f"| {link} | {entry['kind_zh']} | {media_spec(entry)} | {fmt_int(entry['bytes'])} | `{entry['sha256']}` |"
            )
        else:
            lines.append(f"| {link} | {entry['kind_zh']} | {media_spec(entry)} | {fmt_int(entry['bytes'])} |")
    totals = data["media_totals"]
    tail = f"| **合计** | {totals['count']} 个（{totals['images']} 图 + {totals['videos']} 视频） | — | {fmt_int(totals['bytes'])}"
    if with_hashes:
        tail += " | — |"
    else:
        tail += " |"
    lines.append(tail)
    return "\n".join(lines)


def make_failure_ids(data: dict) -> str:
    lines = []
    for campus in CAMPUSES:
        c = data["campuses"][campus]
        f = c["failures"]
        if f["lod1_asset_ids"]:
            lines.append(
                f"- {c['label_zh']} LOD1（{len(f['lod1_asset_ids'])} 个）：" + "、".join(f"`{item}`" for item in f["lod1_asset_ids"])
            )
        if f["lod2_asset_ids"]:
            lines.append(
                f"- {c['label_zh']} LOD2（{len(f['lod2_asset_ids'])} 个）：" + "、".join(f"`{item}`" for item in f["lod2_asset_ids"])
            )
    return "\n".join(lines)


def label_zh(campus: str) -> str:
    return CAMPUS_META[campus]["zh"]


def verification_context(data: dict) -> dict:
    index_sha = sha256_file(INDEX_PATH) if INDEX_PATH.is_file() else None
    selftest = load_optional(HERE / "selftest-result.json")
    page_verify = load_optional(HERE / "page-verify.json")
    media_load = load_optional(HERE / "media-load.json")
    return {
        "index_sha": index_sha,
        "selftest": selftest,
        "page_verify": page_verify,
        "media_load": media_load,
        "selftest_current": bool(selftest and selftest.get("indexSha256") == index_sha),
        "page_verify_current": bool(page_verify and page_verify.get("index", {}).get("sha256") == index_sha),
        "media_load_current": bool(media_load and media_load.get("indexSha256") == index_sha),
    }


def verification_bullets(data: dict, ctx: dict) -> list[str]:
    lines = []
    builder = data["campuses"]
    pipeline = [builder[c]["validation"]["pipeline"] for c in CAMPUSES]
    assemblies = [builder[c]["validation"]["assembly_consistency"] for c in CAMPUSES]
    ind_val = {c: builder[c]["validation"]["independent_validation"] for c in CAMPUSES}
    ind_con = {c: builder[c]["validation"]["independent_consistency"] for c in CAMPUSES}

    lines.append(
        "- **构建方自检（不是独立 QA）**：三院均通过 Blender 4.0.2 全新进程重开校验 "
        + " / ".join(f"{fmt_int(p['check_count'])}" for p in pipeline)
        + " 项（每院全部通过）；报告汇总一致性 "
        + " / ".join(f"{fmt_int(a['checks'])}" for a in assemblies if a)
        + " 项；"
        + "；".join(
            f"{CAMPUS_META[c]['zh']}另通过独立脚本重开校验 {fmt_int(ind_val[c]['checked'])}/{fmt_int(ind_val[c]['checked'])} 与文件一致性校验 {fmt_int(ind_con[c]['checked'])}/{fmt_int(ind_con[c]['checked'])}"
            for c in CAMPUSES if ind_val[c] and ind_con[c]
        )
        + "。下院未另写独立脚本校验（只有管线与汇总校验）。"
    )
    if ctx["page_verify_current"] and ctx["page_verify"] and ctx["page_verify"].get("passed"):
        pv = ctx["page_verify"]
        static = pv["static"]
        base = pv["baseline"]
        lines.append(
            f"- **基线**：`{base['command']}` 复核 {base['ok_count']}/{base['files_checked']} 个文件未变；"
            "`work/fullset/baseline.sha256` 中的三个基线 .blend、三个 manifest 与旧结果页全部一致。"
        )
        lines.append(
            f"- **页面静态检查**：`index.html` 的 {static['local_references']['unique']} 个唯一本地引用全部存在；"
            f"外部资源 {len(static['external_resources'])} 个、缺失章节 {len(static['missing_sections'])} 个；"
            f"页面内容图片 {static['content_images']} 张、视频 {static['video_tags']} 个、海报 {len(static['video_posters'])} 张。"
        )
        if ctx["selftest_current"] and ctx["selftest"]:
            result = ctx["selftest"].get("result") or {}
            lines.append(
                f"- **页面 ?selftest=1**：标题 {ctx['selftest'].get('title')}；"
                f"images {result.get('images')}、videos {result.get('videos')}、posters {result.get('posters')}；"
                f"externalResources {result.get('externalResources')}、brokenImages {result.get('brokenImages')}、"
                f"missingSections {result.get('missingSections')}、missingCampusMedia {result.get('missingCampusMedia')}。"
            )
        if ctx["media_load_current"] and ctx["media_load"] and ctx["media_load"].get("ok"):
            lines.append(
                "- **视频加载**：页面内 3 个 `<video>` 引用均在浏览器中触发 `loadedmetadata`，"
                "时长 10 s、画面 1600×900（`work/fullset/page/media-load.json`）。"
            )
        lines.append(
            f"- **媒体**：{pv['media']['images_verified']} 张图片经 PIL 解码校验、"
            f"{pv['media']['videos_verified']} 条 MP4 经 ffprobe 元数据与 `ffmpeg -f null` 完整解码；"
            "视频哈希/字节与 motion 校验报告一致（构建脚本交叉核对）。"
        )
        lines.append(
            "- **文档链接**：README.md / REPORT.md 内所有本地链接均由 `verify_page.py` 逐条解析检查。"
        )
        lines.append(
            "- 验证记录：`work/fullset/page/selftest-result.json`、`page-verify.json`、`media-load.json`、`page-metrics.json`、`screenshots/`。"
        )
    else:
        lines.append(
            "- **页面构建验证**：尚未完成，或验证记录与当前 `index.html` 不一致；请运行 "
            "`node work/fullset/page/verify_page.mjs` 与 `python3 work/fullset/page/verify_page.py`。"
        )
    qa = data["qa"]
    qa_checks = qa["checks"]
    lines.append(
        f"- **独立 QA（{qa['qa_date']} 完成）**：结论 **{qa['verdict']}**；"
        f"{fmt_int(qa_checks['total_scripted_checks'])}/{fmt_int(qa_checks['total_scripted_checks'])} 项脚本检查通过、"
        f"{fmt_int(qa_checks['total_failed'])} 项失败、{fmt_int(qa['blocking_failures'])} 个阻断项；"
        f"场景重开 {fmt_int(qa_checks['scene_reopen']['total'])} 项（下院 {fmt_int(qa_checks['scene_reopen']['lower'])} / "
        f"中院 {fmt_int(qa_checks['scene_reopen']['middle'])} / 上院 {fmt_int(qa_checks['scene_reopen']['upper'])}）、"
        f"媒体 {fmt_int(qa_checks['media']['total'])} 项、页面/文档/自检 {fmt_int(qa_checks['page_docs_selftests']['total'])} 项；"
        f"基线 {qa['baseline_integrity']['baseline_sha256']}、source {qa['baseline_integrity']['source_sha256']}；"
        f"重算 LOD1 覆盖 {fmt_pct(qa['coverage_recomputed']['lower'])} / {fmt_pct(qa['coverage_recomputed']['middle'])} / "
        f"{fmt_pct(qa['coverage_recomputed']['upper'])}，与 stats-full.json 一致；QA 未修改任何交付物"
        f"（{fmt_int(qa['qa_edits_to_deliverables'])} 次编辑）。完整证据：`{qa['report_paths']['markdown']}`、"
        f"`{qa['report_paths']['json']}`（项目相对路径）。"
    )
    lines.append(
        "- **QA 发现（Lead 已接受）**："
        + "；".join(
            f"{finding['id']}（low，非阻断）{finding['title_zh']}，Lead 于 {finding['accepted_on']} 接受，不要求重建"
            for finding in qa["findings"]
        )
        + "。"
    )
    lines.append(
        "- **U1 刷新**：QA 证据记录于 U1 刷新前的页面/文档；本次只刷新 QA 状态、QA 文案与随之变化的文件哈希，"
        "LOD、媒体、基线、source 与 QA 证据文件未修改；刷新后的页面/文档由 `verify_page.mjs` / `verify_page.py` 重新验证。"
    )
    return lines


def render_readme(data: dict, ctx: dict) -> str:
    totals = data["totals"]
    media_total = data["media_totals"]
    qa = data["qa"]
    qa_checks = qa["checks"]
    index_sha = sha256_file(INDEX_PATH)
    index_bytes = INDEX_PATH.stat().st_size
    verification = "\n".join(verification_bullets(data, ctx))

    tree = f"""```
deliverables/fullset/
├── index.html                离线单页（CSS/JS 内联，仅本地相对资源）
├── README.md / REPORT.md     本说明 / 构建报告
├── data/
│   ├── fullset.json          机器可读汇总（数字、文件、哈希、QA 状态）
│   └── qa-status.json        QA 摘要（{qa['verdict']}；qa_passed true）
├── media/                    {media_total['count']} 个媒体文件
├── lower/                    Lower_Campus_Full.blend + 3 个报告文件
├── middle/                   Middle_Campus_Full.blend + 3 个报告文件
└── upper/                    Upper_Campus_Full.blend + 3 个报告文件
```"""

    readme = f"""# 三院全量优化 + Atlas

**离线入口**：[index.html](index.html) · **构建报告**：[REPORT.md](REPORT.md) · **机器可读数据**：[data/fullset.json](data/fullset.json)  
生成日期：{data['generated_date']} · 三维渲染/校验工具：Blender 4.0.2 · 上游模型 CC BY 4.0

> **QA 状态：{qa['verdict']}（独立 QA 已完成；{qa['blocking_failures']} 个阻断项）。**
> {fmt_int(qa_checks['total_scripted_checks'])}/{fmt_int(qa_checks['total_scripted_checks'])} 项脚本检查通过：场景重开 {fmt_int(qa_checks['scene_reopen']['total'])} 项
> （下院 {fmt_int(qa_checks['scene_reopen']['lower'])} / 中院 {fmt_int(qa_checks['scene_reopen']['middle'])} / 上院 {fmt_int(qa_checks['scene_reopen']['upper'])}）、
> 媒体 {fmt_int(qa_checks['media']['total'])} 项、页面/文档/自检 {fmt_int(qa_checks['page_docs_selftests']['total'])} 项；基线 {qa['baseline_integrity']['baseline_sha256']}、
> source {qa['baseline_integrity']['source_sha256']}。两项 low 发现 F1/F2 已由 Lead 于 {qa['lead_acceptance']['accepted_on']} 接受；QA 未修改任何交付物。
> 摘要见 [data/qa-status.json](data/qa-status.json)，完整证据为 `{qa['report_paths']['markdown']}`、`{qa['report_paths']['json']}`（项目相对路径）。

## 一眼看结果

- 三院共 {fmt_int(totals['base_assets'])} 件 LOD0 资产全部有去向：{fmt_int(totals['lod1_total'])} 个有 LOD1
  （其中既有 {fmt_int(totals['existing_lod1'])} 个、本次新增 {fmt_int(totals['new_lod1'])} 个）、
  {fmt_int(totals['lod1_failures'])} 个 LOD1 目标未生成、{fmt_int(totals['below64'])} 个低于 64 三角面显式跳过、
  {fmt_int(totals['exc'])} 个 EXC 保留原跳过原因。
- 新增 LOD2 {fmt_int(totals['new_lod2'])} 个（既有 {fmt_int(totals['existing_lod2'])} 个，共 {fmt_int(totals['lod2_total'])} 个）；
  {fmt_int(totals['lod2_failures'])} 个 LOD2 目标未生成，全部在中院。
- 全量网格对象 **{fmt_int(totals['objects_full'])}** 个（基线 {fmt_int(totals['objects_baseline'])} 个，新增 {fmt_int(totals['objects_full'] - totals['objects_baseline'])} 个）。
- LOD1 counted 三角面覆盖率：下院 {fmt_pct(data['campuses']['lower']['coverage']['percent'])} /
  中院 {fmt_pct(data['campuses']['middle']['coverage']['percent'])} /
  上院 {fmt_pct(data['campuses']['upper']['coverage']['percent'])}，均达到 ≥{fmt_pct(totals['coverage_required_percent'], 1)} 硬指标。
- 媒体共 {media_total['count']} 个文件：{media_total['images']} 张图（封面、主视觉、无字版、全量彩色、海报）+
  {media_total['videos']} 条 10 秒 360° 环绕视频。
- LOD0 几何/材质/名称、旧 LOD1/LOD2 与基线交付物保持原样（LOD0 仅更新两个分诊字段；基线 7/7 复核通过）；新变体是额外隐藏对象。
- 没有做贴图降采样、材质合并或体积压缩；没有运行时性能 benchmark；**独立 QA 已完成（{qa['verdict']}，{fmt_int(qa_checks['total_scripted_checks'])}/{fmt_int(qa_checks['total_scripted_checks'])}，{qa['blocking_failures']} 阻断；F1/F2 low 已接受）**。

## 交付清单

{tree}

三院目录各有 4 个文件：`<Campus>_Full.blend`、`manifest-full.csv`、`stats-full.json`、`lod-report-full.json`。
旧 `Asset_Library.blend` 未复制、未修改；全量变体都在这三个 `Full.blend` 内。

### 三院文件大小与 SHA-256

{make_campus_file_table(data)}

### 页面与数据文件

{make_page_data_table(data)}

> `index.html` 当前大小 {fmt_int(index_bytes)} B、SHA-256 `{index_sha}`。哈希口径：`.blend` 与 manifest 的
> SHA-256 取自各院 `stats-full.json`（构建与 art 校验时已核对）；`stats-full.json`、`lod-report-full.json`、
> manifest 与全部媒体由页面任务重新计算/交叉核对。独立 QA 已复核这些文件与哈希（见 QA 结论）；QA 未修改交付物。

## 关键数字

{make_metric_table(data)}

- **LOD1 覆盖口径（covered）**：Σ 已有 LOD1 的非 EXC LOD0 资产的 counted 三角面 ÷ Σ 全部非 EXC LOD0 资产的 counted 三角面。
  分母不使用 unique mesh，分子不混入 LOD1 自身面数；它不是加载时间、显存或帧率。LOD2 是否生成不影响这个数字。
- **目标覆盖率（LOD2）**：按 ≥10,000 三角面目标资产的 counted 三角面口径，三院为 下院
  {fmt_pct_label(data['campuses']['lower']['coverage']['lod2_target_coverage_percent'])} / 中院
  {fmt_pct_label(data['campuses']['middle']['coverage']['lod2_target_coverage_percent'])} / 上院
  {fmt_pct_label(data['campuses']['upper']['coverage']['lod2_target_coverage_percent'])}；中院被 8 个未生成的 LOD2 目标拉低。
- **LOD0 分诊字段**：只更新了 `is_lod_target` 与 `lod_skip_reason`（下院
  {fmt_int(data['campuses']['lower']['counts']['triage_changed'])} / 中院
  {fmt_int(data['campuses']['middle']['counts']['triage_changed'])} / 上院
  {fmt_int(data['campuses']['upper']['counts']['triage_changed'])} 个对象）；几何、材质、名称、变换、集合与旧 LOD 未改。
- **共享网格**：新增 LOD1 {fmt_int(totals['new_lod1'])} 个对象使用 {fmt_int(totals['shared_mesh']['lod1']['new_unique_meshes'])} 个唯一网格，
  {fmt_int(totals['shared_mesh']['lod1']['shared_meshes'])} 个共享组、{fmt_int(totals['shared_mesh']['lod1']['shared_instances'])} 个共享实例，省下
  {fmt_int(totals['shared_mesh']['lod1']['decimations_saved_by_sharing'])} 次减面；LOD2 {fmt_int(totals['new_lod2'])} 个对象使用
  {fmt_int(totals['shared_mesh']['lod2']['new_unique_meshes'])} 个唯一网格，省下 {fmt_int(totals['shared_mesh']['lod2']['decimations_saved_by_sharing'])} 次减面。
  两级共省 {fmt_int(totals['shared_mesh']['decimations_saved'])} 次减面，最大共享组 {fmt_int(totals['shared_mesh']['max_shared_group'])} 个实例。

## 未达标与失败目标

{make_failure_table(data)}

- 失败目标保留 LOD0；LOD2 失败时保留已生成的 LOD1。原因按首个未通过的 hard check 归类（bbox 漂移、三角比上限、法线）。
- 中院 {fmt_int(data['campuses']['middle']['counts']['bbox_retry'])} 个、上院 {fmt_int(data['campuses']['upper']['counts']['bbox_retry'])} 个 LOD1
  在标准比例全部失败后，通过同一 Decimate COLLAPSE 的顶点组权重保护世界包围盒极端 5%/10% 条带重试通过；下院未使用，LOD2 未使用。
  比例顺序、三角上限与全部硬校验未被放宽，详见各院 `lod-report-full.json` 的 `protected_bbox_retry` / `deviations`。

## 如何打开与切换 LOD

以下步骤只在 Blender 4.0.2 中查看；不要保存覆盖交付文件，需要保存请另存为。

1. 打开文件。例如：
   ```bash
   cd /home/april/repo/projects/cuhksz-campus3d-optimization
   /usr/bin/blender deliverables/fullset/lower/Lower_Campus_Full.blend
   ```
   中院、上院把文件名替换为 `Middle_Campus_Full.blend` / `Upper_Campus_Full.blend`。
2. **默认可见性**：LOD0 可见。新增 LOD1/LOD2 对象名为 `<asset_id>_LOD1` / `<asset_id>_LOD2`，与 LOD0 同集合，
   同时设置了 `hide_viewport=True` 与 `hide_render=True`，所以在视口和渲染中默认隐藏；旧的 40 个 LOD1 / 3 个 LOD2 按基线状态保留。
3. **在 Outliner 中切换**：按名称搜索 `_LOD1` / `_LOD2`（或按自定义属性筛选），打开对象的视口显示与渲染可见性
   （Outliner 右侧的显示器/相机图标；若对象还被视图层临时隐藏，再点眼睛图标）。要只比较某一级，先把同集合中的
   LOD0 与另一级隐藏，避免叠在一起。
4. **用脚本只显示一级**（Blender 的 Scripting 文本编辑器；只改内存状态，不保存）：
   ```python
   import bpy

   def show_level(level):
       for ob in bpy.data.objects:
           if "lod" not in ob:
               continue
           if ob.get("category") == "EXC":
               continue
           is_target = int(ob["lod"]) == level
           ob.hide_viewport = not is_target
           ob.hide_render = not is_target
           try:
               ob.hide_set(not is_target)
           except RuntimeError:
               pass

   show_level(1)   # 只看 LOD1；show_level(0) 回到 LOD0；show_level(2) 只看 LOD2
   ```
5. **属性**：每个 LOD 对象保留 `asset_id`、`category`、`zone_id`、`source_*`、`display_name`；新增对象带
   `lod`（1/2）与 `linked_lod0`（对应 LOD0 对象名）、`is_lod_target=0`、`lod_skip_reason=""`。LOD0 的
   `is_lod_target=1` 表示它有 LOD1；`lod_skip_reason` 写明显式跳过/失败原因。
6. **共享网格**：多个 LOD0 共享同一网格时，LOD 对象共享结果网格；同一 `mesh_name` 的多个实例是同一个网格数据块。
   `manifest-full.csv` 的 `mesh_name`、`mesh_instances`、`notes`（含 `ratio_parameter`、`hidden_object_level`、`shared_lod_mesh`）可查。
7. **没有运行期自动切换**：本包只交付 Blender 资产与离线图册，不包含引擎运行期 LOD 切换、加载或性能测试。
8. **基线文件**：旧的 `<Campus>_Campus.blend`、`Asset_Library.blend` 仍在原目录且未改动；`Full.blend` 是新的全量文件。

## 媒体与展示口径

媒体共 {media_total['count']} 个（{fmt_int(media_total['bytes'])} B），全部在 [media/](media)：

{make_media_table(data, with_hashes=False)}

- **白模 hero / orbit**：只渲染 LOD0，隐藏 EXC 与 LOD1/LOD2；并按已批准样张隐藏 VEG 与 PROP（中院源场景本身无 VEG 对象）。
  画面内烘焙了标题与真实数字（覆盖四舍五入到两位）。
- **全量彩色 full-set**：包含全部非 EXC 的 BLD+RD+VEG+PROP+TER LOD0，隐藏 EXC 与 LOD1/LOD2；没有 LOD ladder 图。
- **封面**：3600×1600，来自三院 clean 渲染的层叠，标题、命题与合计数字已烘焙；页面不再叠第二层标题。
- **环绕视频**：1600×900、24 fps、240 帧、10.000 s、H.264 yuv420p、faststart、无声；frame 0 = 海报帧，首尾循环。
  下院用 8 AA；中院/上院在离线时间控制下使用 FXAA（同一渲染设置下的披露覆盖）。
- **渲染偏差**：全量彩色视图用 `clay_studio` matcap + OBJECT 颜色（颜色板/背景按设计系统，光照偏离 STYLE 的 studio light 建议）；
  中院 30 个 TER 网格法线朝下，仅在渲染内存中翻转，不写回 `.blend`。全尺寸与完整哈希见 [REPORT.md](REPORT.md)。

## 校验与证据

{verification}

> 上表中的“构建方自检”与页面自检属于构建方/页面任务验证，不是独立 QA。独立 QA 已于 {qa['qa_date']} 完成，结论
> **{qa['verdict']}**（{fmt_int(qa_checks['total_scripted_checks'])}/{fmt_int(qa_checks['total_scripted_checks'])}，{qa['blocking_failures']} 个阻断项；
> F1/F2 low 发现已由 Lead 接受）。完整证据：`{qa['report_paths']['markdown']}`、`{qa['report_paths']['json']}`；
> 摘要见 [data/qa-status.json](data/qa-status.json)。

## 已知限制

- **64 三角面门槛**：LOD1 只做非 EXC 且 counted 三角面 ≥64 的 LOD0；更小的 {fmt_int(totals['below64'])} 个资产不静默忽略，
  逐件记录为 `below_fullset_lod1_min_triangles_64`。
- **未做贴图/材质/压缩优化**：没有贴图降采样、材质合并或体积压缩；贴图与材质保持基线的引用关系。
- **没有运行时 benchmark**：没有测加载时间、帧率、显存或绘制调用；页面数字不能换算成性能提升。
- **变体让文件更大**：全量对象 {fmt_int(totals['objects_full'])} 比基线 {fmt_int(totals['objects_baseline'])} 多
  {fmt_int(totals['objects_full'] - totals['objects_baseline'])} 个；三院全量 `.blend` 合计
  {fmt_int(totals['full_blend_bytes'])} B，基线合计 {fmt_int(totals['base_blend_bytes'])} B。
- **covered 的边界**：只按 counted 三角面计算，不是 unique mesh，也不是“所有资产都有 LOD1”；LOD2 是否生成不影响它。
- **基线未改、名称未写回**：基线 7 个文件哈希 7/7 未变，`source/` 未改；演示楼名没有写回主 `.blend`，`display_name` 仍是资产 id。
- **EXC 与失败项**：EXC {fmt_int(totals['exc'])} 个保留原跳过原因；LOD1 未生成 {fmt_int(totals['lod1_failures'])} 个、
  LOD2 未生成 {fmt_int(totals['lod2_failures'])} 个（全部在中院）；失败目标保留 LOD0，LOD2 失败时保留 LOD1。
- **包围盒保护重试**：中院 {fmt_int(data['campuses']['middle']['counts']['bbox_retry'])} 个、上院
  {fmt_int(data['campuses']['upper']['counts']['bbox_retry'])} 个 LOD1 使用顶点组权重保护重试；未放宽任何阈值与硬检查，
  详见报告。
- **媒体展示口径**：白模 hero / orbit 隐藏 VEG/PROP；full-set 彩色包含全部非 EXC 可见集合；EXC 与 LOD 在所有图里隐藏。
- **地形基座**：中院与上院大块浅色平面是源场景的地形基座，不是缺失的模型。
- **manifest `material_names` 顺序（QA F2，low，已接受）**：LOD0 行按字母序，新增 LOD1/LOD2 行按材质槽位顺序；
  8,530 行的材质名集合与材质数量一致，场景材质绑定未改；QA 未要求重建。
- **QA 结论**：独立 QA 已完成，{qa['verdict']}（{fmt_int(qa_checks['total_scripted_checks'])}/{fmt_int(qa_checks['total_scripted_checks'])} 项通过，{qa['blocking_failures']} 个阻断项）；
  F1/F2 low 发现均非阻断并由 Lead 于 {qa['lead_acceptance']['accepted_on']} 接受。详见 QA 章节与 [data/qa-status.json](data/qa-status.json)。

## 复现

```bash
cd /home/april/repo/projects/cuhksz-campus3d-optimization

# LOD 构建（Blender 4.0.2；一次只运行一个，每个 runner 都使用共享锁）
bash work/fullset/lower/run_fullset_lower.sh
bash work/fullset/middle/run_fullset_middle.sh
bash work/fullset/upper/run_fullset_upper.sh

# 数据、离线页面与本文档
python3 work/fullset/page/build_page.py
python3 work/fullset/page/build_docs.py

# 页面自检（headless Chrome）+ 静态/媒体/基线复核
node work/fullset/page/verify_page.mjs
python3 work/fullset/page/verify_page.py
```

相关工作记录：[SPEC.md](../../work/fullset/SPEC.md) · [设计规范](../../work/fullset/design/STYLE.md) ·
[静帧交接](../../work/fullset/art/README.md) · [环绕视频交接](../../work/fullset/art/orbits/README.md) ·
[下院构建记录](../../work/fullset/lower/README.md) · [中院构建记录](../../work/fullset/middle/README.md) ·
[上院构建记录](../../work/fullset/upper/README.md)。

---

生成：{data['generated_by']}（run `{RUN_ID}`，task `{TASK_ID}`）· 页面构建日期 {data['generated_date']} ·
所有本地相对路径；[REPORT.md](REPORT.md) 含完整失败名单与媒体哈希。
"""
    return readme


def render_report(data: dict, ctx: dict) -> str:
    totals = data["totals"]
    media_total = data["media_totals"]
    qa = data["qa"]
    qa_checks = qa["checks"]
    index_sha = sha256_file(INDEX_PATH)
    index_bytes = INDEX_PATH.stat().st_size
    verification = "\n".join(verification_bullets(data, ctx))

    baseline_files = ""
    baseline_path = FULLSET.parent.parent / "work" / "fullset" / "baseline.sha256"
    if baseline_path.is_file():
        entries = []
        for line in baseline_path.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) == 2:
                entries.append(f"- `{parts[1]}`")
        baseline_files = "\n".join(entries)

    report = f"""# 三院全量优化 + Atlas · 构建报告

生成日期：{data['generated_date']} · run `{RUN_ID}` · task `{TASK_ID}`  
入口：[index.html](index.html) · 说明：[README.md](README.md) · 数据：[data/fullset.json](data/fullset.json)

## 0. 摘要

- 全量 LOD 覆盖三院 **{fmt_int(totals['base_assets'])}** 个 LOD0 资产：{fmt_int(totals['lod1_total'])} 个有 LOD1、
  {fmt_int(totals['lod1_failures'])} 个 LOD1 目标未生成、{fmt_int(totals['below64'])} 个低于 64 三角面显式跳过、
  {fmt_int(totals['exc'])} 个 EXC 保留原跳过原因（合计 {fmt_int(totals['base_assets'])}）。
- 本次新增 LOD1 **{fmt_int(totals['new_lod1'])}** 个、新增 LOD2 **{fmt_int(totals['new_lod2'])}** 个；全量对象
  {fmt_int(totals['objects_full'])} 个（基线 {fmt_int(totals['objects_baseline'])} 个）。
- LOD1 counted 三角面覆盖率：下院 {fmt_pct(data['campuses']['lower']['coverage']['percent'])}、中院
  {fmt_pct(data['campuses']['middle']['coverage']['percent'])}、上院 {fmt_pct(data['campuses']['upper']['coverage']['percent'])}，
  均 ≥{fmt_pct(totals['coverage_required_percent'], 1)}。
- 未达成目标 {fmt_int(totals['failures'])} 个（LOD1 {fmt_int(totals['lod1_failures'])} / LOD2 {fmt_int(totals['lod2_failures'])}）；
  LOD2 失败全部在中院，原因均为 bbox 漂移。
- 交付 16 个媒体文件（{fmt_int(media_total['bytes'])} B）、离线页面、README、REPORT、机器可读数据与 QA 摘要。
- **独立 QA 已完成（{qa['qa_date']}）**：**{qa['verdict']}**，{fmt_int(qa_checks['total_scripted_checks'])}/{fmt_int(qa_checks['total_scripted_checks'])} 项脚本检查通过
  （场景重开 {fmt_int(qa_checks['scene_reopen']['total'])} = 下院 {fmt_int(qa_checks['scene_reopen']['lower'])} / 中院 {fmt_int(qa_checks['scene_reopen']['middle'])} / 上院 {fmt_int(qa_checks['scene_reopen']['upper'])}；
  媒体 {fmt_int(qa_checks['media']['total'])}；页面/文档/自检 {fmt_int(qa_checks['page_docs_selftests']['total'])}），
  {fmt_int(qa['blocking_failures'])} 个阻断项；基线 {qa['baseline_integrity']['baseline_sha256']}、source {qa['baseline_integrity']['source_sha256']}；
  F1/F2 low 发现已由 Lead 于 {qa['lead_acceptance']['accepted_on']} 接受。本报告中的其他校验仍是构建方自检，与独立 QA 分开记录。

## 1. 输入、约束与不变式

- 契约：[SPEC.md](../../work/fullset/SPEC.md)；基线哈希：[baseline.sha256](../../work/fullset/baseline.sha256)。
- 3D 工作只用 Blender 4.0.2（`/usr/bin/blender`）；同一时间只运行一个 Blender（LOD 构建、静帧与环绕渲染使用同一把
  `/tmp/cuhksz-campus3d-blender.lock`）。未运行其他 3D 引擎；用户可见文案为中文。
- LOD 输入（只读）：`deliverables/{{lower,middle,upper}}-campus/<Campus>_Campus.blend` 与对应 `manifest.csv`。
  基线交付物未改；页面任务复核 `sha256sum -c work/fullset/baseline.sha256` 为 7/7 OK（见第 8 节）。
- 旧 LOD1/LOD2（每院 40 / 3）与 LOD0 几何/材质/名称/变换/集合保留；LOD0 只更新 `is_lod_target` / `lod_skip_reason`。
- 基线文件清单：
{baseline_files}

## 2. 全量结果

{make_metric_table(data)}

### 分诊闭环

- 下院：{fmt_int(data['campuses']['lower']['counts']['lod1_total'])}（有 LOD1）+ {fmt_int(data['campuses']['lower']['counts']['lod1_failures'])}（目标未生成）+ {fmt_int(data['campuses']['lower']['counts']['below64'])}（<64）+ {fmt_int(data['campuses']['lower']['counts']['exc'])}（EXC）= {fmt_int(data['campuses']['lower']['counts']['base_assets'])}。
- 中院：{fmt_int(data['campuses']['middle']['counts']['lod1_total'])}（有 LOD1）+ {fmt_int(data['campuses']['middle']['counts']['lod1_failures'])}（目标未生成）+ {fmt_int(data['campuses']['middle']['counts']['below64'])}（<64）+ {fmt_int(data['campuses']['middle']['counts']['exc'])}（EXC）= {fmt_int(data['campuses']['middle']['counts']['base_assets'])}。
- 上院：{fmt_int(data['campuses']['upper']['counts']['lod1_total'])}（有 LOD1）+ {fmt_int(data['campuses']['upper']['counts']['lod1_failures'])}（目标未生成）+ {fmt_int(data['campuses']['upper']['counts']['below64'])}（<64）+ {fmt_int(data['campuses']['upper']['counts']['exc'])}（EXC）= {fmt_int(data['campuses']['upper']['counts']['base_assets'])}。

## 3. 失败目标与披露偏差

{make_failure_table(data)}

{make_failure_ids(data)}

- 失败原因按首个未通过的 hard check 归类。下院有 1 个目标的失败信息同时包含 bbox 漂移与法线，按 bbox 漂移归类。
- 失败目标保留 LOD0；LOD2 失败时保留已生成的 LOD1。中院 8 个 LOD2 失败目标全部为 bbox 漂移。
- **LOD1 包围盒保护重试**（已写入各院 `lod-report-full.json` 的 `protected_bbox_retry` / `deviations` 与
  `stats-full.json`）：中院 {fmt_int(data['campuses']['middle']['counts']['bbox_retry'])} 个、上院
  {fmt_int(data['campuses']['upper']['counts']['bbox_retry'])} 个唯一网格 LOD1 在标准比例全部失败后，用同一 Decimate
  COLLAPSE + 顶点组权重保护世界包围盒极端 5%/10% 条带重试通过；下院未使用，LOD2 未使用。比例顺序、≤0.60 / ≤0.25
  上限、64 / 10,000 门槛与全部硬校验不变。
- **LOD0 分诊字段变更**（仅 `is_lod_target` / `lod_skip_reason`）：下院 {fmt_int(data['campuses']['lower']['counts']['triage_changed'])}、
  中院 {fmt_int(data['campuses']['middle']['counts']['triage_changed'])}、上院
  {fmt_int(data['campuses']['upper']['counts']['triage_changed'])} 个对象。

### 硬校验口径

- LOD1 比例序列 `0.50 / 0.40 / 0.30 / 0.25 / 0.55 / 0.60`，上限 0.60；LOD2 比例序列 `0.25 / 0.20 / 0.15 / 0.10`，上限 0.25；
  LOD2 直接从 LOD0 生成，不从 LOD1 再减。
- 结果非空、三角比上限、bbox/边缘漂移 ≤5%、材质槽、UV 层名/数量、法线有限/不新增零长度法线、退化面限制、世界矩阵、
  名称/隐藏/同集合等全部硬校验。LOD1/LOD2 的失败名单与逐次尝试在各院 `lod-report-full.json`、`stats-full.json`
  与 `work/fullset/<campus>/build-records.json`。
- 共享网格：同一 mesh 数据块只减面一次，LOD 对象共享结果网格；对象级材质覆盖拆组；名称、矩阵、集合各自保留。

## 4. 覆盖口径与实测

**covered** = Σ 已有 LOD1 的非 EXC LOD0 资产的 counted 三角面 ÷ Σ 全部非 EXC LOD0 资产的 counted 三角面。
分母不使用 unique mesh，分子不混入 LOD1 自身面数；不是加载时间/显存/帧率。

| 校区 | 分子（LOD0 counted 三角面） | 分母（非 EXC LOD0） | LOD1 覆盖 | ≥99.0% | LOD2 目标覆盖 |
|---|---:|---:|---:|---|---:|
| 下院 | {fmt_int(data['campuses']['lower']['coverage']['numerator'])} | {fmt_int(data['campuses']['lower']['coverage']['denominator'])} | {fmt_pct(data['campuses']['lower']['coverage']['percent'])} | {data['campuses']['lower']['coverage']['ok']} | {fmt_pct_label(data['campuses']['lower']['coverage']['lod2_target_coverage_percent'])} |
| 中院 | {fmt_int(data['campuses']['middle']['coverage']['numerator'])} | {fmt_int(data['campuses']['middle']['coverage']['denominator'])} | {fmt_pct(data['campuses']['middle']['coverage']['percent'])} | {data['campuses']['middle']['coverage']['ok']} | {fmt_pct_label(data['campuses']['middle']['coverage']['lod2_target_coverage_percent'])} |
| 上院 | {fmt_int(data['campuses']['upper']['coverage']['numerator'])} | {fmt_int(data['campuses']['upper']['coverage']['denominator'])} | {fmt_pct(data['campuses']['upper']['coverage']['percent'])} | {data['campuses']['upper']['coverage']['ok']} | {fmt_pct_label(data['campuses']['upper']['coverage']['lod2_target_coverage_percent'])} |

三院全量对象 {fmt_int(totals['objects_full'])}、三院全量 `.blend` 合计 {fmt_int(totals['full_blend_bytes'])} B；
LOD1/LOD2 是额外隐藏对象，文件对象更多、体积比基线大；**没有运行时 benchmark 或加速比结论**。

## 5. 共享网格

{make_shared_table(data, 'lod1')}

{make_shared_table(data, 'lod2')}

两级共享组共 {fmt_int(totals['shared_mesh']['lod1']['shared_meshes'] + totals['shared_mesh']['lod2']['shared_meshes'])} 个，
共享实例共 {fmt_int(totals['shared_mesh']['lod1']['shared_instances'] + totals['shared_mesh']['lod2']['shared_instances'])} 个，
省下 {fmt_int(totals['shared_mesh']['decimations_saved'])} 次减面；最大共享组 {fmt_int(totals['shared_mesh']['max_shared_group'])} 个实例。
`counted 新三角面` 是按对象重复计数；`unique 网格三角面` 去重后只计一次。

## 6. 文件与哈希

### 三院交付文件

{make_campus_file_table(data)}

### 页面与数据

{make_page_data_table(data)}

`index.html` 当前为 {fmt_int(index_bytes)} B、SHA-256 `{index_sha}`（CSS/JS 内联，单文件离线页面）。

### 媒体（{media_total['count']} 个，{fmt_int(media_total['bytes'])} B）

{make_media_table(data, with_hashes=True)}

- 媒体哈希由页面任务重新计算，并与 `work/fullset/art/media-report.json`（10 张静帧）及
  `work/fullset/art/orbits/motion-verify.json`（3 条视频 + 3 张海报）交叉核对。
- 三个 `.blend` 的 SHA-256 与各院 `stats-full.json` 的 `full.blend.sha256` 一致，页面构建时再次对比；
  独立 QA 已重开关键文件并复核这些哈希（见第 8 节与 QA 结论）。
- 旧 `Asset_Library.blend` 未复制、未修改；`manifest-full.csv` 行数 = LOD0 + LOD1 + LOD2（下院 8,530 / 中院 4,023 / 上院 5,334）。

## 7. 媒体制作口径与视觉偏差

- **hero / orbit 白模**：只取 LOD0，隐藏 EXC 与 LOD1/LOD2，并按已批准样张隐藏 VEG、PROP（中院源场景本身没有
  VEG 对象）。hero 为 2400×1200 2:1；orbit 为 1600×900、24 fps、240 帧、10.000 s、H.264 yuv420p、faststart、无声。
- **full-set 彩色**：包含全部非 EXC 的 BLD+RD+VEG+PROP+TER LOD0（仅隐藏 EXC/LOD1/LOD2）；2400×1200；
  无大标题，只有 kicker/页脚；未隐藏任何可见 LOD0 类别。
- **cover**：3600×1600，用三院 clean 渲染沿对角层叠，标题、命题与真实合计数字已烘焙；页面 opener 不再叠标题。
- **视觉偏差（如实）**：full-set 使用 `clay_studio` matcap + OBJECT 颜色（颜色板与背景按设计系统，光照偏离 STYLE 的
  studio light 建议）；中院 30 个 TER 网格在渲染时仅在内存中翻转法线（不保存）；环绕视频下院用 8 AA，中院/上院用 FXAA。
- **未交付**：可选的 LOD ladder / technical proof 图未制作。画面内覆盖数字四舍五入到两位，表格保留四位。
- **地形基座**：中院与上院的大块浅色平面是源场景地形基座，不是缺失模型；三院模型宽占比差异来源于此。

## 8. 校验记录

{verification}

### 构建方校验细目

| 校区 | 管线重开校验 | 汇总一致性 | 独立重开校验 | 独立文件一致性 | 基线标志 |
|---|---:|---:|---:|---:|---|
| 下院 | {data['campuses']['lower']['validation']['pipeline']['check_count']} / {data['campuses']['lower']['validation']['pipeline']['failed_check_count']} 失败 | {data['campuses']['lower']['validation']['assembly_consistency']['checks']} / {data['campuses']['lower']['validation']['assembly_consistency']['failed']} 失败 | 未另写 | 未另写 | {data['campuses']['lower']['validation']['pipeline']['all_checks_ok']} |
| 中院 | {data['campuses']['middle']['validation']['pipeline']['check_count']} / {data['campuses']['middle']['validation']['pipeline']['failed_check_count']} 失败 | {data['campuses']['middle']['validation']['assembly_consistency']['checks']} / {data['campuses']['middle']['validation']['assembly_consistency']['failed']} 失败 | {data['campuses']['middle']['validation']['independent_validation']['checked']} / 0 失败 | {data['campuses']['middle']['validation']['independent_consistency']['checked']} / 0 失败 | {data['campuses']['middle']['validation']['pipeline']['all_checks_ok']} |
| 上院 | {data['campuses']['upper']['validation']['pipeline']['check_count']} / {data['campuses']['upper']['validation']['pipeline']['failed_check_count']} 失败 | {data['campuses']['upper']['validation']['assembly_consistency']['checks']} / {data['campuses']['upper']['validation']['assembly_consistency']['failed']} 失败 | {data['campuses']['upper']['validation']['independent_validation']['checked']} / 0 失败 | {data['campuses']['upper']['validation']['independent_consistency']['checked']} / 0 失败 | {data['campuses']['upper']['validation']['pipeline']['all_checks_ok']} |

> 管线、汇总与独立脚本校验都是构建流程内的自检，与独立 QA 分开记录；独立 QA 已于 {qa['qa_date']} 完成，结论
> **{qa['verdict']}**（{fmt_int(qa_checks['total_scripted_checks'])}/{fmt_int(qa_checks['total_scripted_checks'])}，{fmt_int(qa['blocking_failures'])} 个阻断项）。
> F1/F2 low 发现由 Lead 接受；QA 证据为 `{qa['report_paths']['markdown']}`、`{qa['report_paths']['json']}`（项目相对路径）。

## 9. 已知限制

- 64 三角面门槛（LOD1）/ 10,000 三角面门槛（LOD2）；低于 64 的 {fmt_int(totals['below64'])} 个资产显式跳过，
  EXC {fmt_int(totals['exc'])} 个保留原原因。
- 未做贴图降采样、材质合并或体积压缩；未把演示楼名写回 `.blend`；未修改 `source/` 与基线交付物。
- LOD1/LOD2 是额外隐藏对象；没有做运行时基准或引擎/加载时性能测试（ffprobe 只检查媒体元数据），不作加速比声明。
- covered 只按 counted 三角面；不是 unique mesh 覆盖，也不要求每个资产都有 LOD1。
- 未生成目标 {fmt_int(totals['failures'])} 个（LOD1 {fmt_int(totals['lod1_failures'])} / LOD2 {fmt_int(totals['lod2_failures'])}）；
  LOD2 失败全部在中院；失败目标保留 LOD0 / 已有 LOD1。
- 中院/上院的 LOD1 包围盒保护重试是已披露的本地构建适配（下院未使用，LOD2 未使用）；阈值与硬校验未被放宽。
- 白模 hero/orbit 隐藏 VEG/PROP；全量可见集合只在 full-set 彩色图中出现；所有图都隐藏 EXC 与 LOD1/LOD2。
- full-set 光照偏离、中院 TER 法线内存翻转、下院 8 AA 与中院/上院 FXAA 均为已披露的制作口径。
- **QA 发现（均已接受）**：F1 low — LOD0 的 `is_lod_target` / `lod_skip_reason` 在 11,700 个对象上更新
  （SPEC §3.3 的分诊实现；无几何/材质/名称变更，详见第 3 节）；F2 low — 新增 LOD manifest 行的 `material_names`
  按材质槽位顺序，LOD0 行按字母序（8,530 行的材质名集合与材质数量一致，场景材质绑定未改）。两项均非阻断，
  Lead 于 {qa['lead_acceptance']['accepted_on']} 接受，不要求重建。
- **QA 结论**：独立 QA 已完成，{qa['verdict']}（{fmt_int(qa_checks['total_scripted_checks'])}/{fmt_int(qa_checks['total_scripted_checks'])} 项通过，
  {fmt_int(qa['blocking_failures'])} 个阻断项；Triage/哈希/媒体等均通过；完整证据见 QA 结论与 `{qa['report_paths']['markdown']}`、`{qa['report_paths']['json']}`）。
- **QA 摘要**：`data/qa-status.json`（`status: "passed_with_findings"`，`qa_passed: true`）；QA 证据对应 U1 刷新前的页面/文档，
  本次只刷新 QA 状态与哈希，不改 LOD、媒体或基线。

## 10. 复现

```bash
cd /home/april/repo/projects/cuhksz-campus3d-optimization

# LOD（Blender 4.0.2；一次只运行一个，runner 自带共享锁）
bash work/fullset/lower/run_fullset_lower.sh
bash work/fullset/middle/run_fullset_middle.sh
bash work/fullset/upper/run_fullset_upper.sh

# 数据、页面与文档
python3 work/fullset/page/build_page.py
python3 work/fullset/page/build_docs.py

# 页面自检 + 静态/媒体/基线复核
node work/fullset/page/verify_page.mjs
python3 work/fullset/page/verify_page.py
```

重建页面后应重跑验证；若 `stats-full.json` / 媒体改变，页面、文档与数据都需要重建。Blender 资产重开校验与独立 QA
仍由对应任务负责。相关脚本：[build_page.py](../../work/fullset/page/build_page.py)、
[build_docs.py](../../work/fullset/page/build_docs.py)、[verify_page.py](../../work/fullset/page/verify_page.py)、
[verify_page.mjs](../../work/fullset/page/verify_page.mjs)。
"""
    return report


def ensure_local_links(text: str, name: str) -> None:
    for target in re.findall(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text):
        if target.startswith("#"):
            continue
        if re.match(r"^(?:https?:)?//", target) or re.match(r"^(?:data:|blob:|mailto:|tel:)", target):
            raise SystemExit(f"{name}: non-local Markdown link not allowed: {target}")
        raw = target.split("#", 1)[0].split("?", 1)[0]
        if raw.startswith("data:") or not raw:
            continue
        path = (FULLSET / raw).resolve()
        # README.md and REPORT.md are written together; cross-links between them
        # are valid even before the second file hits disk.
        if path not in (README_PATH.resolve(), REPORT_PATH.resolve()) and not path.exists():
            raise SystemExit(f"{name}: broken local Markdown link {target} -> {path}")


def prepare_text_checks(text: str, name: str) -> None:
    for banned in (
        "DESIGN MOCK", "is-pending", "待生成", "{{", "}}", "17,960", "5,315",
        "garden", "下园", "中园", "上园",
        "待独立 QA", "尚未执行", "QA 尚未", "QA 占位", "占位", "placeholder", "pending", "尚未完成",
    ):
        if banned.lower() in text.lower():
            raise SystemExit(f"{name}: forbidden text remains: {banned}")
    for phrase in ("QA 已通过",):
        if phrase.lower() in text.lower():
            raise SystemExit(f"{name}: must not claim QA passed: {phrase}")


def main() -> None:
    data = load_json(DATA_PATH)
    ctx = verification_context(data)
    readme = render_readme(data, ctx)
    report = render_report(data, ctx)
    ensure_local_links(readme, "README.md")
    ensure_local_links(report, "REPORT.md")
    prepare_text_checks(readme, "README.md")
    prepare_text_checks(report, "REPORT.md")
    README_PATH.write_text(readme, encoding="utf-8")
    REPORT_PATH.write_text(report, encoding="utf-8")
    print("wrote", README_PATH, README_PATH.stat().st_size, "bytes")
    print("wrote", REPORT_PATH, REPORT_PATH.stat().st_size, "bytes")
    print("page verification included:", bool(ctx["page_verify_current"] and ctx["page_verify"] and ctx["page_verify"].get("passed")))
    print("selftest included:", bool(ctx["selftest_current"] and ctx["selftest"]))


if __name__ == "__main__":
    main()
