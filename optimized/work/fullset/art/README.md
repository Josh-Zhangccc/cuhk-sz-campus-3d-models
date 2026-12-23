# Fullset Atlas 静帧 · visuals-stills 交接（2026-12-23）

范围：只做静帧媒体 + 渲染色（hero / clean / cover / full-set）。**没有**做视频/页面/改 `.blend`。
唯一写入：`deliverables/fullset/media/**` 与 `work/fullset/art/**`。

## 1. 最终交付（deliverables/fullset/media/）

| 文件 | 尺寸 | 字节 | sha256 |
|---|---|---:|---|
| `cover.png` | 3600×1600 | 7,676,903 | `9a82643656b367ffd12d6a8bf90958e2cc1939d924f2853f97dca17786794c13` |
| `lower-hero.png` | 2400×1200 | 3,924,844 | `48995460acc554e8cc3033ccfda6fab686770bfd0009284c3bf365879d118ca6` |
| `lower-hero-clean.png` | 2400×1200 | 3,842,385 | `02a45a19f5d73e0d25e38ba17c1e75a75fd6cb7b838f5268d3ef49d61b41dfd2` |
| `lower-fullset.png` | 2400×1200 | 3,844,484 | `cae152363a6c5d5abb1c5b4b54d79d83959e08de4878ae3597ca950632378c36` |
| `middle-hero.png` | 2400×1200 | 3,634,676 | `18439a44a221e50332cf90854a5608f2effaa7d6acf9e12c5bbf4a12d1aca411` |
| `middle-hero-clean.png` | 2400×1200 | 3,553,942 | `ca1ce3aef2b91792bee5276c97dfaad5d9912c6789a717b8ddd2304e2044f4c9` |
| `middle-fullset.png` | 2400×1200 | 3,628,409 | `ede3386b2ead2a46a09ba706bf23f9d537cab4b05caeda43a5e5ceeb71525681` |
| `upper-hero.png` | 2400×1200 | 3,725,291 | `94aab61908512c62543bb339f3efea6c98f4a8dae2e28fe580b03c4bc9edf4f7` |
| `upper-hero-clean.png` | 2400×1200 | 3,642,795 | `42ced3b41eacbd26d97d82ed89d09ea5228bb923d984ae8048844516db5e8b25` |
| `upper-fullset.png` | 2400×1200 | 3,695,631 | `2bf7dc52b2342a0e1b9fb533addf47b2ca4bcac0f24ad7fc1aa3c3ced5ad27db` |

全量文件元数据（维度/字节/sha）在 `media-report.json`；自检结果在 `media-verify.json`。
`contact-sheet.png` 是 7 张图的审阅联络表（不含 clean：clean 与 hero 仅差文字）。

- **hero**：2:1，带烘焙标题与真实全量数字；**hero-clean** 同机位同背景，无任何文字（覆盖图用）。
- **fullset**：2:1，彩色 maquette，包含全部非 EXC 的 LOD0 资产（BLD+RD+VEG+PROP+TER），无大标题，只有小 kicker 与底部说明。
- **cover**：3600×1600，左侧标题 + 右侧三院透明层叠（上院后 / 中院中 / 下院前）；带真实合计数字。

## 2. 真实数字（直接读 deliverables/fullset/*/stats-full.json）

| 院 | 基础资产 | 新增 LOD1 | 新增 LOD2 | 全量网格对象 | LOD1 覆盖 | LOD1/LOD2 失败 |
|---|---:|---:|---:|---:|---:|---:|
| 下院 | 5,625 | 2,553 | 309 | 8,530 | 99.1759% | 54 / 0 |
| 中院 | 2,924 | 954 | 102 | 4,023 | 99.7930% | 7 / 8 |
| 上院 | 3,343 | 1,743 | 205 | 5,334 | 99.9400% | 4 / 0 |
| 合计 | 11,892 | 5,250 | 616 | 17,887 | 最低 99.1759% | 65 / 8 |

图上用到的数字：hero 每院 `基础资产 / 新增 LOD1 / LOD2 / LOD1 覆盖`；cover 合计 `11,892 / 新增 5,250 LOD1 / 616 LOD2 / 全量网格对象 17,887（含 LOD1/LOD2） / LOD1 三角面覆盖最低 99.18%`。
`coverage` 口径来自 stats 的 `full.coverage.definition`（LOD0 counted triangles，不是 unique mesh），图上四舍五入到两位小数；报告里保留原值。**没有**使用设计包 mock 或 SPEC 目标数。

## 3. 渲染与合成

- 只用 **Blender 4.0.2** Workbench，`-b --factory-startup --python work/fullset/art/render_still.py`；每次运行都套共享锁
  `/tmp/cuhksz-campus3d-blender.lock`（`flock`）。从不调用 `save_mainfile`；三次 full `.blend` 的 sha256 复核与 stats 一致（见 `media-verify.json`）。
- 只渲染 LOD0：脚本按 `lod != 0` 和 `category == EXC` 强制 `hide_render`。三院渲染可见 LOD0 数：5,575 / 2,917 / 3,328 = LOD0 − EXC；full-set 渲染没有 hide 任何 LOD0 类别。
- hero（白模）：`matcap clay_studio`，单色 0.80，cavity BOTH，透明 film，8 AA，exposure 0.4；按已批准样张 hide `VEG,PROP`。RD/TER/BLD 全部保留。
- full-set（彩色）：**包含全部** BLD+RD+VEG+PROP+TER 的 LOD0；`color_type='OBJECT'`，按颜色/类别给 object.color（STYLE §2.2 色板 sRGB→线性转换，类别内按对象名 crc32 做 −6%..+6% 明度微扰；PROP 用黄铜/陶土两色交替）。exposure 0.2。渲染在内存中完成，不写回任何数据。
- 合成：PIL（numpy）。背景沿用已批准样张：顶部 (9,16,28) → 底部 (28,48,71) 线性渐变 + 径向辉光 (32,84,96) + 高斯颗粒（σ=3.0，seed 20261222）；模型 alpha 后置 teal 光晕（blur 70，α 0.22）与向下软阴影（blur 28，offset 38，α 0.55），轻微 contrast 1.08 / brightness 1.03。cover 同族（σ=3.2，辉光中心 0.64,0.56）。全部用本机字体（Noto Serif/Sans CJK SC、Space Grotesk），无外链。
- 标题系统严格按 STYLE §3.2：hero 2:1（x0=120, y0=78，CN Serif 128、Latin Grotesk 70、副题 30、数据行 25、页脚 20）；cover 按 STYLE §5 左文右层叠。

## 4. 相机（最终参数见 `cameras.json`）

| 院 | hero az / elev / 水平半径 | fullset | 说明 |
|---|---|---|---|
| 下院 | 50.7° / 21° / 2310 | 50.7° / 27° / 2495 | 方位沿用已批准样张；STYLE 建议的 2850–3000 会让模型只占 ~62% 宽，已批准样张约 85%，故拉近到 2310（实际 86.5%）并微降仰角到 21° 以匹配纵向构图。fullset 仰角 +6°、半径 +8%。|
| 中院 | −69.5° / 16° / 1300，target z=7.0 | −69.5° / 22° / 1404，target z=7.0 | STYLE 的 30°/1900 太俯视且模型仅 ~44% 宽。降仰角到 16°、拉近并把 target z 从 46.9 降到 7.0，避免南侧细长地形尾部在 2:1 底部被裁；最终宽 71.9%、高 59.2%。|
| 上院 | −69.5° / 25° / 2150 | −69.5° / 31° / 2322 | 固定预览 36° 太俯视；STYLE 的 30°/2400 下模型仅 ~54% 宽。25°/2150 后宽 64.7%、高 66.4%，高层组团和坡地都读得出。|

- 三院 35 mm、2:1、clip 1–50000；相机临时创建、不保存。
- 为 motion 留了 `orbit_suggest`（下院沿用已批准 r3000/e25；中院 r1500/e18；上院 r2400/e25），实际 16:9 的取景请 motion 再验证。
- 以上对 STYLE 建议数值的偏离是**实测一帧后**的调整，不是随手改；备选机位联系表在 `test/` 下。

## 5. 质量注意 / 取舍（如实）

1. **中院 TER 法线方向**：源场景中 30 个地表 mesh 的面法线整体朝下（最大的一块 mean world nz ≈ −1.0），在 clay_studio matcap 下会从下方受光而变成一整片泥褐色。渲染时仅**在内存里**对 `TER` 中 mean z < −0.15 的 mesh 调 `flip_normals()`（30 个，日志有列表），不保存；下院/上院未做。这样中院地面是白色 clay，和其他两院一致。
2. **full-set 的光照与 STYLE §2.2 的差异**：按 STYLE 先试了 Workbench `STUDIO` + 默认 studio light（`test/shading-lower-sheet.png`、`test/shading-lower2-sheet.png`）。在 Standard 视图下整体偏暗、发泥（不透明像素均值 ≈47/255，曝光调到 1.2 仍暗）；`rim.sl` 可以但偏暖。最终改用**同一套 clay_studio matcap + OBJECT 颜色**（exposure 0.2），亮度均值 ≈150，象牙/鼠尾草/石墨/黄铜能分开，并与白模 hero 同一光感家族。这是对 STYLE 光照建议的有记录偏离，颜色板本身按 STYLE。
3. **白模 hero 隐藏 VEG/PROP**（与已批准下院样张一致）；RD/TER 都在。three-campus 的 VEG 分布本身很稀（下院 16、上院 60、中院 0 个 VEG 对象；中院 manifest 里就没有 VEG），所以白模隐藏 VEG/PROP 并不改变体量阅读；完整资产集合由 full-set 图展示。
4. 中院/上院的大面积空白白色/象牙色平面是源场景里的地形基座（不是丢模型、不是我们造的板）；它使中院/上院 hero 的模型宽占比低于下院（71.9%/64.7% vs 86.5%），但三张的视觉重量、下缘和标题留白已对齐。中院南侧细长尾巴已做安全留白。
5. 上院 full-set 包含全部 60 个 VEG（16.2M counted tris）与 1,022 个 PROP，但 VEG 个体在 3600 尺度下较小；图上能见到绿色树点，若要更明显的植被请以 stats/其他图为准，不要误以为被隐藏。
6. 未交付可选的 LOD ladder / technical proof 图（非必需）；没有视频/页面（由 motion/page 负责）。cover 里每院的标签是静态排版，不是可点击元素。
7. 图片上的覆盖数字四舍五入显示；中院 99.7930% 显示为 99.79%，上院 99.9400% 为 99.94%，下院 99.1759% 为 99.18%；cover 合计取三院最低值 99.18%。

## 6. 自检 / 复现

```
cd /home/april/repo/projects/cuhksz-campus3d-optimization
# 渲染（每个 Blender 调用单独 flock；脚本与日志在 work/fullset/art/）
flock /tmp/cuhksz-campus3d-blender.lock /usr/bin/blender -b --factory-startup \
  --python work/fullset/art/render_still.py -- --blend deliverables/fullset/lower/Lower_Campus_Full.blend \
  --out work/fullset/art/render/lower-hero-alpha.png \
  --target -665.0 1009.0 60.0 --pos 798.11 2796.571 946.726 --lens 35 \
  --width 2400 --height 1200 --mode white --hide-cats VEG,PROP --aa 8 --transparent
# full-set:
#   --mode colour --target ... --pos ... --width 2400 --height 1200 --transparent
#   middle 加 --fix-ter-normals
python3 work/fullset/art/compose_atlas.py
python3 work/fullset/art/verify_media.py
```

- `media-verify.json` 复核了：10 个交付图的尺寸/模式、标题与页脚 alpha 安全区（移位后仍为 0）、真实 stats 与 media-report 一致、cover 三块模型的边距（x0≥1620, x1≤3450, y0≥120, y1≤1450）、三份 full `.blend` 的 sha256 与 stats 一致。全部 pass。
- 另：`sha256sum -c work/fullset/baseline.sha256` 7/7 OK（没有碰基线）。
- 视觉检查：`contact-sheet.png` + 全尺寸逐张 `read_image`；发现并修正了中院底部裁切（改 target z）、下院页脚压字（上移 18px）、cover 标签压模型（重排）。
