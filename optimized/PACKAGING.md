# GitHub release packaging (v2.0)

This directory is the GitHub-facing copy of the 2026-12-23 **Full-set LOD + Fullset Atlas** work.

- **Models**: the three `*_Full.blend` files are GitHub Release v2.0 assets. They are not in this git tree
  because two of them exceed GitHub's 2 GiB per-file release limit; `Middle` and `Upper` are split into
  `part-aa` / `part-ab`. Per-campus `download.html` files contain direct links, sizes, SHA-256 values and
  rejoin commands. The full files, once rejoined, match the hashes in [README.md](README.md).
- **Reports and evidence**: `README.md`, `REPORT.md`, `QA.md` (under `work/fullset/qa/`), manifests, stats,
  LOD reports, data and media are included.
- **Adaptation**: repository links were rewritten to local paths; `.blend` links open the local download
  pages; two local-only legacy page links in `index.html` were replaced by local QA evidence links. One
  footnote integer from the local final review was corrected in the publication copy (LOD1 bbox failures
  65 → 57; total 65 LOD1 failures is unchanged). Model data, media, manifests, statistics and the hashes of
  the three full `.blend` files are unchanged.
- **QA scope**: the independent QA verdict `PASS WITH FINDINGS` (764/764 scripted checks, 0 blocking) applies
  to the original local snapshot. The publication copy changes only links / one footnote; the page selftest
  and local links were rechecked during packaging. The full QA report and machine JSON are under
  `work/fullset/qa/`.
- **Original source**: [Josh-Zhangccc/cuhk-sz-campus-3d-models](https://github.com/Josh-Zhangccc/cuhk-sz-campus-3d-models)
  v1.3 (`c6fe1e1`), CC BY 4.0. All 11,892 base assets were triaged; LOD0 is retained. No texture
  downsampling, material merging or runtime benchmark is included.
- **License**: CC BY 4.0; credit the original virtual-campus project team and the upstream repository.
