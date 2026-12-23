# Fullset Atlas 360° 环绕视频 · visuals-motion 交接（2026-12-23）

只做三院 360° 环绕 + 海报。写入范围仅 `deliverables/fullset/media/**` 和
`work/fullset/art/orbits/**`；**未改** `.blend`、静帧、页面、`source/`、基线交付物。
三份 `Full_*.blend` 的 sha256 复核与 `stats-full.json` 一致；`work/fullset/baseline.sha256`
7/7 OK（`baseline-check.txt`）。

## 1. 交付（`deliverables/fullset/media/`）

| 院 | 视频 | 字节 | sha256 |
|---|---|---:|---|
| 下院 | `lower-orbit.mp4` | 11,542,084 | `362c63e39bec7537ec35b5ea5d3323c08246fca220fbd5b8a9471c6319fac5c1` |
| 中院 | `middle-orbit.mp4` | 11,534,201 | `c678de573c01ae7c19284d4486deeda1e2aaaf4c8778959e8c5826c8b4a3f4e0` |
| 上院 | `upper-orbit.mp4` | 15,142,972 | `59e803adf0dd6efea65aded96338c3a5081314c1a574a565ada528b1cba54cf9` |

| 院 | 海报（frame 0 / loop point） | 字节 | sha256 |
|---|---|---:|---|
| 下院 | `lower-orbit-poster.png` | 1,847,496 | `db60c41b93aacfd1a5d3f21f764d2df9997f5c57ff5877d4afb268657feaee15` |
| 中院 | `middle-orbit-poster.png` | 1,756,484 | `abfa291846be0c3e9c00fcb974dbedc40a0288e35b5229df2155ea66a3235ea6` |
| 上院 | `upper-orbit-poster.png` | 1,822,684 | `e010d56228e80e1090e2dfe0180a12df5807e5172dd9d12dadb81215cabd0135` |

三份视频规格一致：**1600×900，24 fps，240 帧，10.000 s，H.264 (High@4.0) yuv420p，静音，
+faststart**。海报均为 1600×900 PNG。视频合计 38,219,257 B，海报合计 5,426,664 B。

## 2. 标题与真实数字

按 `design/STYLE.md` §3.2 的 orbit 标题系统（1600×900，x0=64 / y0=46）：青绿短线 36×5、
kicker `FULLSET ATLAS 0N · 10 S ORBIT`（Space Grotesk Medium 15 px）、中文衬线 70 px + Latin
36 px、副题 `360° 环绕 · 10 秒 · 24 fps · Blender 4.0.2`（18 px）。按 Lead 要求另加一行 15 px 的
**真实全量数字**（取自 `deliverables/fullset/<campus>/stats-full.json`，不是设计稿/SPEC 目标）：

- 下院：`5,625 个基础资产 / 新增 2,553 个 LOD1 / 309 个 LOD2 / LOD1 覆盖 99.18%`
- 中院：`2,924 个基础资产 / 新增 954 个 LOD1 / 102 个 LOD2 / LOD1 覆盖 99.79%`
- 上院：`3,343 个基础资产 / 新增 1,743 个 LOD1 / 205 个 LOD2 / LOD1 覆盖 99.94%`

右下角：`CUHK-SZ CAMPUS 3D ASSETS / FULLSET`。标题为静态层（与已批准 sample 一致），带 6 px
高斯投影；所有 240 帧中标题安全区（x 40–660 / y 30–206）的模型 alpha 均为 0。

## 3. 机位与取景

相机公式（**`--radius` 是水平半径**，与 `work/fullset/art/cameras.json` 和已批准 sample 口径一致）：
`pos = (cx + r_h cos az, cy + r_h sin az, cz + r_h tan elev)`，aim 到 `(cx, cy, cz)`。
第 i 帧 `az = az0 + 360*i/240`（i=0..239）；`i=240` 才回到 az0，因此不写第 240 帧，循环无缝。

| 院 | center | r_h | elev | az0 | 最终 240 帧 alpha 并集 (1600×900) | 四边余量 px |
|---|---|---:|---:|---:|---|---|
| 下院 | (-665.0, 1009.0, 60.0) | 3000 | 25° | 50.7° | (186, 260, 1413, 855) | 186 / 260 / 186 / 44 |
| 中院 | (1274.4, 6.8, 7.0) | 1500 | 18° | -69.5° | (92, 278, 1507, 793) | 92 / 278 / 92 / 106 |
| 上院 | (358.9, -809.9, 60.6) | 2100 | 25° | -69.5° | (198, 220, 1401, 837) | 198 / 220 / 198 / 62 |

- **下院**：沿用已批准 sample 机位（等价于 sample 的 240 帧 alpha 并集 (187, 261, 1412, 855)，
  本次 (186, 260, 1413, 855)，差 ≤1 px）。单独测试 0 / 50.7 / 90 / 180 / 270°（8 AA）。
- **中院**：`cameras.json` 的 orbit_suggest（1500 / 18°）保持。先测 9 个方位（8 AA），再以 FXAA
  测 17 个方位（含每 22.5° 与 -69.5°），全部不触边、标题区 0 alpha；最终画面宽 52–88%。
- **上院**：`orbit_suggest` 的 2400 / 25° 实测安全但最大只占约 64% 宽（9 方位 8 AA 测试），
  改为 **2100 / 25°** 并以 17 方位 FXAA 复核：不触边、标题区 0 alpha，最终宽度约 75%。
- 海报 = 合成后的 **frame 0**，即三院的 hero 方位（下院 50.7°、中院/上院 −69.5°）与循环点。
- 测试帧与日志在 `work/fullset/art/orbits/test/`（lower2、middle、middle-fine、upper、
  upper2100-fine、middle-aa5、middle-aaFXAA、middle-aa8-del 等）。

## 4. 渲染与合成

- **Blender 4.0.2**（`/usr/bin/blender`），Workbench，白模 `MATCAP clay_studio`，单色 0.80，
  exposure 0.4，cavity BOTH，透明 film，Standard 视图；相机 35 mm，clip 1–50000。
- **只渲染 LOD0**：`lod != 0` 与 `EXC` 强制 `hide_render`。白模环绕与已批准 sample/hero 一致，
  额外隐藏 `VEG,PROP`；实际可见 LOD0：下院 2,897、中院 1,123、上院 2,246。
  中院沿用静帧的仅内存修正：30 个 mean world nz < −0.15 的 TER mesh 做 `flip_normals()`，
  不保存。**从不调用 `save_mainfile`**；所有 `.blend` sha256 复核一致。
- 每个 Blender 进程都套共享锁 `flock /tmp/cuhksz-campus3d-blender.lock`，任一时刻只有一个
  Blender；三院按顺序渲染。
- **AA 记录（如实）**：先完成的下院按请求 **8 AA** 渲染。2026-12-23 04:30 Lead 为离线截止时间
  在 `render_orbit.py` 写入时间控制覆盖：后续请求 AA 8/5 时实际使用 **FXAA**（与已批准 sample
  orbit 相同的设置）。中院/上院因此为 FXAA；帧数、分辨率、24 fps、机位、灯光均未变。参考数据：
  中院 90° 单帧 8 AA 为 17.65 s、AA 5 为 11.78 s、FXAA 3.28 s（`test/middle-aa*/`）。
- 实测单帧耗时：下院 mean 5.78 s（240 帧共 1386.4 s）；中院 mean 2.55 s（611.9 s）；
  上院 mean 1.57 s（377.1 s）；合计 720 帧 2375.4 s。
- 合成：`compose_orbit.py`（PIL，离线）。按已批准 sample：深海军蓝渐变 (9,16,28)→(27,45,67)、
  径向辉光 (32,84,96)×0.50、颗粒 σ2.6 seed 20261222；模型 teal 光晕 blur 42×0.18、阴影
  blur 22 / y+26×0.50、contrast 1.06 / brightness 1.02；标题层静态。
- 编码：ffmpeg，`libx264 -crf 16 -preset slow -profile:v high -level 4.0`，yuv420p，
  bt709 标签，`-movflags +faststart -r 24 -an`。解码 vs 无损合成母版的 SSIM/PSNR：
  下院 0.99523 / 48.04 dB，中院 0.99444 / 47.56 dB，上院 0.99398 / 47.18 dB
  （`encode-quality.txt`）。

## 5. 验证（`verify_orbit.py`，全部通过；`motion-verify.json` / `motion-report.json`）

- ffprobe：每条视频恰好 1 个 video stream、0 个 audio stream；h264 / 1600×900 / yuv420p /
  24/1 / 240 帧 / 10.000 s；`-count_frames` 读到 240 帧。
- `ffmpeg -f null` 完整解码：returncode 0、stderr 为空。
- MP4 结构：`moov` 在 `mdat` 之前（faststart）。
- 海报 1600×900，且与合成 frame_0000 逐像素一致（maxdiff 0）。
- 每院 240 张透明源帧 + 240 张合成帧；渲染日志 240 行 `FRAME`，方位严格为
  az0 + 1.5°×i（360° 全程）。
- 取景：240 帧中模型均不触边（`touches_edge` 空）；标题安全区 alpha 为 0；四边余量均 ≥44 px。
- 循环：frame 239→0 的循环步与普通相邻帧步的平均差比 = 1.0058（下院）/ 0.9999（中院）/
  0.9983（上院），无跳变。
- 标题数字与 `stats-full.json` 的 base LOD0 / new LOD1 / new LOD2 / coverage 完全一致。
- 三份 `Full_*.blend` sha256 与各自 stats 的 `full.blend.sha256` 一致。
- 基线：`sha256sum -c work/fullset/baseline.sha256` 7/7 OK。
- 目视：`work/fullset/art/orbits/contact-sheet.png`（三院 frame 0 / 80 / 160）与三张海报原图。
- 已知视觉限制：下院模型在部分帧压到右下角脚注区域（footer 区模型 alpha 最多 1159 px），与已批准
  sample 同机位、同现象；脚注仍可读。中院道路/朝下面在中院静帧同款 clay_studio 光照下仍呈深褐色；上院左侧地形底面也保留该褐色。均与已接受静帧一致，不是本次渲染新增的内容。

## 6. 限制（如实）

1. 白模环绕隐藏 VEG/PROP（与已批准 hero/orbit sample 一致）；完整资产集合由
   `media/<campus>-fullset.png` 彩色图展示。视频中没有 LOD1/LOD2 或 EXC。
2. 未制作可选的合集 teaser（时间优先用于三院完整 240 帧 + 验证）。
3. 上院/中院为 FXAA（Lead 时间控制覆盖），下院为 8 AA；画面语言与色彩一致，仅抗锯齿采样不同。
4. 标题数字是 LOD 构建统计，不是运行期性能/帧率宣称。
5. 未修改源数据、基线交付物、静帧、页面或 `.blend`。

## 7. 复现

```bash
cd /home/april/repo/projects/cuhksz-campus3d-optimization
# 渲染（每院一条，flock 释放后下一院；参数见 orbit-params.json）
flock /tmp/cuhksz-campus3d-blender.lock /usr/bin/blender -b --factory-startup \
  --python work/fullset/art/orbits/render_orbit.py -- \
  --blend deliverables/fullset/lower/Lower_Campus_Full.blend --campus lower \
  --outdir work/fullset/art/orbits/lower/frames \
  --center -665.0 1009.0 60.0 --radius 3000 --elev 25 --az0 50.7 --frames 240 --fps 24 \
  --width 1600 --height 900 --aa 8 --hide-cats VEG,PROP \
  > work/fullset/art/orbits/logs/lower-orbit-render.log 2>&1
# 中院加 --fix-ter-normals；上院 --center 358.9 -809.9 60.6 --radius 2100 --elev 25
# compose + encode（每院）
/usr/bin/python3 work/fullset/art/orbits/compose_orbit.py --campus lower
# 全部验证 + 汇总（会重新校验 Full_*.blend sha256）
/usr/bin/python3 work/fullset/art/orbits/verify_orbit.py
/usr/bin/python3 work/fullset/art/orbits/summarize_motion.py
sha256sum -c work/fullset/baseline.sha256
```

脚本：`render_orbit.py`、`compose_orbit.py`、`verify_orbit.py`、`summarize_motion.py`；
参数/证据：`orbit-params.json`；逐院校验：`<campus>-verify.json`；合并校验：`motion-verify.json`；
汇总：`motion-report.json`；渲染日志：`logs/`；测试帧：`test/`；审阅联络表：`contact-sheet.png`。

> 本轮任务由 `visuals-motion` 完成；`lead` 的时间控制覆盖（AA 8→FXAA，仅中院/上院）已记录在
> `render_orbit.py` 注释与 `orbit-params.json` 的 `render.aa_override_zh` 中。
