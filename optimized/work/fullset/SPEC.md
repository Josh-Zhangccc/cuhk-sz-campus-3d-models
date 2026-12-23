# Fullset + Atlas · swarm ground rules (2026-12-23 overnight)

Project root: `/home/april/repo/projects/cuhksz-campus3d-optimization` (below: `P`).

This is the shared contract for every agent in the overnight run. Read it before writing anything.
If a detail is not specified here, inspect the repo and choose the most conservative option; do not
invent numbers or overwrite reviewed baseline deliverables.

## 1. What the user asked for

> “继续做！成果图很好，我很喜欢。开 swarm，把整套资产都优化掉。我完全离线，我希望等我起来的
> 时候是很好看的建模。”

Two outcomes, both required:

1. **Full-set optimization** of all three campuses: every one of the 11,892 base assets is triaged;
   heavy assets get LOD1/LOD2, including props / vegetation / terrain (not only the old top-40 BLD).
2. **A beautiful, consistent Atlas**: high-res hero images of all three campuses, 360° orbit videos,
   a combined cover, and one offline gallery page. It should feel like the already-approved
   `deliverables/samples/` showcase, extended to the whole set.

The user is offline and will wake up later. Deliver a complete, self-consistent result, not a plan.

## 2. Hard constraints

- **Only Blender 4.0.2** (`/usr/bin/blender`) for 3D work. No other engine/platform names in new
  user-facing text. Do not modify `source/` (read-only upstream; CC BY 4.0).
- **Never run two Blender processes at once on this host.** 27 GB RAM; previous runs documented
  memory pressure. The swarm DAG is mostly serial on purpose. You may run non-Blender work in
  parallel. Never run Blender concurrent with another task that may launch Blender.
- **Do not modify the existing baseline deliverables** under
  `deliverables/{lower,middle,upper}-campus/`, `deliverables/campus-standard/`,
  `deliverables/samples/`, `source/`, or the project-root `README.md` (only the final integration
  task may edit README/docs). Verification uses `work/fullset/baseline.sha256`.
- **Do not touch unrelated root-repo changes** (`wiki/`, `PLAN*.md`, `.dsh-swarm/`). The project
  directory itself is gitignored; do not make git commits.
- Use absolute paths or paths relative to `P`; log commands. No `rm -rf` on computed paths; delete
  only your own temp files, one at a time, after checking the absolute path.
- User-facing text in Chinese, with Upper / Middle / Lower Campus = 上院 / 中院 / 下院. Upstream
  filenames containing "garden" may be quoted only as filenames. Never call the campuses "garden" /
  "园" in new prose.
- All new user-facing pages must be **offline**: no network requests, no remote fonts/images/CSS.
- Truthfulness: no fabricated counts, timings, performance claims, QA outcomes or file sizes.
  Compute from real files/output. Distinguish "LOD0 retained" from "runtime speed-up".

## 3. Full-set LOD policy (new `fullset/1.0`, not a replacement for the old top-40 standard)

Inputs (immutable): base `deliverables/<campus>-campus/<Campus>_Campus.blend` and `manifest.csv`.
Outputs (new): `deliverables/fullset/{lower,middle,upper}/...`. The base files stay byte-identical.

### 3.1 Targets

For each campus, use the LOD0 objects (all 11,892 base assets, EXC included for triage):

- `LOD1` target: non-EXC LOD0 object with **counted triangles >= 64**.
- `LOD2` target: non-EXC LOD0 object with **counted triangles >= 10,000**.
- All EXC objects are skipped and keep their old reason. Non-EXC assets below 64 tris are
  explicitly triaged as skipped (`below_fullset_lod1_min_triangles_64`), not silently ignored.
- Existing LOD1/LOD2 objects (40/3 per campus) must be preserved exactly. Add only missing variants.
- Every LOD0 asset must appear exactly once in the new manifest and carry a triage reason.

Expected target counts from the baseline manifests (verify against the actual scene; if they differ,
stop and report; do not silently “fix” inputs):

| campus | LOD0 objects | ≥64 tris | existing LOD1 | new LOD1 | ≥10k tris | existing LOD2 | new LOD2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lower | 5,625 | 2,647 | 40 | 2,607 | 312 | 3 | 309 |
| Middle | 2,924 | 1,001 | 40 | 961 | 113 | 3 | 110 |
| Upper | 3,343 | 1,787 | 40 | 1,747 | 208 | 3 | 205 |
| total | 11,892 | 5,435 | 120 | 5,315 | 633 | 9 | 624 |

Final expected object counts if all succeed: 8,584 / 4,038 / 5,338 (total 17,960). Some failures can
be recorded, but final LOD1 counted-triangle coverage must remain **>=99.0% per campus**.
Coverage = sum of LOD0 counted triangles of assets that have a LOD1 / sum of all non-EXC LOD0
counted triangles. Do not use unique-mesh triangles for this coverage figure.

### 3.2 Decimation / acceptance

- LOD1: Decimate `COLLAPSE`; try ratios `[0.50, 0.40, 0.30, 0.25, 0.55, 0.60]`; accept the first
  passing. LOD2: try `[0.25, 0.20, 0.15, 0.10]`. Record every chosen ratio.
- Hard rejects: empty result; tri ratio >0.60 (LOD1) or >0.25 (LOD2); world/mesh bbox size or edge
  drift >5% (existing helper semantics); material slot/datablock mismatch; UV layer name/count
  mismatch; non-finite UV/normals; zero-length normals newly introduced on non-degenerate faces;
  degenerate faces > source * 1.05 + 5; world matrix changed.
- Preserve custom normals when the source has them; smooth/uniform normals otherwise. Do not edit
  LOD0. Do not use modifiers other than Decimate on copies.
- **Shared meshes**: if several LOD0 objects share one mesh datablock, decimate that mesh once and
  create LOD objects that share the resulting LOD mesh. Unless an object uses object-level material
  overrides that would make sharing lossy; then use a separate decimated mesh for that object.
  Keep object-level props/names/matrices/collections/hide flags unique per object. This is essential
  for the big instanced prop/vegetation wins (Lower bollards, Upper trees/leaves/props). Never share
  an LOD mesh with its LOD0.
- LOD object name `<asset_id>_LOD<n>`; set `lod`, `linked_lod0` (LOD0 object name), keep
  `asset_id`/`category`/`zone_id`/source fields/display_name; `is_lod_target=0`,
  `lod_skip_reason=""`; object-level hidden for viewport+render. Same collection as LOD0.
- LOD2 should be generated from LOD0, not by decimating a LOD1 copy.
- Save via a staging file under `work/fullset/<campus>/staging/`, reopen, validate, then copy/rename
  atomically into the deliverable. Verify with a fresh Blender reopen. Log everything.

### 3.3 Outputs per campus

`deliverables/fullset/<campus>/`:

- `<Campus>_Full.blend` (e.g. `Lower_Campus_Full.blend`)
- `manifest-full.csv` — same columns as base manifest plus new LOD rows; LOD0 triage fields updated
  consistently (`is_lod_target=1` for any LOD0 with LOD1; clear skip reason; small/EXC reasons
  explicit; existing top-40 metadata preserved where still true).
- `stats-full.json` — base vs full counts, object counts, LOD1/LOD2 counts, coverage, substitution
  triangle ratio, unique mesh counts, file bytes, sha256, triage reasons, QA flags.
- `lod-report-full.json` — per-campus policy, thresholds, target counts, new LOD counts, failures
  with exact reasons, LOD1/LOD2 ratio distributions, shared-mesh savings, validation results.
- Do not copy the old `Asset_Library.blend`; note that the old library (top-40 assets) remains and
  this pass adds variants inside the full `.blend`.

### 3.4 Validation for each full file (actual reopen)

Assert at minimum: all base LOD0 asset ids still present with unchanged names/props/tri counts/
materials/images; old LOD1/2 still present and unchanged; new LOD1/2 names match regex, are unique,
hidden, in the same leaf collection; all LOD1/2 geometry non-empty and under caps; materials/UV match
their LOD0; no new images missing; EXC still hidden; collections unchanged. Write a JSON check report
in `work/fullset/<campus>/` and include headline results in stats. Report any non-attainment honestly.

## 4. Visual art direction (Atlas)

Keep the approved sample's visual language (deep navy/teal background, soft glow/grain, white clay
model, serif Chinese + Space Grotesk Latin, teal accent). Extend it; do not redesign it into
something else. All final images must use LOD0 only (hide LOD1/2 + EXC), rendered from the final
full `.blend` files. Use Blender 4.0.2 Workbench for the model alpha pass (matcap clay_studio,
single clay color, cavity, transparent film) and compose with PIL. Do not save changes to `.blend`.

Must deliver in `deliverables/fullset/media/`:

1. Three **hero stills**, 16:9 or 2:1, at least 2400 px wide: Lower / Middle / Upper, each with the
   same title system and accurate fullset stats (base assets, LOD1, LOD2, coverage). Compose the
   campus model large and readable, with no clipping through the title; choose the most flattering
   camera per campus. Clean/untitled variants are useful for the cover.
2. Three **360° orbit videos**, 10 s, 1600×900, 24 fps, H.264 mp4, 240 frames, title overlay matching
   the sample. All three campuses. Hiding VEG/PROP for the white hero pass is allowed if it matches
   the approved sample, but the page should also show the full asset set in at least one view
   (see item 4).
3. One **combined cover** image (at least 3600×1600, 2.25:1 or wider) with all three campuses; a
   composed triptych/cascade on the shared dark background. It must look intentional, with clean
   margins and legible titles. Use transparent model renders if useful.
4. A **full-set / colour view**: at least one still per campus that includes the complete visible
   asset set (BLD+RD+VEG+PROP+TER, EXC/LOD hidden), with a restrained architectural-maquette
   palette (e.g. ivory buildings, sage vegetation, graphite roads, muted accents) to show the
   “whole set”. If a colour pass does not look acceptable after a quick test, deliver a full-asset
   white/clay render instead and say so; do not ship a muddy image. Optional: LOD-ladder proof
   (LOD0/LOD1/LOD2 details) for each campus.

Rendering performance notes: `work/samples/showcase/render_workbench_view.py` already supports
hero/orbit with Workbench; lower orbit rendered ~1.5 s/frame. Use 8 AA if time permits; avoid
concurrent Blender. Images should be sharp; avoid JPEG artifacts on title text.

## 5. Gallery page and docs

`deliverables/fullset/index.html` — one offline, self-contained page. It must:

- open with a strong cover/hero and a one-line “三院全量优化 + Atlas” proposition;
- show the three campus sections (hero, orbit video, full-set/colour view, key stats);
- show the actual optimization results: baseline vs full LOD counts, coverage, LOD1/LOD2 totals,
  file sizes, and a clear definition of “covered” (no speed-up claim);
- link every major deliverable (full `.blend`s, manifests, reports, videos, images);
- state limits honestly: LOD1 threshold 64 tris (tiny assets deliberately skipped), texture
  downsampling/material merges not done, no runtime benchmark claim, base deliverables untouched,
  names not written back;
- use only local relative links; `?selftest=1` must produce `<title>FULLSET_SELFTEST_PASS</title>`
  and check local assets/no external resources/no broken images.
- use the same CSS/typography system as the sample page, refined, responsive, readable.

`deliverables/fullset/README.md` + `REPORT.md` should give exact numbers, files, how to open/toggle
LODs, and limitations. Final integration also updates the project root `README.md` and
`docs/verification.md` with the new entry, and may add one link from `deliverables/samples/index.html`
and/or the old results page nav — only those explicitly assigned files.

## 6. QA / review / truthfulness

- Independent QA must reopen the full `.blend`s in Blender 4.0.2, check counts/coverage/old
  invariants, confirm base file hashes unchanged (`work/fullset/baseline.sha256`), check media
  metadata/decode (ffprobe + ffmpeg null decode), page selftest, local refs, and baseline regressions
  (`results.html?selftest=1` still `RESULTS_SELFTEST_PASS`).
- The independent reviewer may not edit deliverables; findings go to `work/fullset/final-review/`.
- If QA/review finds a problem, the owner fixes it and re-runs the affected checks; do not paper
  over failures. No claim in the page may exceed what the work JSON proves.

## 7. File ownership summary

| area | allowed writer |
|---|---|
| `work/fullset/SPEC.md`, `work/fullset/baseline.sha256` | lead (already written) |
| `work/fullset/design/**` | visual design task |
| `work/fullset/{lower,middle,upper}/**` + `deliverables/fullset/{lower,middle,upper}/**` | corresponding LOD build task only |
| `work/fullset/art/**` + `deliverables/fullset/media/**` | visuals task |
| `work/fullset/page/**` + `deliverables/fullset/index.html` + `deliverables/fullset/{README,REPORT}.md` + `deliverables/fullset/data/**` | page task |
| `work/fullset/qa/**` | QA task |
| root `README.md`, `docs/verification.md`, selected nav links | integration task only |
| `work/fullset/final-review/**` | final reviewer only |
| `source/**`, baseline deliverables | nobody |

`deliverables/fullset/**` is a new tree; do not touch baseline deliverables. If a task needs a change
outside its ownership, report it in its final message instead of editing it.

## 8. Useful facts

- Baseline: 11,892 base assets, 12,021 objects (120 LOD1 + 9 LOD2), 72 EXC, 12 Zones, 892 images,
  zero missing images, source hashes unchanged. Project-only Blender 4.0.2.
- Baseline manifests columns include `asset_id, category, object_name, lod, triangles, ...,
  collection_path, mesh_name, is_lod_target, lod_skip_reason`. Use actual headers.
- Baseline `is_lod_target=1` only for old top-40 buildings. New fullset must not pretend old
  `lod-targets.json` describes full coverage; write new reports.
- Shared heavy groups (counted): Lower bollard parts (~46 instances each) and Upper trees/leaves/
  large prop (~57/27/25/13 instances) — shared-mesh handling is the key optimization. Middle is
  mostly unique buildings.
- Host: 16 cores, 27 GB RAM, 727 GB free at run start. Blender startup ~10-20 s; base loads ~1-10 s.
- Existing helpers: `work/<campus>-campus/build_lods.py`, `lod_utils.py` (strict top-40 checks),
  `work/samples/showcase/render_workbench_view.py`, `compose_hero.py`, `compose_orbit.py`.
  Reuse what helps, but the new policy and reports must stand on their own.
- Sample page style: `deliverables/samples/index.html`; approved hero: `showcase/lower-hero.png`.
- Naming data: `deliverables/samples/naming/names.json` (not to be written into the .blend).
