# 4K campus reference maps

Derived from the in-game minimap images shipped with the LGU virtual-campus project
(16,384 × 16,384 PNG). Downscaled to 4K JPEG so they can be opened in a browser,
a slide deck, or an image editor without a 300 MB download.

| File | Source | Original | 4K output |
|---|---|---|---|
| `uppergarden_map_4k.jpg` | `Assets/pictures/up.png` | 16,384² | 4,096² |
| `undergarden_map_4k.jpg` | `Assets/pictures/down.png` | 16,384² | 4,096² |
| `middlegarden_map_4k.jpg` | `Assets/scene/textures/music_school.png` | 9,999 × 6,299 | 4,096 × 2,580 |

The full-resolution originals are release assets of **v1.0**:
`uppergarden_up.png`, `undergarden_down.png`, `middlegarden_music_school.png`.

## What these are (and are not)

- They are **top-down renders used as the in-game minimap**, not survey orthophotos.
- They are **not georeferenced**: there is no known pixel ↔ metre transform, and
  each garden was rendered from its own scene origin. Do not treat pixel distances
  as metric distances.
- They are useful for: tracing road/lane topology by hand, planning station
  placement, drawing report/demo figures, and checking that a converted model
  still matches the campus layout.

## Suggested use in the bus project

1. Trace the drivable corridor and candidate stops on `undergarden_map_4k.jpg`.
2. Cross-check against `stations/bus_stops.csv` (the game's own bus-stop placements).
3. When the CARLA lane graph is rebuilt, overlay the traced polyline on the map to
   catch gross errors before spending time in UE.

## Attribution / license

Same as the repository: CC BY 4.0, credit the original virtual-campus project team
and this repository. The maps are derived from that team's scene renders.
