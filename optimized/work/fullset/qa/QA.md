# Independent QA — Fullset LODs + Atlas

> **GitHub Release v2.0 发布包说明**：本 QA 报告针对 2026-12-23 的本地交付快照（见 `work/fullset/qa/qa.json`）。GitHub 发布副本只适配了页面/文档链接、把 `.blend` 改为 Release 分卷下载说明，并修正了终审指出的一处脚注数字笔误；模型、媒体、manifest、统计数据与 `.blend` 哈希未改。报告中页面/文件的旧哈希仍为本地快照值，详见 [PACKAGING.md](../../../PACKAGING.md)。

- **Run / task:** `run-mxyxlpui-5iun` / `qa`
- **Reviewer:** independent QA reviewer (agent-9); read-only toward deliverables
- **Date:** 2026-12-23
- **Project root:** `/home/april/repo/projects/cuhksz-campus3d-optimization`
- **Verdict:** **PASS WITH FINDINGS** — no blocking failures. **764 scripted checks, 0 failed**, plus supplementary
  evidence (OCR of title text, decoded-orbit motion, raw corner-normal re-checks, contact-sheet inspection,
  43-file SHA-256 inventory). Two low-severity findings are listed in §4; neither requires a rebuild unless
  the lead wants strict §3.4 prop preservation (F1) or manifest column-order consistency (F2).

QA wrote **only** under `work/fullset/qa/**` (plus /tmp scratch) and edited no deliverable, baseline or source file.

## 1. Result at a glance (independently recomputed from the reopened .blend files)

| | Lower | Middle | Upper | Total |
|---|---:|---:|---:|---:|
| LOD0 assets | 5,625 | 2,924 | 3,343 | **11,892** |
| EXC (skipped, old reason) | 50 | 7 | 15 | 72 |
| below 64 tris (explicit skip) | 2,928 | 1,916 | 1,541 | 6,385 |
| LOD1 targets (≥64) | 2,647 | 1,001 | 1,787 | 5,435 |
| existing LOD1 (preserved) | 40 | 40 | 40 | 120 |
| **new LOD1** | **2,553** | **954** | **1,743** | **5,250** |
| LOD1 objects total | 2,593 | 994 | 1,783 | 5,370 |
| existing LOD2 (preserved) | 3 | 3 | 3 | 9 |
| **new LOD2** | **309** | **102** | **205** | **616** |
| LOD2 objects total | 312 | 105 | 208 | 625 |
| base objects | 5,668 | 2,967 | 3,386 | 12,021 |
| **full objects** | **8,530** | **4,023** | **5,334** | **17,887** |
| base / full mesh datablocks | 5,146 / 7,330 | 2,961 / 4,015 | 3,123 / 4,777 | |
| LOD0 counted tris | 14,023,864 | 10,576,874 | 59,800,993 | |
| non-EXC LOD0 counted tris | 13,996,804 | 10,575,278 | 59,799,301 | |
| **LOD1 counted-triangle coverage** | **99.1759%** | **99.7930%** | **99.9400%** | min 99.1759% |
| LOD1 target coverage (≥64 tris) | 99.6174% | 99.9616% | 99.9974% | |
| LOD2 target coverage (≥10k tris, not a gate) | 100% | 88.2162% | 100% | |
| LOD1 target failures | 54 | 7 | 4 | 65 |
| LOD2 target failures | 0 | 8 | 0 | 8 |
| LOD0 objects whose triage props changed | 5,535 | 2,877 | 3,288 | 11,700 |
| image / material / collection count | 415 / 656 / 26 | 321 / 400 / 26 | 156 / 286 / 26 | |
| independent scene checks | 184 / 0 failed | 187 / 0 failed | 187 / 0 failed | 558 |

Failure reasons recomputed from the reports: LOD1 — bbox drift 57, tri cap 7, normals 1; LOD2 — bbox drift 8.
Failure asset sets match the recorded `lod1_failure_asset_ids` / `lod2_failure_asset_ids` exactly. Every failed
target still has its LOD0; all 8 middle LOD2 failures still have their LOD1. Middle's 8 LOD2 misses are the
documented reason its LOD2 target coverage is 88.2162%; only LOD1 coverage has the SPEC 99.0% gate, and all
three campuses pass it.

Edge case checked: lower `LC_TER_000229` has a new LOD2 but its LOD1 failed (bbox drift, recorded). That follows
the SPEC's independent LOD2 target definition (≥10,000 tris) and the expected new-LOD2 count of 309; its LOD0
has the LOD1-failure skip reason and `is_lod_target=0`.

## 2. What was verified, and how

### 2.1 Independent Blender reopen (read-only, one process at a time)

Every base and full blend was reopened in its **own fresh Blender 4.0.2 process** through
`work/fullset/qa/run_blender.sh`, which takes `/tmp/cuhksz-campus3d-blender.lock` and waits for
`pgrep -x blender` to be empty before exec. QA wrote its own `dump_scene.py` (independent of the owners'
`base-snapshot.json` / validators) and hashed every object, mesh, material node graph, image, collection and
scene-shell fact. All six snapshots are in `work/fullset/qa/data/`.

- **LOD0:** all 11,892 base LOD0 objects still present. Names, geometry content hashes (vertex coordinates,
  loop topology, polygon ranges, material indices, UV data), tri counts, material datablocks and links,
  UV layer names, custom-normal/smoothing flags, parent, modifiers, vertex groups, matrices, hidden flags,
  collections and **packed image SHA-256s** are unchanged from the base. Scene shell (cameras/lights/worlds/
  texts/collections tree/units/frame) unchanged. No non-mesh or `__fullset_*` temporary objects remain.
- **Old LODs:** all 40 LOD1 + 3 LOD2 per campus are byte-for-byte equivalent at the object fact level and their
  mesh content hashes are unchanged. (Base mesh sets are preserved; 43 old LOD meshes per campus.)
- **New LOD objects (verified for every object, not just samples):** name is exactly `<asset_id>_LOD<1|2>`;
  `lod`/`linked_lod0`/`asset_id` correct; inherited props (`category`, `zone_id`, `display_name`, `source_*`)
  match LOD0; `is_lod_target=0`, `lod_skip_reason=""`; hidden in viewport and render; same collection; identical
  world matrix (max delta 0.0); no modifiers; no vertex groups; same material-slot names/links; same UV layer
  names with finite UVs; finite corner normals and zero zero-length normals on non-degenerate faces; degenerate
  face count within source×1.05+5; custom-normal/smoothing rule satisfied; non-empty; mesh not the LOD0 mesh.
  Triangle-ratio caps are respected (max actual LOD1 ratio 0.5993555 / 0.5967742 / 0.6000000; LOD2 exactly 0.25
  or lower). World bbox drift ≤5% on both size and edges (max LOD1 4.9913% / 4.7357% / 4.7620%; max LOD2
  3.6430% / 4.6356% / 1.9453%).
- **Meshes/objects not edited:** new mesh set equals exactly the meshes referenced by new LOD objects (no
  orphan/extra meshes), and no variant mesh is shared with a LOD0. Old meshes are unchanged. The only base-mesh
  fact excluded from the "unchanged" comparison is the corner-normal digest; see §6.
- **LOD2 provenance:** `build_fullset_lods.py` copies the LOD0 group object (`ob0.copy()`); independently,
  the per-asset LOD2/LOD1 counted-triangle ratio has median **0.5** for all 615 new LOD2 targets that also have
  LOD1 (consistent with 0.25 of LOD0 / 0.5 of LOD0), not 0.25.
- **Shared meshes:** for every LOD0 mesh group (split by object-level material overrides), all created LOD
  objects for a campus/level share exactly one decimated mesh; no LOD mesh is shared across different LOD0 mesh
  groups; groups are fully covered or have no members (failures accounted). Aggregates computed from the scene
  equal `stats-full.json`: LOD1 5,250 objects / 4,607 unique meshes / 56 shared groups / 699 shared instances /
  643 decimations saved / max group 57; LOD2 616 / 285 / 10 / 341 / 331 / 57. Largest groups:
  lower 46, middle 2, upper 57 (LOD1 and LOD2).
- **Coverage:** independently recomputed numerator/denominator from LOD0 counted triangles:
  99.1759% / 99.7930% / 99.9400% — exactly matching stats; all ≥99.0%. Triage closure
  (`with LOD1 / target failures / below-64 / EXC`) matches for every LOD0 and for both manifests/stats.
- **Failure records:** each asset in the LOD1/LOD2 failure lists is a genuine target with no variant at that
  level; each has a reason and attempts; manifest/LOD0 props carry the same triage information. The 65 + 8
  failures are honest non-attainment, not silent drops.

### 2.2 Manifests, stats and reports

- `manifest-full.csv` headers equal the baseline header; row counts **8,530 / 4,023 / 5,334**; `object_name`
  unique and equal to the scene's mesh-object set; LOD1/LOD2 row counts 2,593/994/1,783 and 312/105/208;
  one LOD0 row per asset; base object rows all present; **old LOD rows are unchanged**; LOD0 rows changed only
  in `notes` / `is_lod_target` / `lod_skip_reason`; new rows are exactly the new objects.
- Every row was compared against the scene for lod, linked LOD0, triangles, material count and name multiset,
  mesh name, mesh_instances, collection path, visibility flags, triage flags/reasons, asset/category/zone/
  display name and campus: **all match** except the material-name ordering finding (F2).
- LOD0 triage rules: EXC keeps `excluded_category_exc`; below-64 gets
  `below_fullset_lod1_min_triangles_64`; a target with LOD1 has `is_lod_target=1` and empty skip reason; a
  target without LOD1 has `fullset_lod1_failed:…`; base top-40 targets remain `is_lod_target=1` with empty
  reason. Manifest triage counts match `stats-full.json` (2,593 + 54 + 2,928 + 50, etc.).
- `stats-full.json` and `lod-report-full.json`: targets, new counts, failure sets, coverage, shared-mesh
  savings, mesh datablock counts, tri counts, image counts, file bytes/SHA-256, validation SHA-256, ratio
  allowed sets/distribution sums, substitution ratios (their definition includes preserved old LOD1s:
  total LOD1 counted tris / LOD0 tris of all assets with a LOD1 — 0.49989306 etc.), protected-retry entries
  (middle 10, upper 24, lower/LOD2 none), and deviations all reconcile with the scene/reports.
  Policy thresholds read from the reports: 64 / 10,000 tris, ratios `[.5,.4,.3,.25,.55,.6]` / `[.25,.2,.15,.1]`,
  caps 0.60 / 0.25, bbox 5%, COLLAPSE — all match SPEC.
- Owner pipeline/assembly reports exist and are internally consistent (41/41 checks + 27/27 assembly for all
  campuses; middle independent scripts 42 + 44 checks; upper 44 + 44 checks; lower has none, as disclosed).

### 2.3 Baselines and provenance

- `sha256sum -c work/fullset/baseline.sha256`: **7/7 OK** (three blends, three manifests, results.html).
- `sha256sum -c work/standard/source.sha256`: **7/7 OK** (source untouched).
- 54 non-fullset files under `deliverables/` and `source/` were checked for mtimes: **0** are newer than
  2026-12-23 00:00 (the overnight run); no baseline deliverable was rewritten.
- 43 files were SHA-256/size-inventoried (`data/files.json`), including all 12 fullset LOD/report files,
  16 media files, page/docs/data, the 7 baseline files and the three base stats files.
- Key deliverables match `stats-full.json` / `data/fullset.json` / README / REPORT byte sizes and SHA-256
  (e.g. Lower Full `58e18794…1780` 1,523,739,352 B; Middle Full `b682f7a3…79a1` 3,378,910,640 B;
  Upper Full `7d7c1360…261c` 3,130,129,996 B).

### 2.4 Media (13 PNG + 3 MP4, 84,815,281 B total)

- PNGs: cover **3600×1600**; 9 campus stills (hero / hero-clean / fullset) **2400×1200**; 3 orbit posters
  **1600×900**; all RGB. SHA-256 and bytes match `data/fullset.json`, `art/media-report.json` (10 stills) and
  `art/orbits/motion-report.json` (videos + posters).
- MP4s: each exactly 1 video stream + 0 audio; **h264 High, yuv420p, 1600×900, 24/1 fps, 240 frames,
  10.000 s**, `moov` before `mdat` (faststart). `ffprobe -count_frames` reads 240; a full
  `ffmpeg -f null` decode returns rc 0 with empty stderr for all three. `motion-report` totals match actual
  (video bytes 38,219,257; poster bytes 5,426,664).
- Poster = loop frame 0: each poster is **pixel-identical** to `work/fullset/art/orbits/<campus>/composite/frame_0000.png`
  (240 composite frames present: 0000..0239); decoded video frame 0 vs poster PSNR is 39.82 / 39.37 / 39.40 dB.
- 360°/motion evidence: decoded frames 0/60/120/180/239 show substantive per-quarter motion, and frame 239 is
  closer to frame 0 than the half-turn frame in all three (`evidence/orbit-motion.json`). Camera code uses
  `az = az0 + 360*i/240` and frame 240 is intentionally not written. Contact-sheet inspection
  (`work/fullset/art/orbits/contact-sheet.png`) shows the expected three camera angles.
- Titles: OCR of the three hero stills, cover and three posters (`evidence/ocr_media.txt`) reads the true
  numbers, e.g. lower hero `5,625 …新増 2,553 LOD1 / 309 LOD2 / LOD1 覆盖 99.18%`; cover
  `11,892 … 5,250 LOD1 / 616 LOD2 / 全量对象 17,887 / 最低 99.18%`; middle/upper hero and posters likewise.
  No SPEC target numbers (2,607/961/1,747, 5,315, 624, 17,960) appear.
- Reconciles with the lead's expected "10 stills": deliverables is 13 PNGs total = cover + **9** 2400×1200
  stills + 3 posters (the cover is 3600×1600). All SPEC dimensional minima are met.

### 2.5 Offline page, data, README/REPORT, selftests

- Independent headless-Chrome run of `index.html?selftest=1`:
  `<title>FULLSET_SELFTEST_PASS</title>`; selftest JSON: images 7, videos 3, posters 3, localResources 34,
  `externalResources: []`, `brokenImages: []`, `missingSections: []`, `missingCampusMedia: []`,
  required sections `top,lower,middle,upper,results,files,limits,qa` all present.
  Captured DOM: `evidence/fullset_selftest_dom.html`.
- Independent headless-Chrome run of baseline `deliverables/campus-standard/results.html?selftest=1`:
  **`RESULTS_SELFTEST_PASS`**, `passed: true`, images 9, externalResources 0, brokenImages [], all six sections
  true, hasExamples true. Captured DOM: `evidence/results_selftest_dom.html`.
- Static page: **34** unique local references, all resolve; 0 external; 0 `@import`/network APIs; all major
  deliverables linked (the 12 LOD/report files, 16 media, README, REPORT, data/fullset.json, qa-status.json);
  extras are the two allowed baseline nav links. Required ids present. No `DESIGN MOCK`, `is-pending` or
  “待生成”. Page text contains all key facts (11,892 / 5,250 / 616 / 17,887 / 99.1759 / 73 / 6,385, per-campus
  counts, 5,370 / 625, 5,435 / 633) and none of the SPEC target figures.
- QA placeholder: the page says independent QA has not run and does not claim a pass; `data/qa-status.json`
  has `status: "pending"`, `qa_passed: false`, `not_a_qa_report: true`. This is accurate as of the reviewed
  artifacts and was **not counted as a failure** (lead has reserved the post-QA refresh for the page owner).
- `README.md` and `REPORT.md`: 40 and 38 unique local links respectively, **all resolve**, 0 external; every
  64-hex token corresponds to a real files hash; the tables' byte counts and hashes match actual files; totals
  and limitations are consistent with stats (11,892 / 5,250 / 616 / 17,887 / 73 / 6,385 / 99.1759% minimum;
  failures, EXC, below-64, texture/material limits, no runtime benchmark, no QA-pass claim, baseline/source
  unchanged, three triage props disclosed). No other 3D-engine names and no "garden" naming in new prose.
  Failure lists in REPORT match the reports (54/7/4 LOD1 + 8 LOD2).
- `data/fullset.json`: totals, per-campus counts, coverage, failure reasons/asset ids, shared-mesh metrics,
  builder validation counts, byte totals, media hashes/sizes, qa status, source-of-truth patterns and
  baseline integrity all reconcile with the stats/reports/files.
- Visual consistency was sanity-checked via the two owner contact sheets and the OCR above; a full aesthetic
  re-judgement was not performed (see §7).

### 2.6 Random/adversarial samples

Seeded `random.Random(20261223)`: 12 new LOD objects + 10 base LOD0 + 6 old LOD objects per campus (84 total)
were sampled and individually re-checked in `analysis_*.json` (hidden/same collection/materials/UV/matrix/bbox;
base invariance; old-LOD preservation). All sample checks passed. Every-object checks (not just samples) cover
all 11,892 LOD0 objects, 5,866 new variants, 129 old variants and all 17,887 manifest rows.

## 3. Check counts / evidence inventory

| Suite | Checks | Failed |
|---|---:|---:|
| Scene analysis — lower (`data/analysis_lower.json`) | 184 | 0 |
| Scene analysis — middle (`data/analysis_middle.json`) | 187 | 0 |
| Scene analysis — upper (`data/analysis_upper.json`) | 187 | 0 |
| Media (`data/media-check.json`) | 64 | 0 |
| Page/docs/selftests (`data/page-check.json`) | 142 | 0 |
| **Total scripted** | **764** | **0** |

The page/docs suite includes the two baseline/source SHA-256 checks and the baseline/source mtime sweep.
Supplementary evidence (not in the 764): OCR of 7 titled stills; orbit frame-motion/loop analysis; raw
corner-normal delta analysis; contact-sheet inspection; 43-file hash inventory; 54-file mtime sweep;
84-object random sample (also covered by the exhaustive checks).

## 4. Findings (severity-ranked; none blocking)

### F1 — Low / contract wording: two LOD0 triage props changed on 11,700 objects

- **Observed:** `is_lod_target` changed on 5,250 LOD0 objects (all newly LOD1-covered assets); `lod_skip_reason`
  changed on all 11,700 re-triaged LOD0 objects (5,535 / 2,877 / 3,288). No other object prop changed; no
  geometry/topology/UV/material/name/matrix/collection/image change; old LODs untouched.
- **Why it is a finding:** SPEC §3.4 (`work/fullset/SPEC.md:117`) asks for LOD0 "unchanged names/props/…",
  while §3.3 (`SPEC.md:105-106`) requires LOD0 triage fields to be updated consistently. The builds updated
  both the manifest and the blend props and documented the exception in every per-campus
  `stats-full.json` / `lod-report-full.json` (`deviations.lod0_triage_props_only`), in README/REPORT
  (`deliverables/fullset/README.md:23`, `REPORT.md:28,61,92`) and in the page limits
  (`deliverables/fullset/index.html:2341`).
- **Recommendation:** Lead records this as the intended §3.3 triage implementation; no asset rebuild needed.
  If strict §3.4 prop preservation is required, revert only these two props on LOD0 and rerun the affected
  validators/reports/page hashes; asset data and the manifest triage can stay as is.

### F2 — Low / cosmetic: new LOD manifest rows list material names in slot order, LOD0 rows sorted

- **Observed:** all 8,530 rows' `material_names` multisets and `materials`/`material_slots` counts match the
  scene, but the baseline/LOD0 rows store the names sorted alphabetically while new LOD rows preserve slot
  order. Affected new multi-material rows: **245 of 255** (lower 238/244, middle 1/4, upper 6/7).
  Examples: `deliverables/fullset/lower/manifest-full.csv:3551` (LOD0, sorted) vs `:7246` and `:8277`
  (LOD1/LOD2, slot order). No material datablock, slot link or scene material order changed.
- **Recommendation:** No rebuild; if the manifest is ever regenerated, either sort new rows too or document
  that material-name order follows slot order. README/REPORT currently do not mention this per-row convention.

## 5. Follow-ups (post-QA; not failures at review time)

- **U1 — refresh the QA placeholder.** `deliverables/fullset/data/qa-status.json`, the page `#qa` section,
  `data/fullset.json` and the README/REPORT QA wording still say QA has not run. The lead reserved this update
  for the page owner after the verdict. Because those files (and their recorded SHA-256/byte tables) change,
  rerun `build_page.py → build_docs.py` and re-verify links/hashes afterwards. This review covers the
  pre-refresh artifacts.
- **U2 — lower work README:** `work/fullset/lower/README.md` predates the final lower deliverables
  (lead acknowledged). Deliverable stats/reports are authoritative; this QA independently reopened and checked
  lower (184/184 checks). Not user-facing.
- **U3 — QA status files:** once U1 is done, update `work/fullset/qa/qa.json`/QA.md with the new page hash if the
  page/README/REPORT bytes change (the underlying asset checks do not need to be re-run).

## 6. Methodology notes

- **Corner-normal digest noise.** 2 lower and 132 middle base meshes had a different
  `corner_normals_sha256` after reopen, but all hard geometry/topology/UV/material/custom-normal flag hashes
  matched. Re-dumping raw float32 normals in fresh processes showed this is Blender recalculation
  nondeterminism: for middle `Mesh233` base→base reopens differ by up to 2.05e-4 component-wise and full→full
  reopens by 1.52e-4; lower base→base differs by ≤3.6e-12. QA therefore excluded only this digest from
  “base meshes unchanged”; details in `evidence/normals-noise.json`. This is not evidence of an edit.
- **Stats substitution ratio definition** includes the preserved old LOD1s (total LOD1 counted tris / LOD0
  tris of all assets with a LOD1); numbers reconcile exactly under that definition. No new-only mismatch.
- **Chosen decimation ratios** are build-time metadata: QA checked allowed sets, distribution sums and actual
  final tri caps/bbox drift, not a re-derivation of each chosen parameter.
- **Render inclusion**: hero/orbit hide VEG+PROP (white-eligible 2,897 / 1,123 / 2,246); full-set LOD0
  non-EXC counts 5,575 / 2,917 / 3,328; matches the render scripts and `art/media-verify.json`. QA did not
  re-render, but checked delivered pixels/dimensions/titles and read the scripts.
- **`art/media-verify.json` / `motion-verify.json`** are owner evidence; their headline numbers were
  independently reproduced by QA's own PIL/ffprobe/ffmpeg/corner-normal scripts.

## 7. Limitations / not verified

- No re-render of stills/videos; QA validated files, metadata, decode, titles via OCR, and motion/loop evidence,
  not an aesthetic re-delivery.
- No audit of owners' process history (staging, historical single-Blender enforcement) beyond final files,
  logs and QA's own locked serial Blender runs.
- No runtime performance benchmark (none claimed).
- Visual/aesthetic acceptance remains a design/human judgement; the documented lighting/AA/radius/hide-cat
  deviations are accepted as disclosed by the lead and reproduce within the delivered media.
- The pending QA placeholder is intentionally left for the page owner (U1).

## 8. Exact reproduction commands (from the project root)

```bash
cd /home/april/repo/projects/cuhksz-campus3d-optimization
sha256sum -c work/fullset/baseline.sha256
sha256sum -c work/standard/source.sha256
python3 work/fullset/qa/check_files.py --out work/fullset/qa/data/files.json

# independent snapshots: base_lower manually, then the other five serial via the same lock wrapper
bash work/fullset/qa/run_blender.sh -b deliverables/lower-campus/Lower_Campus.blend --factory-startup \
  --python-exit-code 1 --python work/fullset/qa/dump_scene.py -- \
  --label base-lower --out work/fullset/qa/data/base_lower.json
bash work/fullset/qa/dump_all.sh    # full-lower, base-middle, full-middle, base-upper, full-upper

for c in lower middle upper; do
  python3 work/fullset/qa/analyze_scene.py --campus "$c" \
    --files work/fullset/qa/data/files.json --out "work/fullset/qa/data/analysis_$c.json"
done
python3 work/fullset/qa/verify_media_qa.py --out work/fullset/qa/data/media-check.json

# headless Chrome selftests
PROFILE=$(mktemp -d /tmp/qa-chrome-XXXXXX)
timeout 90 google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --disable-extensions --allow-file-access-from-files --user-data-dir="$PROFILE" \
  --virtual-time-budget=25000 --dump-dom \
  "file:///home/april/repo/projects/cuhksz-campus3d-optimization/deliverables/fullset/index.html?selftest=1" \
  > work/fullset/qa/tmp/fullset_dom.html
rm -rf "$PROFILE"
PROFILE=$(mktemp -d /tmp/qa-chrome-XXXXXX)
timeout 90 google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --disable-extensions --allow-file-access-from-files --user-data-dir="$PROFILE" \
  --virtual-time-budget=15000 --dump-dom \
  "file:///home/april/repo/projects/cuhksz-campus3d-optimization/deliverables/campus-standard/results.html?selftest=1" \
  > work/fullset/qa/tmp/results_dom.html
rm -rf "$PROFILE"
python3 work/fullset/qa/verify_page_docs_qa.py --out work/fullset/qa/data/page-check.json

# supplementary: title OCR (from /home/april/repo)
cd /home/april/repo
connectors/ocr-cli/ocr-cli \
  projects/cuhksz-campus3d-optimization/deliverables/fullset/media/lower-hero.png \
  projects/cuhksz-campus3d-optimization/deliverables/fullset/media/middle-hero.png \
  projects/cuhksz-campus3d-optimization/deliverables/fullset/media/upper-hero.png \
  projects/cuhksz-campus3d-optimization/deliverables/fullset/media/cover.png \
  projects/cuhksz-campus3d-optimization/deliverables/fullset/media/lower-orbit-poster.png \
  projects/cuhksz-campus3d-optimization/deliverables/fullset/media/middle-orbit-poster.png \
  projects/cuhksz-campus3d-optimization/deliverables/fullset/media/upper-orbit-poster.png \
  --min-score 0.4 --out projects/cuhksz-campus3d-optimization/work/fullset/qa/tmp/ocr_media.txt
cd /home/april/repo/projects/cuhksz-campus3d-optimization

# orbit frame extraction (frames 0/60/120/180/239 per video) → evidence/orbit-motion.json
ffmpeg -v error -nostdin -y -i deliverables/fullset/media/lower-orbit.mp4 \
  -vf "select=eq(n\,60)" -frames:v 1 work/fullset/qa/tmp/orbit_frames/lower-60.png

# raw corner-normal re-checks (mesh lists documented in evidence/normals-noise.json)
bash work/fullset/qa/run_blender.sh -b <base or full blend> --factory-startup --python-exit-code 1 \
  --python work/fullset/qa/dump_normals.py -- --meshes '<affected mesh names>' \
  --out-dir work/fullset/qa/tmp/normals_<tag>

python3 work/fullset/qa/build_qa_json.py --out work/fullset/qa/qa.json
```

## 9. Evidence index

| Path | Contents |
|---|---|
| `work/fullset/qa/qa.json` | machine-readable consolidated QA (verdict, 764 checks, metrics, findings, commands) |
| `work/fullset/qa/data/files.json` | 43-file size/SHA-256 inventory, baseline/source 7/7 checks, mtime sweep |
| `work/fullset/qa/data/base_{lower,middle,upper}.json` / `full_*.json` | QA's own fresh-Blender snapshots |
| `work/fullset/qa/data/analysis_*.json` | per-campus check lists, metrics, failure sets, random samples |
| `work/fullset/qa/data/media-check.json` | 64 media checks + per-file ffprobe/PSNR facts |
| `work/fullset/qa/data/page-check.json` | 142 page/data/docs/selftest checks and smoke-test JSON |
| `work/fullset/qa/evidence/fullset_selftest_dom.html` | FULLSET_SELFTEST_PASS DOM (title + JSON) |
| `work/fullset/qa/evidence/results_selftest_dom.html` | RESULTS_SELFTEST_PASS DOM (title + JSON) |
| `work/fullset/qa/evidence/ocr_media.txt` | OCR text of 3 hero stills, cover, 3 posters |
| `work/fullset/qa/evidence/normals-noise.json` | corner-normal nondeterminism measurement |
| `work/fullset/qa/evidence/orbit-motion.json` | decoded frame-motion/loop-end evidence |
| `work/fullset/qa/evidence/environment.json` | Blender/ffmpeg/Chrome/Python versions, host |
| `work/fullset/qa/logs/` | Blender dump logs and Chrome selftest stderr |
