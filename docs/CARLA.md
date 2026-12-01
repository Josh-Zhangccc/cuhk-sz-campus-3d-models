# Using these assets in CARLA / UE4

Notes for the `AIE1903/campus-bus-carla` project, which imports the campus into
CARLA 0.9.16 (UE 4.26).

## Which file to import

| Need | Use | Why |
|---|---|---|
| Open/edit in Blender | `*.blend` (v1.0 release) | native Blender file, no import step |
| Blender → UE binary FBX | `*.blend` → *File → Export → FBX* | the v1.0 glTF is also fine as an intermediate |
| UE / CARLA direct FBX | the v1.0 **source** `*_Up.fbx` / `*_down.fbx` / `music_school.fbx` | UE imports ASCII FBX 7.3; **Blender cannot open the ASCII FBX** |
| Web / three.js | `*.gltf` + `*.bin` | keep both files together |

Do **not** try to open `uppergarden_Up.fbx` / `undergarden_down.fbx` directly in
Blender: they are ASCII FBX 7.3 and Blender only reads binary FBX. Use the
`.blend` or glTF instead.

## Coordinates, scale and orientation

- Units are **metres**. Scene extents are roughly 1–3 km per garden (real campus
  scale), so import scale must stay 1.0.
- The source is **Unity left-handed, Y-up**.
- The v1.0 glTF conversion is **right-handed, Y-up, Z mirrored**.
- UE/CARLA is **left-handed, Z-up**. Expect a Y-up → Z-up conversion plus a
  handedness fix when importing; verify with a known 600 m road or building
  footprint instead of trusting defaults.

## Performance

| Scene | Triangles | Practical note |
|---|---:|---|
| Upper Garden | 11.6 M | dense residential colleges; heaviest |
| Middle Garden | 10.6 M | no vertex normals in the conversion (flat shading) |
| Lower Garden | 5.2 M | lightest; best candidate for the first campus run |

For an 8 GB GPU, import at `-quality-level=Low`, merge static meshes, and consider
decimating/LOD-ing before adding more props. The CARLA import of the lower garden
already reached ~14 M triangles after merging (see the project's
`docs/undergarden-import.md`), so extra buildings/props are not free.

## Known limitations

- **Generic node names.** The merged garden meshes use names such as `Mesh1`,
  `Rectangle`, `Arc016`; there is no "Library" or "Teaching Building A" node.
  Select by spatial location, or use the placement CSVs in `stations/`.
- **No LOD, no interiors, no separated wheels/doors.** The gardens are static
  visual shells.
- **No semantic labels.** All imported meshes end up in CARLA's `Terrain` class;
  semantic segmentation needs manual reclassification.
- **Middle Garden has no normals.** Shade smooth / recalculate normals in Blender
  before exporting to UE.
- **Props can be missing.** LGU scenes contain `Missing Prefab` references
  (benches, bushes); do not assume every prop you see in the game is exportable.
- **UI objects are mixed into the garden scenes.** Login/chat canvases must be
  filtered out during export.
- **Skydome.** The lower-garden asset contains a skydome mesh; exclude it if you
  add your own sky/atmosphere.

## Suggested workflow for the bus project

1. Pick **Lower Garden** for the first closed loop (lightest, 5.2 M tris, a 1.3 km
   main road).
2. Import the `.blend` into Blender, delete the skydome and UI, export binary FBX.
3. In UE, merge static meshes and set up the level; see the CARLA repo's
   `docs/campus-import-report.md` for the exact import/level/lighting steps.
4. Build the lane graph from the road surface (raycast to terrain for elevation);
   use `maps/undergarden_map_4k.jpg` as a visual cross-check.
5. Place candidate stops from `stations/bus_stops.csv` (convert to the CARLA
   local frame first) and validate them against the road/lane graph.
