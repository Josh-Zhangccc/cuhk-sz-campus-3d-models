# CUHK-Shenzhen Campus 3D Scene Assets

3D scene assets of the **CUHK-Shenzhen campus** (Upper Garden / Middle Garden / Lower Garden, plus props), extracted from an abandoned Unity virtual-campus project and converted into portable formats.

Intended use: a campus traffic simulation study (bicycles / buses), or any other reuse of the campus models.

> **v2.0 (2026-12-23) — full-set LOD optimization + Fullset Atlas.** Full-set triage of all **11,892**
> base assets: **5,250 new LOD1** and **616 new LOD2** variants, with LOD1 counted-triangle coverage
> **99.18% / 99.79% / 99.94%** (Lower / Middle / Upper). **65 LOD1 + 8 LOD2 targets** did not pass the
> strict checks and are listed in the reports. LOD0 is retained (the three full `.blend` files total
> ≈ **8.03 GB**); no runtime speed-up is claimed. Independent QA: **PASS WITH FINDINGS**, 764/764 checks,
> 0 blocking. Details: [`optimized/README.md`](optimized/README.md) ·
> [v2.0 release](https://github.com/Josh-Zhangccc/cuhk-sz-campus-3d-models/releases/tag/v2.0).

> **v1.1 (2026-12-02)** adds a CARLA-oriented **reference pack** — 4K maps, 12 bus-stop
> anchors, 25 street-furniture placements, a scene manifest and import notes. It adds
> **no new garden geometry**: the three garden FBX are unchanged from v1.0. See
> [`docs/PROVENANCE.md`](docs/PROVENANCE.md) for the evidence and
> [`docs/CARLA.md`](docs/CARLA.md) for the import notes.

> **v1.2 (2026-12-02)** adds a **vehicle asset** — a 12 m school bus with a
> CARLA-compatible four-wheel skeleton, previews and UE4.26 import notes
> (`vehicles/SchoolBus_AIE1903/`). It is a low-poly stand-in with correct dimensions,
> not a scan of a real bus.

> **v1.3 (2026-12-02)** replaces the v1.2 procedural stand-in with the **production
> 12 m campus bus** (`vehicles/CampusBus_AIE1903/`): original project mesh, scaled to
> 12 m, four wheels separated and rigidly skinned to the CARLA four-wheel skeleton,
> with previews, verification and UE4.26 import notes. v1.2 remains available as a
> historical release.

---

## Repository layout

| Location | Content |
|---|---|
| `previews/` | Rendered preview images (Blender workbench) of the three converted scenes |
| `unity_scenes/` | Original Unity scene files (`.unity`, YAML) — they record how every object is placed in the scene |
| `tools/` | Headless Blender scripts used for verification and preview rendering |
| `maps/` | 4K JPEG versions of the three minimap renders (v1.1) |
| `stations/` | Bus-stop and street-furniture placements extracted from the Unity scenes (v1.1) |
| `manifest/` | Machine-readable scene statistics and coordinate conventions (v1.1) |
| `vehicles/` | 12 m production campus bus with CARLA four-wheel skeleton (v1.3) |
| `optimized/` | **v2.0** full-set LOD optimization + offline Atlas: media, reports, manifests, QA (`.blend` files in the release) |
| `docs/` | Export summary, provenance, and CARLA import notes |
| `CHECKSUMS.txt` | SHA-256 checksums of every release asset |
| **Release assets (v1.0)** | All large binary files — see table below |

All large files live in the [Releases](../../releases) section, not in the git tree, because several exceed GitHub's 100 MB repository file limit.

## Reference pack (v1.1)

Small files that live in the git tree (no release download needed):

| File | Content |
|---|---|
| `maps/uppergarden_map_4k.jpg`, `maps/undergarden_map_4k.jpg`, `maps/middlegarden_map_4k.jpg` | 4K versions of the in-game minimap renders, for documentation and manual lane tracing |
| `stations/bus_stops.csv` / `.geojson` | 12 bus-stop anchors (Unity scene coordinates) |
| `stations/props.csv` | 37 placements: bus stops, street lights, lanterns, signs, rabbit statues |
| `manifest/scenes.json` | Per-scene triangles/vertices/textures, source files, coordinate conventions |
| `docs/CARLA.md` | What to import, scale/axis, performance and known limitations |

The maps are **not georeferenced** and the bus stops are **in-game placements**, not
a verified shuttle route — see the READMEs in `maps/` and `stations/` before using them
as metric ground truth.

## Vehicle assets (v1.3)

| File | Content |
|---|---|
| `vehicles/CampusBus_AIE1903/CampusBus_AIE1903.fbx` | Binary FBX, Skeletal Mesh + skinning; 7.5 MB |
| `vehicles/CampusBus_AIE1903/CampusBus_AIE1903.blend` | Blender 4.0.2 source (mesh + armature + skinning) |
| `vehicles/CampusBus_AIE1903/previews/` | Three 800×600 Cycles previews |
| `vehicles/CampusBus_AIE1903/README.md` | Dimensions, six camera mounts, UE4.26 import steps |
| `vehicles/CampusBus_AIE1903/verify.txt` | Re-import verification: 22 PASS / 0 FAIL |
| `vehicles/CampusBus_AIE1903/` scripts | Scaling, wheel separation, rigging, rendering, verification |

Specs: **12.000 × 3.1477 × 3.5875 m** bounding box (width/height include mirrors and
roof equipment), wheelbase 5.273 m, front/rear track 2.584 / 2.220 m, wheel radius
0.544 m; **102,144 vertices / 144,839 triangles / 39 materials**; 5 bones with the
exact CARLA four-wheel skeleton names (`Vehicle_Base`,
`Wheel_Front_Left/Right`, `Wheel_Rear_Left/Right`); wheel bones at wheel centres.

The mesh is the original project bus, scaled uniformly to 12 m; the four wheels were
separated by geometry and rigidly skinned to the wheel bones. It is not a procedural
stand-in. The v1.2 procedural `SchoolBus_AIE1903` folder has been removed from `main`;
its release remains available for history.

## Full-set optimization (v2.0)

The v2.0 release adds a full-set LOD layer to the three campus scenes and an offline Atlas.
LOD0 is preserved and old LOD1/LOD2 variants are unchanged.

![Fullset Atlas cover](optimized/media/cover.png)

| | Lower | Middle | Upper | Total |
|---|---:|---:|---:|---:|
| base assets (LOD0) | 5,625 | 2,924 | 3,343 | 11,892 |
| LOD1 objects (old + new) | 2,593 | 994 | 1,783 | 5,370 |
| LOD2 objects (old + new) | 312 | 105 | 208 | 625 |
| LOD1 counted-triangle coverage | 99.1759% | 99.7930% | 99.9400% | min 99.1759% |
| full objects | 8,530 | 4,023 | 5,334 | 17,887 |

- LOD1 threshold: ≥64 counted triangles; LOD2 threshold: ≥10,000. Shared LOD0 meshes are decimated once.
- **73 targets** (65 LOD1 + 8 LOD2) did not pass the strict checks; they keep LOD0 and are listed in
  [`optimized/REPORT.md`](optimized/REPORT.md). Triage covers every base asset (EXC and below-threshold
  objects have explicit skip reasons).
- The full `.blend` files are release assets because Middle (3.38 GB) and Upper (3.13 GB) exceed GitHub's
  2 GiB per-file limit: Lower is one asset, Middle and Upper are each split into two parts. Per-campus
  download pages, sizes, SHA-256 values and rejoin commands: [`optimized/README.md`](optimized/README.md).
- Reports, manifests, statistics, QC evidence and an offline Atlas (`optimized/index.html`) are in the
  repository. Model data and media are unchanged; the release does **not** reduce file size, downsample
  textures, merge materials, or claim a runtime speed-up.
- Independent QA: **PASS WITH FINDINGS** (764/764 checks, 0 blocking). Full evidence:
  [`optimized/work/fullset/qa/QA.md`](optimized/work/fullset/qa/QA.md).

Release: [v2.0](https://github.com/Josh-Zhangccc/cuhk-sz-campus-3d-models/releases/tag/v2.0).

## Release assets (v1.0)

### Converted, ready-to-use formats (recommended starting point)

| File | Size | Description |
|---|---|---|
| `uppergarden.gltf` + `uppergarden.bin` | ~800 MB | Upper Garden scene as glTF 2.0 (geometry + placement + textures embedded in the bin) |
| `middlegarden.gltf` + `middlegarden.bin` | ~710 MB | Middle Garden scene as glTF 2.0 |
| `undergarden.gltf` + `undergarden.bin` | ~430 MB | Lower Garden scene as glTF 2.0 |
| `uppergarden.blend` | ~595 MB | Same scenes saved as native Blender files (open directly, no import needed) |
| `middlegarden.blend` | ~600 MB | 〃 |
| `undergarden.blend` | ~300 MB | 〃 |

### Original source assets (as they came from the old project)

| File | Size | Description |
|---|---|---|
| `uppergarden_Up.fbx` | 1.32 GB | Upper Garden source model |
| `middlegarden_music_school.fbx.part-aa` + `part-ab` | 3.84 GB total | Middle Garden source model, split into 2 parts (GitHub 2 GB per-file limit) — **must be rejoined before use** |
| `undergarden_down.fbx` | 1.33 GB | Lower Garden source model |
| `uppergarden_up.png` / `undergarden_down.png` / `middlegarden_music_school.png` | 318 / 348 / 36 MB | Large UI map images used by the in-game minimap (NOT 3D material textures) |
| `props_bus_stop.fbx`, `props_siting_lantern.fbx`, `props_siting_streetlight.fbx`, `props_siting_sign.fbx`, `props_siting_rabbit.fbx` | ~255 MB total | Props placed in the scenes (bus stop, Sih-Ting/Muse college lantern, street light, sign, rabbit statue) |

Prop file mapping: 思廷 = Sih-Ting (Muse College). Original Chinese filenames are preserved in the local backup; ASCII names are used here for download compatibility.

## How to use

### Open in Blender (easiest)
Download a `.blend` file and open it. Done.

Or download a `.gltf` **and** its `.bin` into the same folder, then *File → Import → glTF 2.0*.

### Use in engines / simulators
- **Web / three.js**: glTF files work as-is (keep `.gltf` and `.bin` together).
- **Unreal / CARLA**: open the `.blend` in Blender, export binary FBX or USD.
- **Unity**: you can use the glTF via an importer package, or the original `.fbx` files (Unity reads ASCII FBX natively).
- **Isaac Sim**: import glTF, or export USD from Blender.

### Rejoin the split file
`middlegarden_music_school.fbx` was split into 2 parts. After downloading all parts into one folder:

Windows (cmd):
```bat
copy /b middlegarden_music_school.fbx.part-aa + middlegarden_music_school.fbx.part-ab middlegarden_music_school.fbx
```
macOS / Linux:
```bash
cat middlegarden_music_school.fbx.part-* > middlegarden_music_school.fbx
```

### Verify downloads
Compare against `CHECKSUMS.txt` in the repository root:
```bash
sha256sum uppergarden.bin
```

## Scene statistics (converted glTF)

| Scene | Mesh instances | Vertices | Triangles | Textures |
|---|---|---|---|---|
| Upper Garden | 3,343 | 19.1 M | 11.6 M | 156 |
| Middle Garden | 2,924 | 26.7 M | 10.6 M | 321 |
| Lower Garden | 5,625 | 9.0 M | 5.2 M | 415 |

## Important notes

- **Source FBX files are ASCII FBX 7.3** (an old text-based variant). Unity and Unreal import them, but **Blender cannot open them directly** — use the glTF/blend conversions instead.
- **Coordinate system**: converted from Unity's left-handed Y-up to glTF's right-handed Y-up (Z axis mirrored). Units are meters. Scene extents are roughly 1–3 km per garden, matching the real campus scale.
- **Middle Garden has no vertex normals** in the conversion (vertex count exceeded the export threshold). In Blender: select all meshes → *Mesh → Normals → Shade Smooth* (or Average) if the flat shading bothers you.
- **Object names are mixed.** The merged garden meshes use generic node names (`Mesh1`, `Rectangle`, `Arc016`, …), so individual buildings are **not** reliably selectable by name — use spatial selection, or the placement CSVs in `stations/`. Props that were separate prefabs (bus stops, lights, signs) keep their names.
- **Placement data**: `stations/*.csv` records where the original game placed bus stops and street furniture, so scene dressing does not require re-opening Unity.
- The original per-face texture files referenced inside the FBX (`Documents\*.jpg` on the model author's machine) are lost; the textures embedded in these exports are the ones actually used by the old project, so this is the final visual state of the models.
- Known duplicate: `Assets/pictures/Up.fbx` in the old project is a byte-identical copy of `Assets/pictures/Scenes/Up.fbx`; only one copy is archived here.

## Provenance

- Extracted 2026-10-04 from Unity project `aicuhk` (Unity 6000.2.10f1), scenes `uppergarden.unity`, `middlegarden.unity`, `undergarden.unity`.
- Export pipeline: temporary Unity editor script (batch mode) → glTF 2.0 with embedded textures; verified headlessly in Blender 5.0 (all textures load, geometry counts match); previews rendered with Blender workbench engine.
- The 3D models were created by the original virtual-campus project team (campus meshes exported in 2025, props modeled in Blender 4.4). If you reuse them, please keep this attribution — this is required by the [license](#license).
- v1.1 (2026-12-02): reference data extracted from the later `LGU` project (Tuanjie 1.8.5 / Unity 2022.3.62t7). The three garden FBX are byte-identical to v1.0, so they were not re-exported; only maps, placements, manifest and docs were added. Full details and the excluded assets are in [`docs/PROVENANCE.md`](docs/PROVENANCE.md).
- v1.2 (2026-12-02): `SchoolBus_AIE1903` — a 12 m low-poly school bus modeled procedurally, rigged to the CARLA four-wheel skeleton, verified by re-import (36 checks). Superseded by v1.3.
- v1.3 (2026-12-02): `CampusBus_AIE1903` — the original project bus mesh, scaled to 12 m, four wheels separated and rigidly skinned to the CARLA four-wheel skeleton; verified by re-import (22 checks). The source model was supplied by the project owner, who confirms redistribution rights; scaling, wheel separation, rigging and documentation are new work.
- v2.0 (2026-12-23): full-set LOD optimization + Fullset Atlas — 11,892 base assets triaged, 5,250 new LOD1 / 616 new LOD2 variants, 65 LOD1 + 8 LOD2 target failures recorded, LOD0 and old variants preserved. Derived from the v1.3 models by this repository's maintainer; no source geometry changes. See [`optimized/README.md`](optimized/README.md).
- Personal identifiers (Windows usernames embedded in the FBX `DocumentUrl` metadata of the source files) were redacted before publishing via same-length byte replacement; file sizes and structure are unchanged.

## License

This repository (converted scene assets, tool scripts, and documentation) is licensed under the
[Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/) — see [LICENSE](LICENSE).

You are free to use, adapt, and redistribute the assets for any purpose, including commercially,
**provided you give appropriate credit**: credit the original virtual-campus project team and this
repository, link the license, and indicate if you made changes (see [Provenance](#provenance)).

The v2.0 optimized output is released under the same CC BY 4.0 license.
