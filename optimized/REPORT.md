# 三院全量优化 + Atlas · 构建报告

> **GitHub Release v2.0 发布版。** 本报告来自 2026-12-23 的本地完整构建；发布副本只做了链接路径适配（`.blend` → 各院 `download.html`，`work/` 路径改为包内相对路径），并修正了一处脚注数字笔误；模型、媒体、清单与统计未改。QA 报告与页面快照的差异见 [PACKAGING.md](PACKAGING.md)。

生成日期：2026-12-23 · run `run-mxyxlpui-5iun` · task `page`  
入口：[index.html](index.html) · 说明：[README.md](README.md) · 数据：[data/fullset.json](data/fullset.json)

## 0. 摘要

- 全量 LOD 覆盖三院 **11,892** 个 LOD0 资产：5,370 个有 LOD1、
  65 个 LOD1 目标未生成、6,385 个低于 64 三角面显式跳过、
  72 个 EXC 保留原跳过原因（合计 11,892）。
- 本次新增 LOD1 **5,250** 个、新增 LOD2 **616** 个；全量对象
  17,887 个（基线 12,021 个）。
- LOD1 counted 三角面覆盖率：下院 99.1759%、中院
  99.7930%、上院 99.9400%，
  均 ≥99.0%。
- 未达成目标 73 个（LOD1 65 / LOD2 8）；
  LOD2 失败全部在中院，原因均为 bbox 漂移。
- 交付 16 个媒体文件（84,815,281 B）、离线页面、README、REPORT、机器可读数据与 QA 摘要。
- **独立 QA 已完成（2026-12-23）**：**PASS WITH FINDINGS**，764/764 项脚本检查通过
  （场景重开 558 = 下院 184 / 中院 187 / 上院 187；
  媒体 64；页面/文档/自检 142），
  0 个阻断项；基线 7/7 OK、source 7/7 OK；
  F1/F2 low 发现已由 Lead 于 2026-12-23 接受。本报告中的其他校验仍是构建方自检，与独立 QA 分开记录。

## 1. 输入、约束与不变式

- 契约：[SPEC.md](work/fullset/SPEC.md)；基线哈希：[baseline.sha256](work/fullset/baseline.sha256)。
- 3D 工作只用 Blender 4.0.2（`/usr/bin/blender`）；同一时间只运行一个 Blender（LOD 构建、静帧与环绕渲染使用同一把
  `/tmp/cuhksz-campus3d-blender.lock`）。未运行其他 3D 引擎；用户可见文案为中文。
- LOD 输入（只读）：`deliverables/{lower,middle,upper}-campus/<Campus>_Campus.blend` 与对应 `manifest.csv`。
  基线交付物未改；页面任务复核 `sha256sum -c work/fullset/baseline.sha256` 为 7/7 OK（见第 8 节）。
- 旧 LOD1/LOD2（每院 40 / 3）与 LOD0 几何/材质/名称/变换/集合保留；LOD0 只更新 `is_lod_target` / `lod_skip_reason`。
- 基线文件清单：
- `deliverables/lower-campus/Lower_Campus.blend`
- `deliverables/middle-campus/Middle_Campus.blend`
- `deliverables/upper-campus/Upper_Campus.blend`
- `deliverables/lower-campus/manifest.csv`
- `deliverables/middle-campus/manifest.csv`
- `deliverables/upper-campus/manifest.csv`
- `deliverables/campus-standard/results.html`

## 2. 全量结果

| 指标 | 下院 | 中院 | 上院 | 合计 / 最低 |
|---|---:|---:|---:|---:|
| 基础资产（LOD0） | 5,625 | 2,924 | 3,343 | 11,892 |
| 其中 EXC（保留原跳过原因） | 50 | 7 | 15 | 72 |
| 低于 64 三角面（显式跳过） | 2,928 | 1,916 | 1,541 | 6,385 |
| LOD1 目标（≥64 三角面） | 2,647 | 1,001 | 1,787 | 5,435 |
| LOD2 目标（≥10,000 三角面） | 312 | 113 | 208 | 633 |
| 既有 LOD1（基线保留） | 40 | 40 | 40 | 120 |
| 新增 LOD1 | 2,553 | 954 | 1,743 | 5,250 |
| LOD1 对象合计 | 2,593 | 994 | 1,783 | 5,370 |
| LOD1 未生成 | 54 | 7 | 4 | 65 |
| 既有 LOD2（基线保留） | 3 | 3 | 3 | 9 |
| 新增 LOD2 | 309 | 102 | 205 | 616 |
| LOD2 对象合计 | 312 | 105 | 208 | 625 |
| LOD2 未生成 | 0 | 8 | 0 | 8 |
| 基线对象（含旧 LOD1/LOD2） | 5,668 | 2,967 | 3,386 | 12,021 |
| 全量对象 | 8,530 | 4,023 | 5,334 | 17,887 |
| 新增对象 | 2,862 | 1,056 | 1,948 | 5,866 |
| LOD1 覆盖（counted 三角面；合计列为最低值） | 99.1759% | 99.7930% | 99.9400% | 最低 99.1759% |
| LOD1 覆盖分子 / 分母 | 13,881,457 / 13,996,804 | 10,553,384 / 10,575,278 | 59,763,396 / 59,799,301 | — |
| LOD2 目标覆盖率（按目标面数） | 100% | 88.2162% | 100% | — |
| LOD0 分诊字段变更对象 | 5,535 | 2,877 | 3,288 | 11,700 |
| 其中包围盒保护重试通过（仅 LOD1） | 0 | 10 | 24 | 34 |
| 共享网格少做的减面次数 | 678 | 2 | 294 | 974 |

### 分诊闭环

- 下院：2,593（有 LOD1）+ 54（目标未生成）+ 2,928（<64）+ 50（EXC）= 5,625。
- 中院：994（有 LOD1）+ 7（目标未生成）+ 1,916（<64）+ 7（EXC）= 2,924。
- 上院：1,783（有 LOD1）+ 4（目标未生成）+ 1,541（<64）+ 15（EXC）= 3,343。

## 3. 失败目标与披露偏差

| 校区 | LOD1 未生成 | LOD2 未生成 | 失败原因（LOD1 / LOD2） |
|---|---:|---:|---|
| 下院 | 54 | 0 | LOD1：bbox 漂移 51、三角比上限 2、法线 1；LOD2：— |
| 中院 | 7 | 8 | LOD1：bbox 漂移 4、三角比上限 3；LOD2：bbox 漂移 8 |
| 上院 | 4 | 0 | LOD1：bbox 漂移 2、三角比上限 2；LOD2：— |
| 合计 | 65 | 8 | LOD1：bbox 漂移 57、三角比上限 7、法线 1；LOD2：bbox 漂移 8 |

- 下院 LOD1（54 个）：`LC_BLD_000143`、`LC_BLD_000154`、`LC_BLD_000245`、`LC_BLD_000469`、`LC_BLD_000482`、`LC_BLD_000508`、`LC_BLD_000516`、`LC_BLD_000661`、`LC_BLD_000864`、`LC_BLD_000881`、`LC_BLD_000893`、`LC_BLD_000909`、`LC_BLD_000922`、`LC_BLD_001163`、`LC_BLD_001324`、`LC_BLD_001381`、`LC_BLD_001414`、`LC_BLD_001454`、`LC_BLD_001490`、`LC_BLD_001493`、`LC_BLD_001673`、`LC_BLD_001786`、`LC_BLD_001899`、`LC_BLD_001978`、`LC_BLD_002165`、`LC_PROP_000351`、`LC_PROP_000352`、`LC_PROP_000930`、`LC_PROP_000980`、`LC_PROP_001000`、`LC_PROP_001002`、`LC_PROP_001016`、`LC_PROP_001130`、`LC_PROP_001132`、`LC_PROP_001160`、`LC_PROP_001174`、`LC_PROP_001212`、`LC_PROP_001216`、`LC_PROP_001482`、`LC_PROP_001531`、`LC_PROP_001578`、`LC_PROP_001594`、`LC_PROP_002060`、`LC_RD_000037`、`LC_TER_000012`、`LC_TER_000033`、`LC_TER_000096`、`LC_TER_000188`、`LC_TER_000190`、`LC_TER_000196`、`LC_TER_000227`、`LC_TER_000229`、`LC_TER_000244`、`LC_TER_000253`
- 中院 LOD1（7 个）：`MC_BLD_000184`、`MC_BLD_000299`、`MC_BLD_000415`、`MC_BLD_000437`、`MC_BLD_000497`、`MC_PROP_000025`、`MC_TER_000147`
- 中院 LOD2（8 个）：`MC_BLD_000559`、`MC_BLD_000567`、`MC_BLD_000892`、`MC_BLD_000893`、`MC_BLD_000927`、`MC_BLD_000928`、`MC_TER_000059`、`MC_TER_000093`
- 上院 LOD1（4 个）：`UC_BLD_000143`、`UC_BLD_000470`、`UC_BLD_000558`、`UC_TER_000052`

- 失败原因按首个未通过的 hard check 归类。下院有 1 个目标的失败信息同时包含 bbox 漂移与法线，按 bbox 漂移归类。
- 失败目标保留 LOD0；LOD2 失败时保留已生成的 LOD1。中院 8 个 LOD2 失败目标全部为 bbox 漂移。
- **LOD1 包围盒保护重试**（已写入各院 `lod-report-full.json` 的 `protected_bbox_retry` / `deviations` 与
  `stats-full.json`）：中院 10 个、上院
  24 个唯一网格 LOD1 在标准比例全部失败后，用同一 Decimate
  COLLAPSE + 顶点组权重保护世界包围盒极端 5%/10% 条带重试通过；下院未使用，LOD2 未使用。比例顺序、≤0.60 / ≤0.25
  上限、64 / 10,000 门槛与全部硬校验不变。
- **LOD0 分诊字段变更**（仅 `is_lod_target` / `lod_skip_reason`）：下院 5,535、
  中院 2,877、上院
  3,288 个对象。

### 硬校验口径

- LOD1 比例序列 `0.50 / 0.40 / 0.30 / 0.25 / 0.55 / 0.60`，上限 0.60；LOD2 比例序列 `0.25 / 0.20 / 0.15 / 0.10`，上限 0.25；
  LOD2 直接从 LOD0 生成，不从 LOD1 再减。
- 结果非空、三角比上限、bbox/边缘漂移 ≤5%、材质槽、UV 层名/数量、法线有限/不新增零长度法线、退化面限制、世界矩阵、
  名称/隐藏/同集合等全部硬校验。LOD1/LOD2 的失败名单与逐次尝试在各院 `lod-report-full.json`、`stats-full.json`
  与 `work/fullset/<campus>/build-records.json`。
- 共享网格：同一 mesh 数据块只减面一次，LOD 对象共享结果网格；对象级材质覆盖拆组；名称、矩阵、集合各自保留。

## 4. 覆盖口径与实测

**covered** = Σ 已有 LOD1 的非 EXC LOD0 资产的 counted 三角面 ÷ Σ 全部非 EXC LOD0 资产的 counted 三角面。
分母不使用 unique mesh，分子不混入 LOD1 自身面数；不是加载时间/显存/帧率。

| 校区 | 分子（LOD0 counted 三角面） | 分母（非 EXC LOD0） | LOD1 覆盖 | ≥99.0% | LOD2 目标覆盖 |
|---|---:|---:|---:|---|---:|
| 下院 | 13,881,457 | 13,996,804 | 99.1759% | True | 100% |
| 中院 | 10,553,384 | 10,575,278 | 99.7930% | True | 88.2162% |
| 上院 | 59,763,396 | 59,799,301 | 99.9400% | True | 100% |

三院全量对象 17,887、三院全量 `.blend` 合计 8,032,779,988 B；
LOD1/LOD2 是额外隐藏对象，文件对象更多、体积比基线大；**没有运行时 benchmark 或加速比结论**。

## 5. 共享网格

| LOD1 | 新对象 | 唯一网格 | 共享组 | 共享实例 | 节省减面 | 最大组 | counted 新三角面 | unique 网格三角面 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 下院 | 2,553 | 2,084 | 28 | 497 | 469 | 46 | 6,248,411 | 1,830,298 |
| 中院 | 954 | 952 | 2 | 4 | 2 | 2 | 1,557,192 | 1,557,068 |
| 上院 | 1,743 | 1,571 | 26 | 198 | 172 | 57 | 28,738,699 | 4,614,309 |
| 合计 | 5,250 | 4,607 | 56 | 699 | 643 | 57 | 36,544,302 | 8,001,675 |

| LOD2 | 新对象 | 唯一网格 | 共享组 | 共享实例 | 节省减面 | 最大组 | counted 新三角面 | unique 网格三角面 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 下院 | 309 | 100 | 5 | 214 | 209 | 46 | 2,806,160 | 760,713 |
| 中院 | 102 | 102 | 0 | 0 | 0 | 1 | 1,651,203 | 1,651,203 |
| 上院 | 205 | 83 | 5 | 127 | 122 | 57 | 14,496,801 | 2,439,281 |
| 合计 | 616 | 285 | 10 | 341 | 331 | 57 | 18,954,164 | 4,851,197 |

两级共享组共 66 个，
共享实例共 1,040 个，
省下 974 次减面；最大共享组 57 个实例。
`counted 新三角面` 是按对象重复计数；`unique 网格三角面` 去重后只计一次。

## 6. 文件与哈希

### 三院交付文件

| 校区 | 文件 | 字节 | SHA-256 |
|---|---|---:|---|
| 下院 | [Full .blend](lower/download.html) | 1,523,739,352 | `58e1879478a63f6411737e456cf9c9e79b0e5b7e9a0d9d594e413d8fe1441780` |
| 下院 | [manifest-full.csv](lower/manifest-full.csv) | 2,821,943 | `bee1df1297844229d2bb23c4f501feac8524080fd6256f09cf517d70c12a1286` |
| 下院 | [stats-full.json](lower/stats-full.json) | 24,519 | `0f191f6c139df19443e8ad16a17520954f3c089fb5f435172f22a93ed5d2a35b` |
| 下院 | [lod-report-full.json](lower/lod-report-full.json) | 47,964 | `e326e6467a7ac6e0a40e9f9158a6cfce6b02ab85dae53c1ee83d86b5b1fce00e` |
| 中院 | [Full .blend](middle/download.html) | 3,378,910,640 | `b682f7a36ca81dd5ea324dac28d75915aad119b09067ca888d60b3440cab79a1` |
| 中院 | [manifest-full.csv](middle/manifest-full.csv) | 1,346,758 | `ce5ca7675f63bdc8bf3bdf12b5fad66349d1abd3df7aff8496de6da33ff9a661` |
| 中院 | [stats-full.json](middle/stats-full.json) | 19,336 | `73cfd62b0b9232df3b376d9f68223dc000e73dc9a4a6327a0c5296cda9708301` |
| 中院 | [lod-report-full.json](middle/lod-report-full.json) | 16,796 | `17e80ede1d73c67bbb95f3303af3d385a70e814fb03d9daf1b5c481221e1da56` |
| 上院 | [Full .blend](upper/download.html) | 3,130,129,996 | `7d7c1360c3304b1fc8d524cea41804f0afb79cbb57cbc3821a4cb4564f53261c` |
| 上院 | [manifest-full.csv](upper/manifest-full.csv) | 1,739,113 | `94f697d8bf3a405218fb7cdc673ca13b4301542f74f9b9e42ad63b283f58ec49` |
| 上院 | [stats-full.json](upper/stats-full.json) | 21,367 | `0c8c7b49bf7eae99995c5e650a9db5956f6ed33bfd5fe1a60ba3aaaf5fedd90d` |
| 上院 | [lod-report-full.json](upper/lod-report-full.json) | 34,490 | `901ba4c82f147c93cd380a26efe2f7bf234a309dcb820aa5e54ca45c5dfee876` |

### 页面与数据

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| [index.html](index.html) | 118,710 | `2537581fde2629898c4a6cf437df23ff124d20eb3e136647b37f05967b3955b8` |
| [data/fullset.json](data/fullset.json) | 56,161 | `c0ee99ac759870299c7fbc278adc4ecf56a666515bb82454d7b4b31656141316` |
| [data/qa-status.json](data/qa-status.json) | 4,546 | `a60e1823b00ae8f29a94c25319efd51f7433ba47400ace9d9ea6d056c516c72c` |

`index.html` 当前为 118,710 B、SHA-256 `2537581fde2629898c4a6cf437df23ff124d20eb3e136647b37f05967b3955b8`（CSS/JS 内联，单文件离线页面）。

### 媒体（16 个，84,815,281 B）

| 文件 | 类别 | 规格 | 字节 | SHA-256 |
|---|---|---|---:|---|
| [cover.png](media/cover.png) | 封面 | 3600×1600 · PNG | 7,676,903 | `9a82643656b367ffd12d6a8bf90958e2cc1939d924f2853f97dca17786794c13` |
| [lower-hero.png](media/lower-hero.png) | 主视觉 | 2400×1200 · PNG | 3,924,844 | `48995460acc554e8cc3033ccfda6fab686770bfd0009284c3bf365879d118ca6` |
| [lower-hero-clean.png](media/lower-hero-clean.png) | 主视觉（无字） | 2400×1200 · PNG | 3,842,385 | `02a45a19f5d73e0d25e38ba17c1e75a75fd6cb7b838f5268d3ef49d61b41dfd2` |
| [lower-fullset.png](media/lower-fullset.png) | 全量彩色 | 2400×1200 · PNG | 3,844,484 | `cae152363a6c5d5abb1c5b4b54d79d83959e08de4878ae3597ca950632378c36` |
| [lower-orbit.mp4](media/lower-orbit.mp4) | 环绕视频 | 1600×900 · 24 fps · 240 帧 · 10.000 s · H.264 · 无声 | 11,542,084 | `362c63e39bec7537ec35b5ea5d3323c08246fca220fbd5b8a9471c6319fac5c1` |
| [lower-orbit-poster.png](media/lower-orbit-poster.png) | 环绕海报 | 1600×900 · PNG | 1,847,496 | `db60c41b93aacfd1a5d3f21f764d2df9997f5c57ff5877d4afb268657feaee15` |
| [middle-hero.png](media/middle-hero.png) | 主视觉 | 2400×1200 · PNG | 3,634,676 | `18439a44a221e50332cf90854a5608f2effaa7d6acf9e12c5bbf4a12d1aca411` |
| [middle-hero-clean.png](media/middle-hero-clean.png) | 主视觉（无字） | 2400×1200 · PNG | 3,553,942 | `ca1ce3aef2b91792bee5276c97dfaad5d9912c6789a717b8ddd2304e2044f4c9` |
| [middle-fullset.png](media/middle-fullset.png) | 全量彩色 | 2400×1200 · PNG | 3,628,409 | `ede3386b2ead2a46a09ba706bf23f9d537cab4b05caeda43a5e5ceeb71525681` |
| [middle-orbit.mp4](media/middle-orbit.mp4) | 环绕视频 | 1600×900 · 24 fps · 240 帧 · 10.000 s · H.264 · 无声 | 11,534,201 | `c678de573c01ae7c19284d4486deeda1e2aaaf4c8778959e8c5826c8b4a3f4e0` |
| [middle-orbit-poster.png](media/middle-orbit-poster.png) | 环绕海报 | 1600×900 · PNG | 1,756,484 | `abfa291846be0c3e9c00fcb974dbedc40a0288e35b5229df2155ea66a3235ea6` |
| [upper-hero.png](media/upper-hero.png) | 主视觉 | 2400×1200 · PNG | 3,725,291 | `94aab61908512c62543bb339f3efea6c98f4a8dae2e28fe580b03c4bc9edf4f7` |
| [upper-hero-clean.png](media/upper-hero-clean.png) | 主视觉（无字） | 2400×1200 · PNG | 3,642,795 | `42ced3b41eacbd26d97d82ed89d09ea5228bb923d984ae8048844516db5e8b25` |
| [upper-fullset.png](media/upper-fullset.png) | 全量彩色 | 2400×1200 · PNG | 3,695,631 | `2bf7dc52b2342a0e1b9fb533addf47b2ca4bcac0f24ad7fc1aa3c3ced5ad27db` |
| [upper-orbit.mp4](media/upper-orbit.mp4) | 环绕视频 | 1600×900 · 24 fps · 240 帧 · 10.000 s · H.264 · 无声 | 15,142,972 | `59e803adf0dd6efea65aded96338c3a5081314c1a574a565ada528b1cba54cf9` |
| [upper-orbit-poster.png](media/upper-orbit-poster.png) | 环绕海报 | 1600×900 · PNG | 1,822,684 | `e010d56228e80e1090e2dfe0180a12df5807e5172dd9d12dadb81215cabd0135` |
| **合计** | 16 个（13 图 + 3 视频） | — | 84,815,281 | — |

- 媒体哈希由页面任务重新计算，并与 `work/fullset/art/media-report.json`（10 张静帧）及
  `work/fullset/art/orbits/motion-verify.json`（3 条视频 + 3 张海报）交叉核对。
- 三个 `.blend` 的 SHA-256 与各院 `stats-full.json` 的 `full.blend.sha256` 一致，页面构建时再次对比；
  独立 QA 已重开关键文件并复核这些哈希（见第 8 节与 QA 结论）。
- 旧 `Asset_Library.blend` 未复制、未修改；`manifest-full.csv` 行数 = LOD0 + LOD1 + LOD2（下院 8,530 / 中院 4,023 / 上院 5,334）。

## 7. 媒体制作口径与视觉偏差

- **hero / orbit 白模**：只取 LOD0，隐藏 EXC 与 LOD1/LOD2，并按已批准样张隐藏 VEG、PROP（中院源场景本身没有
  VEG 对象）。hero 为 2400×1200 2:1；orbit 为 1600×900、24 fps、240 帧、10.000 s、H.264 yuv420p、faststart、无声。
- **full-set 彩色**：包含全部非 EXC 的 BLD+RD+VEG+PROP+TER LOD0（仅隐藏 EXC/LOD1/LOD2）；2400×1200；
  无大标题，只有 kicker/页脚；未隐藏任何可见 LOD0 类别。
- **cover**：3600×1600，用三院 clean 渲染沿对角层叠，标题、命题与真实合计数字已烘焙；页面 opener 不再叠标题。
- **视觉偏差（如实）**：full-set 使用 `clay_studio` matcap + OBJECT 颜色（颜色板与背景按设计系统，光照偏离 STYLE 的
  studio light 建议）；中院 30 个 TER 网格在渲染时仅在内存中翻转法线（不保存）；环绕视频下院用 8 AA，中院/上院用 FXAA。
- **未交付**：可选的 LOD ladder / technical proof 图未制作。画面内覆盖数字四舍五入到两位，表格保留四位。
- **地形基座**：中院与上院的大块浅色平面是源场景地形基座，不是缺失模型；三院模型宽占比差异来源于此。

## 8. 校验记录

- **构建方自检（不是独立 QA）**：三院均通过 Blender 4.0.2 全新进程重开校验 41 / 41 / 41 项（每院全部通过）；报告汇总一致性 27 / 27 / 27 项；中院另通过独立脚本重开校验 42/42 与文件一致性校验 44/44；上院另通过独立脚本重开校验 44/44 与文件一致性校验 44/44。下院未另写独立脚本校验（只有管线与汇总校验）。
- **基线**：`sha256sum -c work/fullset/baseline.sha256` 复核 7/7 个文件未变；`work/fullset/baseline.sha256` 中的三个基线 .blend、三个 manifest 与旧结果页全部一致。
- **页面静态检查**：`index.html` 的 34 个唯一本地引用全部存在；外部资源 0 个、缺失章节 0 个；页面内容图片 7 张、视频 3 个、海报 3 张。
- **页面 ?selftest=1**：标题 FULLSET_SELFTEST_PASS；images 7、videos 3、posters 3；externalResources []、brokenImages []、missingSections []、missingCampusMedia []。
- **视频加载**：页面内 3 个 `<video>` 引用均在浏览器中触发 `loadedmetadata`，时长 10 s、画面 1600×900（`work/fullset/page/media-load.json`）。
- **媒体**：13 张图片经 PIL 解码校验、3 条 MP4 经 ffprobe 元数据与 `ffmpeg -f null` 完整解码；视频哈希/字节与 motion 校验报告一致（构建脚本交叉核对）。
- **文档链接**：README.md / REPORT.md 内所有本地链接均由 `verify_page.py` 逐条解析检查。
- 验证记录：`work/fullset/page/selftest-result.json`、`page-verify.json`、`media-load.json`、`page-metrics.json`、`screenshots/`。
- **独立 QA（2026-12-23 完成）**：结论 **PASS WITH FINDINGS**；764/764 项脚本检查通过、0 项失败、0 个阻断项；场景重开 558 项（下院 184 / 中院 187 / 上院 187）、媒体 64 项、页面/文档/自检 142 项；基线 7/7 OK、source 7/7 OK；重算 LOD1 覆盖 99.1759% / 99.7930% / 99.9400%，与 stats-full.json 一致；QA 未修改任何交付物（0 次编辑）。完整证据：`work/fullset/qa/QA.md`、`work/fullset/qa/qa.json`（项目相对路径）。
- **QA 发现（Lead 已接受）**：F1（low，非阻断）LOD0 两个分诊属性更新（is_lod_target / lod_skip_reason），Lead 于 2026-12-23 接受，不要求重建；F2（low，非阻断）新 LOD manifest 行的 material_names 按槽位顺序记录，Lead 于 2026-12-23 接受，不要求重建。
- **U1 刷新**：QA 证据记录于 U1 刷新前的页面/文档；本次只刷新 QA 状态、QA 文案与随之变化的文件哈希，LOD、媒体、基线、source 与 QA 证据文件未修改；刷新后的页面/文档由 `verify_page.mjs` / `verify_page.py` 重新验证。

### 构建方校验细目

| 校区 | 管线重开校验 | 汇总一致性 | 独立重开校验 | 独立文件一致性 | 基线标志 |
|---|---:|---:|---:|---:|---|
| 下院 | 41 / 0 失败 | 27 / 0 失败 | 未另写 | 未另写 | True |
| 中院 | 41 / 0 失败 | 27 / 0 失败 | 42 / 0 失败 | 44 / 0 失败 | True |
| 上院 | 41 / 0 失败 | 27 / 0 失败 | 44 / 0 失败 | 44 / 0 失败 | True |

> 管线、汇总与独立脚本校验都是构建流程内的自检，与独立 QA 分开记录；独立 QA 已于 2026-12-23 完成，结论
> **PASS WITH FINDINGS**（764/764，0 个阻断项）。
> F1/F2 low 发现由 Lead 接受；QA 证据为 `work/fullset/qa/QA.md`、`work/fullset/qa/qa.json`（项目相对路径）。

## 9. 已知限制

- 64 三角面门槛（LOD1）/ 10,000 三角面门槛（LOD2）；低于 64 的 6,385 个资产显式跳过，
  EXC 72 个保留原原因。
- 未做贴图降采样、材质合并或体积压缩；未把演示楼名写回 `.blend`；未修改 `source/` 与基线交付物。
- LOD1/LOD2 是额外隐藏对象；没有做运行时基准或引擎/加载时性能测试（ffprobe 只检查媒体元数据），不作加速比声明。
- covered 只按 counted 三角面；不是 unique mesh 覆盖，也不要求每个资产都有 LOD1。
- 未生成目标 73 个（LOD1 65 / LOD2 8）；
  LOD2 失败全部在中院；失败目标保留 LOD0 / 已有 LOD1。
- 中院/上院的 LOD1 包围盒保护重试是已披露的本地构建适配（下院未使用，LOD2 未使用）；阈值与硬校验未被放宽。
- 白模 hero/orbit 隐藏 VEG/PROP；全量可见集合只在 full-set 彩色图中出现；所有图都隐藏 EXC 与 LOD1/LOD2。
- full-set 光照偏离、中院 TER 法线内存翻转、下院 8 AA 与中院/上院 FXAA 均为已披露的制作口径。
- **QA 发现（均已接受）**：F1 low — LOD0 的 `is_lod_target` / `lod_skip_reason` 在 11,700 个对象上更新
  （SPEC §3.3 的分诊实现；无几何/材质/名称变更，详见第 3 节）；F2 low — 新增 LOD manifest 行的 `material_names`
  按材质槽位顺序，LOD0 行按字母序（8,530 行的材质名集合与材质数量一致，场景材质绑定未改）。两项均非阻断，
  Lead 于 2026-12-23 接受，不要求重建。
- **QA 结论**：独立 QA 已完成，PASS WITH FINDINGS（764/764 项通过，
  0 个阻断项；Triage/哈希/媒体等均通过；完整证据见 QA 结论与 `work/fullset/qa/QA.md`、`work/fullset/qa/qa.json`）。
- **QA 摘要**：`data/qa-status.json`（`status: "passed_with_findings"`，`qa_passed: true`）；QA 证据对应 U1 刷新前的页面/文档，
  本次只刷新 QA 状态与哈希，不改 LOD、媒体或基线。

## 10. 复现

以下命令是原项目工作区的复现记录；GitHub 发布包不包含它们需要的基线 `.blend` 输入。

```bash
cd /home/april/repo/projects/cuhksz-campus3d-optimization

# LOD（Blender 4.0.2；一次只运行一个，runner 自带共享锁）
bash work/fullset/lower/run_fullset_lower.sh
bash work/fullset/middle/run_fullset_middle.sh
bash work/fullset/upper/run_fullset_upper.sh

# 数据、页面与文档
python3 work/fullset/page/build_page.py
python3 work/fullset/page/build_docs.py

# 页面自检 + 静态/媒体/基线复核
node work/fullset/page/verify_page.mjs
python3 work/fullset/page/verify_page.py
```

重建页面后应重跑验证；若 `stats-full.json` / 媒体改变，页面、文档与数据都需要重建。Blender 资产重开校验与独立 QA
仍由对应任务负责。相关脚本：[build_page.py](work/fullset/page/build_page.py)、
[build_docs.py](work/fullset/page/build_docs.py)、[verify_page.py](work/fullset/page/verify_page.py)、
[verify_page.mjs](work/fullset/page/verify_page.mjs)。
