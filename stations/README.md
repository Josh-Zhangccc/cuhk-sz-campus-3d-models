# Bus stops and street-furniture placements (v1.1)

The LGU project places `公交站` (bus stop), `思廷路灯` (street light),
`思廷灯笼` (lantern), `思廷标识` (sign) and `思廷兔子` (rabbit statue) prefabs
in its garden scenes. This directory records those placements as plain CSV/GeoJSON
so they can be used without opening Unity.

| File | Rows | Content |
|---|---:|---|
| `bus_stops.csv` | 12 | Bus-stop anchors only |
| `bus_stops.geojson` | 12 | Same anchors as 2D points (x, z) |
| `props.csv` | 37 | All five prop types, including the bus stops |

## How it was produced

Read from the LGU Unity scenes (`uppergarden.unity`, `middlegarden.unity`,
`undergarden.unity`) with a small YAML parser:

1. find every `PrefabInstance` whose `m_SourcePrefab` GUID matches one of the five props;
2. read the root `m_LocalPosition` / `m_LocalRotation` / `m_LocalScale` from its
   `m_Modifications`;
3. compose the parent `Transform` chain to get a world transform;
4. decompose to position + quaternion.

No Unity editor was used, and no geometry was re-exported.

## Coordinate system — read this before using the numbers

- **Unity left-handed, Y-up, metres.** `y` is height, `x`/`z` are the ground plane.
- **Scene-local**: each garden has its own origin. Upper-garden `z` is around
  −750, lower-garden `x` is around −1,800, middle-garden `x` is around +1,000.
  Do not mix coordinates from different gardens without a common transform.
- These are **game placements**, not a verified campus shuttle route. The count
  (3 upper / 1 middle / 8 lower) and positions should be checked against the real
  route before being presented as ground truth.
- The v1.0 glTF conversion mirrors Z (Unity left-handed → glTF right-handed). The
  CSV keeps the **original Unity** coordinates, so apply the same mirror when
  comparing with the glTF/scene.

## Columns

`id, type, scene, x, y, z, qx, qy, qz, qw` (+ `unity_scene` in `props.csv`)

`id` prefix: `BU` bus stop, `ST` street light, `LA` lantern, `SI` sign, `RA` rabbit.
`scene` is `upper` / `middle` / `lower`.

## How the bus project can use it

- `bus_stops.csv` gives a ready-made candidate list for `stop_at_station` /
  `follow_route` experiments and for the Agent's station schema.
- `props.csv` can drive scene dressing (street lights, lanterns, signs) once the
  corresponding FBX props from v1.0 are imported.
- For CARLA, convert to the project's local metric frame first; the CSV is a
  reference layout, not a CARLA world transform.
