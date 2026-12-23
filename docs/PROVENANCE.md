# Provenance and version history

## v1.0 — 2026-10-04 (campus geometry)

- Source: Unity project **`aicuhk`** (Unity 6000.2.10f1), scenes
  `uppergarden.unity`, `middlegarden.unity`, `undergarden.unity`.
- Export: temporary Unity editor script (batch mode) → glTF 2.0 with embedded
  textures; verified headlessly in Blender 5.0; previews rendered with the Blender
  workbench engine.
- Published: three garden glTF/BLEND/FBX sets, five props, three minimap images
  (see the v1.0 release assets and `CHECKSUMS.txt`).

## v1.1 — 2026-12-02 (CARLA-oriented reference pack)

Source for the additions: the **`LGU`** virtual-campus project
(Tuanjie 1.8.5 / Unity 2022.3.62t7 fork). LGU is a later game shell around the
same campus: it contains the three gardens plus building interiors, characters,
gameplay systems and third-party asset packs.

**The three garden models were not re-exported, because they are the same files
that v1.0 already publishes.** Evidence:

| LGU source file | Bytes | v1.0 release asset | Bytes |
|---|---:|---|---:|
| `Assets/pictures/Up.fbx` | 1,319,558,660 | `uppergarden_Up.fbx` | 1,319,558,660 |
| `Assets/pictures/down.fbx` | 1,329,781,282 | `undergarden_down.fbx` | 1,329,781,282 |
| `Assets/pictures/music_school.fbx` | 3,837,157,133 | `middlegarden_music_school.fbx.part-aa` + `part-ab` | 3,837,157,133 |

The garden scenes also reference the same mesh GUIDs (`down.fbx` 5,056 instances,
`无标题.fbx` 697, `公交站.fbx` 165 in both the old and the LGU scene). LGU's last
commit is 2026-07-08, before the 2026-10-04 v1.0 export, so LGU is not a newer
garden either.

### What v1.1 adds

- `maps/` — 4K JPEG versions of the three minimap renders for documentation and
  manual lane tracing.
- `stations/` — 12 bus-stop anchors and 25 street-furniture placements extracted
  from the LGU scenes as CSV/GeoJSON.
- `manifest/scenes.json` — per-scene statistics and coordinate conventions.
- `docs/CARLA.md` — import/performance notes for the CARLA campus-bus project.

### What v1.1 does not add

No new garden geometry, no building interiors, no characters, no vehicles, no
gameplay systems. Those LGU assets are either irrelevant to a driving simulation,
too large to publish (the library 4th-floor `.blend` alone is 10.3 GB), or not
ours to redistribute.

### What v2.0 adds

- A full-set LOD layer for all three campus scenes: every one of the 11,892 base
  assets is triaged, with 5,250 new LOD1 and 616 new LOD2 variants; LOD0 and the
  existing 40 LOD1 + 3 LOD2 variants per campus are preserved. 65 LOD1 + 8 LOD2 targets did not
  pass the strict checks and are listed in `optimized/REPORT.md`.
- A Fullset Atlas (hero stills, three 10 s 360° orbit videos, a cover, full-set
  colour views) plus reports, manifests, statistics and independent QA evidence
  under [`optimized/`](../optimized/README.md).
- The optimized work is derived from the v1.3 scenes; no source geometry is
  changed. The three full `.blend` files are release assets (the Middle and Upper
  files are split because they exceed GitHub's 2 GiB per-file limit).

### Explicitly excluded from this repository

- **Building interiors** (library floors, classrooms, computer room, discussion
  rooms, corridors, etc.) — out of scope for the traffic simulation and very large.
- **Characters / NPCs / animation / voice / quests / combat / multiplayer /
  phone UI** — game content.
- **Third-party asset packs** — KriptoFX Water 2.0, Fantasy Skybox FREE,
  Supercyan Character Pack, the McLaren F1 model, Mirror and Unity MCP packages.
  These carry their own licenses and must not be redistributed under CC BY 4.0.
- **The 10.3 GB `图书馆四楼.blend` and other >2 GB files** — GitHub's per-file
  release limit is 2 GB; the current repo policy is to keep binaries in releases.

## Attribution

- The campus geometry was created by the **original virtual-campus project team**
  (campus meshes exported in 2025, props modelled in Blender 4.4).
- The conversion, redaction, documentation and the v1.1 reference data were
  produced by this repository's maintainer.
- CC BY 4.0 requires credit to the original team **and** this repository, a link
  to the license, and an indication of changes.

Personal identifiers embedded in the source FBX `DocumentUrl` metadata were
redacted before v1.0 publication via same-length byte replacement; file sizes and
structure are unchanged.
