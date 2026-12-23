# 三院全量优化 + Atlas


![三院全量优化 + Fullset Atlas 封面](media/cover.png)

> **GitHub Release v2.0 发布版。** 本目录是原项目 `deliverables/fullset/` 的公开副本：三院 `Full.blend`
> 共 8.03GB，存放在 [Release v2.0](https://github.com/Josh-Zhangccc/cuhk-sz-campus-3d-models/releases/tag/v2.0)，下院为 1 个文件、中院与上院各拆成 2 个分卷（GitHub 单文件 2GB 限制）；
> 报告、图集、媒体、manifest、统计、QA 与构建记录保存在仓库。点击下表中的 "Full .blend" 会打开各院
> `download.html`（含 Release 直链、分卷大小、SHA-256 与合并命令）。打包适配和 QA 快照差异见
> [PACKAGING.md](PACKAGING.md)。

**English.** Release v2.0 adds a full-set LOD layer to the three CUHK-SZ campus scenes: 5,250 new LOD1
and 616 new LOD2 objects; LOD1 counted-triangle coverage is 99.18% / 99.79% / 99.94% for Lower / Middle /
Upper. LOD0 is preserved, 73 LOD targets did not pass the strict checks (listed in the report), and no runtime
speed-up is claimed. The three `.blend` files are Release assets in five parts; reports, manifests, QA and the
offline Atlas are in this directory. Licensed CC BY 4.0 (upstream attribution below).


**离线入口**：[index.html](index.html) · **构建报告**：[REPORT.md](REPORT.md) · **机器可读数据**：[data/fullset.json](data/fullset.json)  
生成日期：2026-12-23 · 三维渲染/校验工具：Blender 4.0.2 · 上游模型 CC BY 4.0

> **QA 状态：PASS WITH FINDINGS（独立 QA 已完成；0 个阻断项）。**
> 764/764 项脚本检查通过：场景重开 558 项
> （下院 184 / 中院 187 / 上院 187）、
> 媒体 64 项、页面/文档/自检 142 项；基线 7/7 OK、
> source 7/7 OK。两项 low 发现 F1/F2 已由 Lead 于 2026-12-23 接受；QA 未修改任何交付物。
> 摘要见 [data/qa-status.json](data/qa-status.json)，完整证据为 `work/fullset/qa/QA.md`、`work/fullset/qa/qa.json`（项目相对路径）。

## 一眼看结果

- 三院共 11,892 件 LOD0 资产全部有去向：5,370 个有 LOD1
  （其中既有 120 个、本次新增 5,250 个）、
  65 个 LOD1 目标未生成、6,385 个低于 64 三角面显式跳过、
  72 个 EXC 保留原跳过原因。
- 新增 LOD2 616 个（既有 9 个，共 625 个）；
  8 个 LOD2 目标未生成，全部在中院。
- 全量网格对象 **17,887** 个（基线 12,021 个，新增 5,866 个）。
- LOD1 counted 三角面覆盖率：下院 99.1759% /
  中院 99.7930% /
  上院 99.9400%，均达到 ≥99.0% 硬指标。
- 媒体共 16 个文件：13 张图（封面、主视觉、无字版、全量彩色、海报）+
  3 条 10 秒 360° 环绕视频。
- LOD0 几何/材质/名称、旧 LOD1/LOD2 与基线交付物保持原样（LOD0 仅更新两个分诊字段；基线 7/7 复核通过）；新变体是额外隐藏对象。
- 没有做贴图降采样、材质合并或体积压缩；没有运行时性能 benchmark；**独立 QA 已完成（PASS WITH FINDINGS，764/764，0 阻断；F1/F2 low 已接受）**。

## 交付清单

```
optimized/（GitHub 发布副本）
├── index.html                离线单页（CSS/JS 内联，仅本地相对资源）
├── README.md / REPORT.md / PACKAGING.md  本说明 / 构建报告 / 发布打包说明
├── data/
│   ├── fullset.json          机器可读汇总（数字、文件、哈希、QA 状态）
│   └── qa-status.json        QA 摘要（PASS WITH FINDINGS；qa_passed true）
├── media/                    16 个媒体文件
├── lower/                    download.html + manifest / stats / lod-report
├── middle/                   download.html + manifest / stats / lod-report
├── upper/                    download.html + manifest / stats / lod-report
└── work/fullset/             构建/QA/设计记录（本包文档链接引用）
```

本包三院目录各有 `download.html` + `manifest-full.csv`、`stats-full.json`、`lod-report-full.json` 三个文件；`<Campus>_Full.blend` 在 Release v2.0（下院 1 个文件；中院、上院各 2 个分卷）。
旧 `Asset_Library.blend` 未复制、未修改；全量变体都在这三个 `Full.blend` 内。

### 三院文件大小与 SHA-256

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

### 页面与数据文件

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| [index.html](index.html) | 118,710 | `2537581fde2629898c4a6cf437df23ff124d20eb3e136647b37f05967b3955b8` |
| [data/fullset.json](data/fullset.json) | 56,161 | `c0ee99ac759870299c7fbc278adc4ecf56a666515bb82454d7b4b31656141316` |
| [data/qa-status.json](data/qa-status.json) | 4,546 | `a60e1823b00ae8f29a94c25319efd51f7433ba47400ace9d9ea6d056c516c72c` |

> `index.html` 当前大小 118,710 B、SHA-256 `2537581fde2629898c4a6cf437df23ff124d20eb3e136647b37f05967b3955b8`。哈希口径：`.blend` 与 manifest 的
> SHA-256 取自各院 `stats-full.json`（构建与 art 校验时已核对）；`stats-full.json`、`lod-report-full.json`、
> manifest 与全部媒体由页面任务重新计算/交叉核对。独立 QA 已复核这些文件与哈希（见 QA 结论）；QA 未修改交付物。

## 关键数字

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

- **LOD1 覆盖口径（covered）**：Σ 已有 LOD1 的非 EXC LOD0 资产的 counted 三角面 ÷ Σ 全部非 EXC LOD0 资产的 counted 三角面。
  分母不使用 unique mesh，分子不混入 LOD1 自身面数；它不是加载时间、显存或帧率。LOD2 是否生成不影响这个数字。
- **目标覆盖率（LOD2）**：按 ≥10,000 三角面目标资产的 counted 三角面口径，三院为 下院
  100% / 中院
  88.2162% / 上院
  100%；中院被 8 个未生成的 LOD2 目标拉低。
- **LOD0 分诊字段**：只更新了 `is_lod_target` 与 `lod_skip_reason`（下院
  5,535 / 中院
  2,877 / 上院
  3,288 个对象）；几何、材质、名称、变换、集合与旧 LOD 未改。
- **共享网格**：新增 LOD1 5,250 个对象使用 4,607 个唯一网格，
  56 个共享组、699 个共享实例，省下
  643 次减面；LOD2 616 个对象使用
  285 个唯一网格，省下 331 次减面。
  两级共省 974 次减面，最大共享组 57 个实例。

## 未达标与失败目标

| 校区 | LOD1 未生成 | LOD2 未生成 | 失败原因（LOD1 / LOD2） |
|---|---:|---:|---|
| 下院 | 54 | 0 | LOD1：bbox 漂移 51、三角比上限 2、法线 1；LOD2：— |
| 中院 | 7 | 8 | LOD1：bbox 漂移 4、三角比上限 3；LOD2：bbox 漂移 8 |
| 上院 | 4 | 0 | LOD1：bbox 漂移 2、三角比上限 2；LOD2：— |
| 合计 | 65 | 8 | LOD1：bbox 漂移 57、三角比上限 7、法线 1；LOD2：bbox 漂移 8 |

- 失败目标保留 LOD0；LOD2 失败时保留已生成的 LOD1。原因按首个未通过的 hard check 归类（bbox 漂移、三角比上限、法线）。
- 中院 10 个、上院 24 个 LOD1
  在标准比例全部失败后，通过同一 Decimate COLLAPSE 的顶点组权重保护世界包围盒极端 5%/10% 条带重试通过；下院未使用，LOD2 未使用。
  比例顺序、三角上限与全部硬校验未被放宽，详见各院 `lod-report-full.json` 的 `protected_bbox_retry` / `deviations`。

## 如何下载、打开与切换 LOD

先从本包 `lower/download.html`（或 Release v2.0）下载 Full .blend；中院、上院先按说明合并分卷。以下以包根目录下的 `lower/Lower_Campus_Full.blend` 为例，用 Blender 4.0.2 查看；不要保存覆盖交付文件，需要保存请另存为。

1. 打开文件。例如：
   ```bash
   /usr/bin/blender lower/Lower_Campus_Full.blend
   ```
   中院、上院把文件名替换为 `Middle_Campus_Full.blend` / `Upper_Campus_Full.blend`。
2. **默认可见性**：LOD0 可见。新增 LOD1/LOD2 对象名为 `<asset_id>_LOD1` / `<asset_id>_LOD2`，与 LOD0 同集合，
   同时设置了 `hide_viewport=True` 与 `hide_render=True`，所以在视口和渲染中默认隐藏；旧的 40 个 LOD1 / 3 个 LOD2 按基线状态保留。
3. **在 Outliner 中切换**：按名称搜索 `_LOD1` / `_LOD2`（或按自定义属性筛选），打开对象的视口显示与渲染可见性
   （Outliner 右侧的显示器/相机图标；若对象还被视图层临时隐藏，再点眼睛图标）。要只比较某一级，先把同集合中的
   LOD0 与另一级隐藏，避免叠在一起。
4. **用脚本只显示一级**（Blender 的 Scripting 文本编辑器；只改内存状态，不保存）：
   ```python
   import bpy

   def show_level(level):
       for ob in bpy.data.objects:
           if "lod" not in ob:
               continue
           if ob.get("category") == "EXC":
               continue
           is_target = int(ob["lod"]) == level
           ob.hide_viewport = not is_target
           ob.hide_render = not is_target
           try:
               ob.hide_set(not is_target)
           except RuntimeError:
               pass

   show_level(1)   # 只看 LOD1；show_level(0) 回到 LOD0；show_level(2) 只看 LOD2
   ```
5. **属性**：每个 LOD 对象保留 `asset_id`、`category`、`zone_id`、`source_*`、`display_name`；新增对象带
   `lod`（1/2）与 `linked_lod0`（对应 LOD0 对象名）、`is_lod_target=0`、`lod_skip_reason=""`。LOD0 的
   `is_lod_target=1` 表示它有 LOD1；`lod_skip_reason` 写明显式跳过/失败原因。
6. **共享网格**：多个 LOD0 共享同一网格时，LOD 对象共享结果网格；同一 `mesh_name` 的多个实例是同一个网格数据块。
   `manifest-full.csv` 的 `mesh_name`、`mesh_instances`、`notes`（含 `ratio_parameter`、`hidden_object_level`、`shared_lod_mesh`）可查。
7. **没有运行期自动切换**：本包只交付 Blender 资产与离线图册，不包含引擎运行期 LOD 切换、加载或性能测试。
8. **基线文件**：旧的 `<Campus>_Campus.blend`、`Asset_Library.blend` 仍保留在原项目与 v1.3 发布中，未改动；本包不包含它们；`Full.blend` 是新的全量文件。

## 媒体与展示口径

媒体共 16 个（84,815,281 B），全部在 [media/](media)：

| 文件 | 类别 | 规格 | 字节 |
|---|---|---|---:|
| [cover.png](media/cover.png) | 封面 | 3600×1600 · PNG | 7,676,903 |
| [lower-hero.png](media/lower-hero.png) | 主视觉 | 2400×1200 · PNG | 3,924,844 |
| [lower-hero-clean.png](media/lower-hero-clean.png) | 主视觉（无字） | 2400×1200 · PNG | 3,842,385 |
| [lower-fullset.png](media/lower-fullset.png) | 全量彩色 | 2400×1200 · PNG | 3,844,484 |
| [lower-orbit.mp4](media/lower-orbit.mp4) | 环绕视频 | 1600×900 · 24 fps · 240 帧 · 10.000 s · H.264 · 无声 | 11,542,084 |
| [lower-orbit-poster.png](media/lower-orbit-poster.png) | 环绕海报 | 1600×900 · PNG | 1,847,496 |
| [middle-hero.png](media/middle-hero.png) | 主视觉 | 2400×1200 · PNG | 3,634,676 |
| [middle-hero-clean.png](media/middle-hero-clean.png) | 主视觉（无字） | 2400×1200 · PNG | 3,553,942 |
| [middle-fullset.png](media/middle-fullset.png) | 全量彩色 | 2400×1200 · PNG | 3,628,409 |
| [middle-orbit.mp4](media/middle-orbit.mp4) | 环绕视频 | 1600×900 · 24 fps · 240 帧 · 10.000 s · H.264 · 无声 | 11,534,201 |
| [middle-orbit-poster.png](media/middle-orbit-poster.png) | 环绕海报 | 1600×900 · PNG | 1,756,484 |
| [upper-hero.png](media/upper-hero.png) | 主视觉 | 2400×1200 · PNG | 3,725,291 |
| [upper-hero-clean.png](media/upper-hero-clean.png) | 主视觉（无字） | 2400×1200 · PNG | 3,642,795 |
| [upper-fullset.png](media/upper-fullset.png) | 全量彩色 | 2400×1200 · PNG | 3,695,631 |
| [upper-orbit.mp4](media/upper-orbit.mp4) | 环绕视频 | 1600×900 · 24 fps · 240 帧 · 10.000 s · H.264 · 无声 | 15,142,972 |
| [upper-orbit-poster.png](media/upper-orbit-poster.png) | 环绕海报 | 1600×900 · PNG | 1,822,684 |
| **合计** | 16 个（13 图 + 3 视频） | — | 84,815,281 |

- **白模 hero / orbit**：只渲染 LOD0，隐藏 EXC 与 LOD1/LOD2；并按已批准样张隐藏 VEG 与 PROP（中院源场景本身无 VEG 对象）。
  画面内烘焙了标题与真实数字（覆盖四舍五入到两位）。
- **全量彩色 full-set**：包含全部非 EXC 的 BLD+RD+VEG+PROP+TER LOD0，隐藏 EXC 与 LOD1/LOD2；没有 LOD ladder 图。
- **封面**：3600×1600，来自三院 clean 渲染的层叠，标题、命题与合计数字已烘焙；页面不再叠第二层标题。
- **环绕视频**：1600×900、24 fps、240 帧、10.000 s、H.264 yuv420p、faststart、无声；frame 0 = 海报帧，首尾循环。
  下院用 8 AA；中院/上院在离线时间控制下使用 FXAA（同一渲染设置下的披露覆盖）。
- **渲染偏差**：全量彩色视图用 `clay_studio` matcap + OBJECT 颜色（颜色板/背景按设计系统，光照偏离 STYLE 的 studio light 建议）；
  中院 30 个 TER 网格法线朝下，仅在渲染内存中翻转，不写回 `.blend`。全尺寸与完整哈希见 [REPORT.md](REPORT.md)。

## 校验与证据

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

> 上表中的“构建方自检”与页面自检属于构建方/页面任务验证，不是独立 QA。独立 QA 已于 2026-12-23 完成，结论
> **PASS WITH FINDINGS**（764/764，0 个阻断项；
> F1/F2 low 发现已由 Lead 接受）。完整证据：`work/fullset/qa/QA.md`、`work/fullset/qa/qa.json`；
> 摘要见 [data/qa-status.json](data/qa-status.json)。

## 已知限制

- **64 三角面门槛**：LOD1 只做非 EXC 且 counted 三角面 ≥64 的 LOD0；更小的 6,385 个资产不静默忽略，
  逐件记录为 `below_fullset_lod1_min_triangles_64`。
- **未做贴图/材质/压缩优化**：没有贴图降采样、材质合并或体积压缩；贴图与材质保持基线的引用关系。
- **没有运行时 benchmark**：没有测加载时间、帧率、显存或绘制调用；页面数字不能换算成性能提升。
- **变体让文件更大**：全量对象 17,887 比基线 12,021 多
  5,866 个；三院全量 `.blend` 合计
  8,032,779,988 B，基线合计 5,446,047,036 B。
- **covered 的边界**：只按 counted 三角面计算，不是 unique mesh，也不是“所有资产都有 LOD1”；LOD2 是否生成不影响它。
- **基线未改、名称未写回**：基线 7 个文件哈希 7/7 未变，`source/` 未改；演示楼名没有写回主 `.blend`，`display_name` 仍是资产 id。
- **EXC 与失败项**：EXC 72 个保留原跳过原因；LOD1 未生成 65 个、
  LOD2 未生成 8 个（全部在中院）；失败目标保留 LOD0，LOD2 失败时保留 LOD1。
- **包围盒保护重试**：中院 10 个、上院
  24 个 LOD1 使用顶点组权重保护重试；未放宽任何阈值与硬检查，
  详见报告。
- **媒体展示口径**：白模 hero / orbit 隐藏 VEG/PROP；full-set 彩色包含全部非 EXC 可见集合；EXC 与 LOD 在所有图里隐藏。
- **地形基座**：中院与上院大块浅色平面是源场景的地形基座，不是缺失的模型。
- **manifest `material_names` 顺序（QA F2，low，已接受）**：LOD0 行按字母序，新增 LOD1/LOD2 行按材质槽位顺序；
  8,530 行的材质名集合与材质数量一致，场景材质绑定未改；QA 未要求重建。
- **QA 结论**：独立 QA 已完成，PASS WITH FINDINGS（764/764 项通过，0 个阻断项）；
  F1/F2 low 发现均非阻断并由 Lead 于 2026-12-23 接受。详见 QA 章节与 [data/qa-status.json](data/qa-status.json)。

## 复现

以下命令是原项目工作区的复现记录；GitHub 发布包不包含它们需要的基线 `.blend` 输入。
发布包内可直接校验的是 Release 资产的 SHA-256、`index.html?selftest=1` 与 `work/fullset/qa/QA.md` 的证据。

```bash
cd /home/april/repo/projects/cuhksz-campus3d-optimization

# LOD 构建（Blender 4.0.2；一次只运行一个，每个 runner 都使用共享锁）
bash work/fullset/lower/run_fullset_lower.sh
bash work/fullset/middle/run_fullset_middle.sh
bash work/fullset/upper/run_fullset_upper.sh

# 数据、离线页面与本文档
python3 work/fullset/page/build_page.py
python3 work/fullset/page/build_docs.py

# 页面自检（headless Chrome）+ 静态/媒体/基线复核
node work/fullset/page/verify_page.mjs
python3 work/fullset/page/verify_page.py
```

相关工作记录：[SPEC.md](work/fullset/SPEC.md) · [设计规范](work/fullset/design/STYLE.md) ·
[静帧交接](work/fullset/art/README.md) · [环绕视频交接](work/fullset/art/orbits/README.md) ·
[下院构建记录](work/fullset/lower/README.md) · [中院构建记录](work/fullset/middle/README.md) ·
[上院构建记录](work/fullset/upper/README.md)。

---

生成：work/fullset/page/build_page.py（run `run-mxyxlpui-5iun`，task `page`）· 页面构建日期 2026-12-23 ·
页面资源均为本地相对路径；[REPORT.md](REPORT.md) 含完整失败名单与媒体哈希。
