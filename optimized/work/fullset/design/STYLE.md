# Fullset Atlas · 视觉设计包（design, 2026-12-23）

范围：只定义视觉与页面系统；不运行 3D、不产出最终媒体、不改 `deliverables/**`、不代表 QA。
所有图片/页面文案的最终数字必须来自 `deliverables/fullset/**` 的实际 `stats-full.json` /
`lod-report-full.json`；本包的 `mockup.html` 只是版式样张，数字为基线或 SPEC 目标（已显著标注）。

已批准基准：`deliverables/samples/showcase/`（下院白色模型主视觉 + 10 s 环绕）与
`deliverables/samples/index.html` 的深海军蓝/青绿/衬线中文 + Space Grotesk 系统。
**延续它，而不是重做它。**

---

## 1. 艺术方向

**一句话：深色档案馆里的一册白色建筑模型图版（night archive · white clay · atlas plates）。**

- **底色**：近黑海军蓝（`#080F19` / `#0A111B`），右上/主体处有非常克制的青绿-蓝径向辉光；
  页面与图片使用同一组渐变，不要变成纯黑、不要霓虹、不要玻璃拟态堆叠。
- **主体**：白色/象牙色 clay 模型，matcap `clay_studio`；靠体量、光影和留白说话。标题不压模型。
- **信号色**：青绿 `#7ED5C1`（页面）/ `#6FD3C0`（图片烘焙）只用于少量强调：短线、kicker、
  数字单位、可点击态。琥珀 `#F0C259` 只用于“限制/警告”，珊瑚红 `#EF927E` 只用于失败/风险，
  不做装饰色。
- **版面**：美术馆图录式的细线、编号、图版说明。大字号衬线中文标题 + 细体 Latin 副题；
  generous margins；信息密度高但一定要有呼吸区。
- **不要**：圆角卡片满屏、彩色渐变文字、emoji、粗描边、投影很重的高光玻璃、多个主色竞争、
  外部字体/CDN、把“性能/提速”当卖点。

页面结构记忆点：`封面 + 一条命题 → 三条原则 → 三院图版 → 优化账本 → 文件账本 → 如实限制`。

---

## 2. 色板与材质

### 2.1 页面 / 图片共用色

| Token | Hex / RGB | 用途 |
|---|---|---|
| ink-950 | `#050A11` | 页面最深底、图片边缘暗部 |
| ink-900 | `#080F19` | 页面 body 底 |
| bg-top | RGB 9,16,28 (`#09101C`) | 图片顶部渐变起点（沿用已批准样张） |
| bg-bottom | RGB 28,48,71 (`#1C3047`) | 主视觉底部渐变；orbit 用 27,45,67 (`#1B2D43`) |
| glow | RGB 32,84,96 | 模型背后的径向辉光（hero ×0.55，orbit ×0.50） |
| panel | `#0F1B2A` / rgba(11,22,36,.72) | 表格、文件组、说明块 |
| line | rgba(158,177,198,.16) | 细线；强线用 .28–.32 |
| text | `#EEF3F8` | 主文字（图片 TEXT 238,243,248） |
| text-soft | `#C8D5E4` | 导语/长文 |
| muted | `#9CAFC4` | 次级说明（图片 MUTED 156,175,196） |
| dim | `#6E8297` | 脚注、来源（图片 DIM 110,130,151） |
| teal | `#7ED5C1` | 页面强调（已批准页面 sample 的 accent） |
| teal-baked | `#6FD3C0` | 图片烘焙标题的强调色（sample compose 脚本） |
| amber | `#F0C259` | 限制/警告 only |
| rose | `#EF927E` | 失败/风险 only |

图片背景沿用已批准脚本：顶部到底部线性渐变 + 位于模型后方的径向辉光 + 细颗粒
（hero：σ≈3.0、seed 20261222，orbit：σ≈2.6、seed 20261222）。**不要**把页面 / 图片改成纯黑或高饱和蓝紫。

### 2.2 全量彩色 maquette 色板（仅用于 full-set / colour 视图）

目标气质：象牙建筑、鼠尾草绿植被、石墨道路、低饱和黄铜/陶土点缀；不是写实贴图，也不是糖果色。
所有图片仍放在同一深色底上。

| 类别 | 主色（sRGB） | 明/暗变体 | 占比目标 | 备注 |
|---|---|---|---|---|
| BLD 建筑 | `#E3D9C7` | `#EFE9DC` / `#D3C6AF` | 60–70% | 不要纯白；屋顶/阴影靠光照，不要额外描边 |
| VEG 植被 | `#7F9776` | `#9CAF8D` / `#627A5C` | 12–18% | 鼠尾草灰绿；不要鲜绿 |
| RD 道路/铺装 | `#454D56` | `#585F66` | 10–15% | 石墨灰蓝；避免与深色底融在一起（靠亮边/高光区分） |
| TER 地形/地面 | `#C7BDAB` | `#B5AA96` | 随场景 | 石色；草坡可用 `#AEB99D`，不要比 VEG 更绿 |
| PROP 小品 | `#B28E5E` / `#C07962` | — | 4–8% | 低饱和黄铜/陶土；点缀，不要抢主体 |
| 水体/玻璃（如存在） | `#7E97A3` | — | — | 灰蓝，不要高饱和青蓝色 |
| EXC / LOD1 / LOD2 | — | — | 0% | 隐藏，不进入任何图 |

- **光照**：Workbench `STUDIO`，默认 studio light，阴影强度约 0.25–0.35，cavity 开、
  specular 高光关闭或很弱；白模主视觉继续用 matcap `clay_studio`。不要叠加真实天空/HDRI 颜色。
- **上色方式**：优先 `color_type='MATERIAL'`，临时修改 viewport display color；或 `color_type='OBJECT'`
  按类别给 object color（同类别可做极轻的明度变化）。**只在内存中改，不保存 `.blend`，不写回素材。**
  若色彩值经过线性空间转换，先在 2–3 个色块上测试，确保最终 sRGB 接近表中的 hex。
- **构图**：full-set 相机比 hero 略高（仰角约 +5–8°）、略远（半径 +5–10%），让道路、地形、植被读得出来；
  仍用各院 hero 的方位角，保持“一个家族”。禁止隐藏 VEG/PROP/TER（只隐藏 EXC 与 LOD1/LOD2）。
- **验收（视觉）**：在 100% 裁切和 1600 px 预览下，象牙-地形-道路三层能分开；植被不脏不亮；
  没有颜色溢出/过曝；与黑色底对比明确。若快速测试后仍然“糊”，按 SPEC 退回到 full-set 白模版本，
  并在页面上明说，不要硬发 muddy 图。
- **图上文字**：full-set 彩色视图建议 **无标题**（页面提供标题和图例）；不要在主视觉式标题覆盖模型。

---

## 3. 字体与标题系统

已批准样张使用的是本机字体（页面用 CSS 栈回退，无外链）：

| 用途 | 字体（本机文件） | CSS 回退栈 |
|---|---|---|
| 中文大标题 | Noto Serif CJK SC Bold（`NotoSerifCJK-Bold.ttc`） | `"Noto Serif CJK SC","Noto Serif SC","Source Han Serif SC","Songti SC","STSong",serif` |
| 中文正文 / 副题 | Noto Sans CJK SC Regular / Bold | `"Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif` |
| Latin 标题 / 数字 | Space Grotesk Bold | `"Space Grotesk","Aptos","Helvetica Neue",Arial,sans-serif` |
| Latin 细题 / kicker | Space Grotesk Medium / Light | 同上 |
| 等宽路径 | ui-monospace 系统栈 | `ui-monospace,SFMono-Regular,JetBrains Mono,Menlo,Consolas,monospace` |

原则：中文标题一定用衬线；Latin 标题/数字用 Space Grotesk（细/粗对比，避免全部加粗）；
正文中文不再使用衬线；不用斜体中文；kicker 只用小号大写 Latin，字距 0.18–0.22em。

### 3.1 三院标题（图片内烘焙文字，与页面章节标题一致）

| 图版 | Kicker | 中文标题 | Latin 标题 | 副题（hero） / 环绕标题 |
|---|---|---|---|---|
| 01 | `FULLSET ATLAS 01` | 下院 | Lower Campus | `CUHK-SZ 校园 3D 资产 · 全量优化图版` |
| 02 | `FULLSET ATLAS 02` | 中院 | Middle Campus | 同上 |
| 03 | `FULLSET ATLAS 03` | 上院 | Upper Campus | 同上 |
| orbit | `FULLSET ATLAS 01 · 10 S ORBIT` | 下院 | Lower Campus | `360° 环绕 · 10 秒 · 24 fps · Blender 4.0.2` |
| cover | `CUHK-SZ · CAMPUS 3D FULLSET ATLAS` | 三院成册 | Fullset Atlas | `三院全量优化 + Atlas` |

- 永远 `下院 Lower Campus` / `中院 Middle Campus` / `上院 Upper Campus`；不要写 “garden / 园”。
- 英文只作副题/标签，不做主叙事。新文案以中文为主。
- 图片内的 Latin 与中文基线对齐方式沿用 sample：中文大标题在左，Latin 小一些、贴其右侧
  （中文基线略低 20–30 px）；不把 Latin 放进中文上方。

### 3.2 已批准配色的精确坐标（供渲染/后期复用）

**Hero still，2400×1200（2:1），x0=120, y0=78：**

| 元素 | 位置/字号 | 颜色 |
|---|---|---|
| 青绿短线 | `x0..x0+56`，`y0..y0+6` | teal baked |
| kicker | `(x0+75, y0-12)`，Space Grotesk Medium 25 px，tracking 2 px | teal baked |
| 中文标题 | `(x0-4, y0+34)`，Noto Serif CJK Bold 128 px | text |
| Latin 标题 | `(x0+cn_w+26, y0+84)`，Space Grotesk Bold 70 px | text |
| 副题 | `(x0+2, y0+188)`，Noto Sans CJK Regular 30 px | `#D6E2EE` |
| 数据行 | `(x0+2, y0+232)`，Noto Sans CJK Regular 25 px | muted |
| 左下来源 | `(120, H-66)`，Noto Sans CJK Regular 20 px | dim |
| 右下标记 | `(W-120, H-66)`，Space Grotesk Medium 20 px，tracking 1.5，右对齐 | dim |

数据行示例（最终替换成真实全量数字）：
`5,625 个基础资产 / 新增 2,607 个 LOD1 / 309 个 LOD2 / LOD1 覆盖 ≥99.0%`
左下来源示例：`模型：CUHK-SZ 校园 3D 资产（上游 CC BY 4.0） · 渲染：Blender 4.0.2 Workbench · 背景与版式为展示后期`
右下：`FULLSET / ATLAS`。

如果 hero 用 16:9 输出：按 `W/2400` 缩放 x 与字号，y 可从同样的 70–100 px 安全区开始；但优先 2:1，
因为已批准下院主视觉与页面封面/图版的关系最稳。

**Orbit overlay，1600×900（16:9），x0=64, y0=46：**

| 元素 | 位置/字号 | 颜色 |
|---|---|---|
| 青绿短线 | 36×5 px，`(x0,y0)` | teal baked |
| kicker | `(x0+48, y0-11)`，Space Grotesk Medium 15 px，tracking 1.8 | teal baked |
| 中文标题 | `(x0-2, y0+22)`，Noto Serif CJK Bold 70 px | text |
| Latin 标题 | `(x0+cn_w+16, y0+44)`，Space Grotesk Bold 36 px | text |
| 副题 | `(x0+2, y0+110)`，Noto Sans CJK Regular 18 px | muted |
| 右下标记 | `(W-64, H-46)`，Space Grotesk Medium 13 px，tracking 1.2，右对齐 | rgba(126,145,166,.92) |

副题固定：`360° 环绕 · 10 秒 · 24 fps · Blender 4.0.2`。右下：
`CUHK-SZ CAMPUS 3D ASSETS / FULLSET`。标题带 4–6 px 高斯投影，保证压住亮部也可读。

**安全区（三院一致）**

- Hero 2:1：标题块约 `x 100–1100, y 60–340`。**模型不得穿过/遮住标题**；标题背后保持深色天空/留白。
  如果模型不可避免进入左上空域，先把相机 target 微调（让主体向右下移动）、增大半径 5–10%，
  或加一层非常轻的左上方暗角（≤15%），但不要用大块半透明底板。建议主体视觉中心在 `(58%, 60%)`。
- Orbit 16:9：标题块约 `x 50–620, y 36–190`；主体始终在 `y ≥ 200` 以下，横向填充约 72–80%。
- 页面章节标题使用相同字样与层级；图片上已经烘焙的标题，页面不要再重复画一遍同样的 header。

### 3.3 页面标题层级（CSS 已在 `atlas.css` 中）

- 页面 opener：`h1` 中文衬线 2 行：`三院全量优化` 换行 `+ Atlas`（`+` 用 teal，Atlas 用 Space Grotesk Light）。
  Lead 里必须出现完整一句 **“三院全量优化 + Atlas”** 的命题。
- 章节 `h2`：`下院 Lower Campus` 同一行（中文衬线 + Latin Light 0.58em），前面放巨大细体索引 `01/02/03`。
- 结果/文件/限制：`h2` 衬线，配 Latin kicker；`h3` 用无衬线小标题。
- 封面已烘焙标题；页面 opener 不重复 “三院成册”，只用页面命题 + 封面图版。

---

## 4. 相机方向（三院）

只使用已有的 bbox/相机数据；以下均是**建议起点**，最终必须用一帧实际渲染确认，不凭想象卡死。

### 4.1 已知数据（来自 `work/<campus>-campus/camera.json`，实际导入的非 EXC 几何 AABB）

| 院 | bbox 中心 | bbox 尺寸 | 投影宽（world） | 已有预览相机（ORS，固定机位） |
|---|---|---|---|---|
| 下院 | (-665.1, 1009.4, 83.6) | 2392.2 × 739.6 × 194.6 | 2499.5 | loc (184.1,-1255.1,1838.6) → target (-665.1,1009.4,83.6) |
| 中院 | (1274.4, 6.8, 46.9) | 1152.0 × 1094.8 × 146.5 | 1463.0 | loc (1824.4,-1459.9,1183.5) → target (1274.4,6.8,46.9) |
| 上院 | (358.9, -809.9, 60.6) | 1432.9 × 1512.5 × 355.1 | 1872.8 | loc (1078.0,-2727.6,1546.8) → target (358.9,-809.9,60.6) |

- 三个预览相机的水平方位角都约 **-69.5°**（相机在 +X / -Y 象限），仰角约 36°；
  它们只是固定预览，不是审美最优，但说明这个方向可读、不会翻车。
- 已批准的下院 hero / orbit 用的是另一方位：orbit 相机
  `pos (1234.431, 3331.103, 1458.923) → target (-665.0, 1009.0, 60.0)`，lens 35 mm，
  radius ≈ 3000，仰角 ≈ 25°，方位角 ≈ **+50.7°**（+X/+Y 象限）。**这一机位是基准**，下院主视觉与
  orbit 必须与它同族。
- 运动公式：`pos = center + radius * (cos az * cos elev, sin az * cos elev, sin elev)`。
  35 mm 镜头在 36 mm 画幅上水平 FOV ≈ 54.4°，按投影宽 / 目标占比反推半径：
  `radius ≈ (projected_width / fill) / (2 * tan(27.2°))`。下院 2499.5 / 0.81 ≈ 3086（实测 3000 可用），
  中院 1463 / 0.76 ≈ 1925，上院 1872.8 / 0.76 ≈ 2464。下面的推荐值即按此取。

### 4.2 推荐机位（35 mm，输出 2:1 hero / 16:9 orbit）

| 院 | 方位 az | 仰角 | Hero 半径 | Orbit 半径 | 说明 |
|---|---:|---:|---:|---:|---|
| 下院 | +50.7° | 25° | 2850–3000 | 3000 | 沿用已批准样张；体育场在画面左侧，长条校园从左下到右上 |
| 中院 | -69.5° | 30° | 1900 | 2000 | 与固定预览同侧；圆形建筑群居中，体量集中；可用 ±10° 试一帧 |
| 上院 | -69.5° | 30° | 2400 | 2450 | 与固定预览同侧；高层群 + 坡地/湖体层次；可用 ±10° 试一帧 |

示例坐标（center 为 bbox 中心，z 取中心高度；可直接作为起点）：

- 下院 orbit（已批准）：`pos (1234.431, 3331.103, 1458.923)`, `target (-665.0, 1009.0, 60.0)`。
  该机位的 elev 用 target z=60 计为 25.0°；radius 3000。
- 中院 hero：`target (1274.4, 6.8, 46.9)`, az -69.5°, elev 30°, radius 1900 →
  `pos ≈ (1940.1, -1772.4, 1144.0)`。orbit：radius 2000, elev 28° → `pos ≈ (1974.8, -1866.6, 1110.4)`。
- 上院 hero：`target (358.9, -809.9, 60.6)`, az -69.5°, elev 30°, radius 2400 →
  `pos ≈ (1199.3, -3057.9, 1446.2)`。orbit：radius 2450, elev 28° → `pos ≈ (1216.9, -3104.9, 1363.3)`。

### 4.3 构图与一致性

- **hero 图版**：三院统一使用 `lens 35 mm`、2:1、模型尽量填满 76–81% 画面宽，主体中心约 (58%, 60%)，
  左上标题区保持背景；左下/右下角保留 60–100 px 安全边距。三张 hero 的模型视觉重量要接近，
  不要一院巨大一院很小。
- **orbit**：`center = bbox center`，正圆 360°、水平环绕、相机高度恒定；`frames=240`、`fps=24`、
  10 s、1600×900；起点方位 = 该院 hero 方位，这样 poster/首帧与 hero 同方向。若中院/上院 360° 某侧
  出现遮挡或不好看，可以统一调整所有三院的方位角，但三院保持同一策略，且不要让模型出画。
- **避免裁切**：一周 360° 内模型任何一侧都不可切边；横向留 8–12% 余量，垂直留 10–15%。
  相机 `clip_start` 设小、`clip_end` 设足够大（sample 用 1 / 20000）。
- **隐藏规则**：只用 LOD0；隐藏全部 LOD1/LOD2 与 EXC。白模 hero/orbit 可沿用样张隐藏 VEG/PROP 小构件；
  full-set 彩色视图必须包含 BLD+RD+VEG+PROP+TER 的全部可见 LOD0。
- **命名与记录**：相机只临时创建，不保存进主 `.blend`；把最终参数记入 art 任务日志
  （便于 QA 复现）。渲染使用 Workbench + transparent film；hero/orbit 按样张做 alpha 合成，
  `clay_studio` + 单一浅灰，AA 尽量 8（上采样/时间允许时）。不使用其他 3D 工具。

---

## 5. 封面构图（`media/cover.png`）

规格：≥3600×1600，建议 3600×1600（2.25:1）；深色底沿用 §2 渐变 + 辉光 + 颗粒。
必须包含三院，标题清楚、边距干净。

**首选方案：左侧文字 + 右侧三院透明渲染层叠（cascade）**

- 左边距 150 px，标题块占 x≈150–1500：
  - kicker `CUHK-SZ · CAMPUS 3D FULLSET ATLAS`（30 px，teal，tracking 4）；
  - 中文主标题 `三院成册`（Noto Serif CJK Bold，约 210 px，text 色）；
  - Latin `Fullset Atlas`（Space Grotesk Bold，约 100 px，text 色），放在中文下/右侧；
  - 命题行 `三院全量优化 + Atlas`（约 46 px，text-soft）；
  - 数据行（真实数字）：`11,892 基础资产 / 5,315 新增 LOD1 / 624 新增 LOD2`；
  - 底部来源：`CUHK-SZ 校园 3D 资产 · Blender 4.0.2 Workbench · 2026`（dim，24 px）。
- 右侧 x≈1700–3450：
  - 三院白色/透明模型沿对角线层叠：**上院在后（右上、较小）→ 中院居中 → 下院在前（左下/最大）**；
  - 每院左上角一个小标签：青绿短线 + `03 · 上院 Upper Campus`（Space Grotesk Medium + 中文，
    14–18 px；叠在模型上时用深色小底板/投影，但不要挡住主要体量）；
  - 层叠处加 2–4 px 深色留边 + 柔和投影，避免互相“融化”；背景辉光放在模型束后面；
  - 全部用 clean render（无标题）；不要在封面里再塞 hero 的整张标题。
- 安全：标题区完全不要被模型侵犯；右侧最外层模型距右缘 ≥150 px；所有文字在 720 px 宽缩略图下仍可读。
- 封面烘焙标题（`三院成册` / `Fullset Atlas`）是页面 opener 右侧图版的主要内容，**页面不再叠一遍**。

**备选方案（透明渲染拿不到时）**：三张 clean 2:1 静止图做成带细边框的层叠/三联图版，左列标题不变；
每张图左上保留小标签；不要生成三张完全相同的卡片。

**不要**：把三个 logo/徽章堆上去、放页脚版权长文进封面、用高饱和渐变色、把标题放在模型正上方。
**最终数字**：封面 stats 行必须与页面/报告一致；本设计包 mock 里的数字是示意。

---

## 6. 环绕视频 overlay 设计

- 编码：1600×900，24 fps，10.000 s，240 帧，H.264 / yuv420p / faststart，CRF 16–18；无声。
  循环首尾无缝（frame 240 = frame 0）。最终用 ffprobe 复核（不是设计包的断言）。
- 视觉：模型 LOD0 白色 clay，背景/辉光/颗粒同 §2；标题 overlay 按 §3.2 的 orbit 坐标逐帧合成，
  **不要**把文字放进 3D 渲染或改变透视。
- 标题区上左，模型不要进入；如果模型某些帧经过标题区，降低仰角或加大半径，别用重底板盖。
- 不额外加进度条、HUD、角标、秒表；保持已批准 sample 的克制。右下固定：
  `CUHK-SZ CAMPUS 3D ASSETS / FULLSET`。左下不加长来源（会在 10 s 里持续干扰）。
- poster 建议取首帧（与 hero 同方位）或最稳的一帧，仍带 overlay；页面用它做 `<video poster>`。
- 页面说明需诚实：可沿用样张隐藏 VEG/PROP 的白模做法（若采用，在页面图注写明），
  完整资产集合由 full-set 彩色视图展示。

---

## 7. 页面叙事与结构

单页离线，页面文案中文；技术术语（LOD0/1/2、Blender）保留。推荐顺序：

1. **Opener（顶部）**
   - 左：kicker + 页面大标题 `三院全量优化 + Atlas` + 一句命题 lead（必须出现完整短语）+ 两个按钮。
   - 右：4 格数字账本（基础资产 / 新增 LOD1 / 新增 LOD2 / LOD1 三角面覆盖）。
   - 完整宽度的 **组合封面图版**（`media/cover.png`），带图版说明。图片已含标题，页面不再叠重复标题。
   - 顶部导航固定在页面上（总览 / 下院 / 中院 / 上院 / 成果 / 文件），移动端折叠。
2. **原则带**：全量分诊 / 只加不减 / 共享优先。三列编号，细线分隔；不加卡片盒子的层层嵌套。
   - 全量分诊：11,892 件基础资产逐一有 LOD 标记或跳过理由。
   - 只加不减：LOD0 与旧 LOD1/LOD2 原样；新变体是额外隐藏对象，不替换旧数据。
   - 共享优先：共享网格只减面一次，LOD 对象共享结果网格；对象级属性保留。
3. **三院章节（下院 → 中院 → 上院，相同模板）**
   - 章节头：巨大索引 `01/02/03` + kicker + `中文 + Latin` 标题 + 一句中文导语。
   - Hero 图版（可点开大图）。
   - 4 格数字账本：基础资产 / 新增 LOD1 / 新增 LOD2 / LOD1 覆盖（含基线已有数量的副标）。
   - 两列媒体：左 10 s 360° 环绕（poster + 播放按钮 + 原生 controls），右 full-set 彩色视图（含图例）。
   - 图注必须说明：LOD0 渲染、hide 了哪些类别、EXC 与 LOD 隐藏、是否隐藏 VEG/PROP（白模）。
   - 可选：LOD 阶梯 proof 图（只有真实媒体到位时才加入）。
4. **优化账本**
   - 数字过渡条：基线对象 12,021 → 全量对象 17,960（+5,939 变体；最终用实际数字）。
   - 表 A：每院 LOD0 资产 / ≥64 / LOD1 基线→全量 / ≥10,000 / LOD2 基线→全量 / 全量对象 / LOD1 覆盖。
   - 表 B：每院全量文件字节数（Full .blend / manifest-full.csv / stats-full.json / lod-report-full.json）。
   - “covered（已覆盖）”定义 callout + “不是性能承诺”警告 callout。
   - 技术口径 `<details>`：阈值、比例序列、硬校验、共享网格、失败项与重开验证。
   - 失败项如实展示（数字来自报告；不许四舍五入成 0）。
5. **文件账本**
   - 三院文件组：Full `.blend`、manifest-full、stats-full、lod-report-full 直接下载链接。
   - 共享文档：README.md / REPORT.md（若最终有 QA 报告的本地相对链接，可在此加）。
   - 媒体文件：cover、三院 hero、orbit mp4、poster、full-set 图，每个都是真实本地相对链接。
6. **如实限制**
   - 64 三角面门槛及更小资产的显式跳过理由；EXC 保留原跳过原因。
   - 未做贴图降采样/材质合并/体积压缩；未做运行时 benchmark，不声称提速。
   - LOD1/LOD2 是额外隐藏变体，文件对象更多、体积可能更大；covered 是三角面口径。
   - 基线交付物未改动；LOD0 未改；楼名未写回。
   - 若某变体未通过硬校验：不计入“新增/全量”，原因在 lod-report-full.json。
   - 白模 hero/orbit 可隐藏 VEG/PROP；彩色 full-set 展示完整可见集合。个别空间/类别限制如实写。
7. **Footer**：生成日期、来源与许可（上游 CC BY 4.0）、Blender 4.0.2、本页离线、
   `?selftest=1` 自检说明、回到封面。

页面已内嵌所有 CSS/JS（最终交付建议单文件）；不允许远程字体/图片/CSS/脚本。图片相对路径。
`deliverables/fullset/index.html?selftest=1` 必须在通过时把 `<title>` 设为精确的
`FULLSET_SELFTEST_PASS`，失败为 `..._FAIL`；检查本地资源、无外部资源、无破图，结果写入
隐藏的 `<pre id="selftest-result">` 并 `console.log`。

### 7.1 组件与数据契约

- 页面使用 `atlas.css` 中的 token/组件；`atlas.js` 负责导航、滚动 spy、reveal、视频播放覆盖层、
  lightbox、滚动进度、`?selftest=1`。JS 渐进增强：无 JS 时内容可读、视频原生 controls 可用。
- `shell.html` 是带 `{{token}}` 的完整语义骨架；`mock_data.json` 提供样张数据；
  `build_mockup.py` 生成 `mockup.html`（替换 token、**内联 CSS/JS 为单文件**、占位媒体、
  明显 design-mock 条）；最终页面的单文件内联方式与此一致。
- 最终页面必须把 `{{...}}` 全部替换成实际值；只有实际 `stats/report` 证明的数字才能进页面。
- **媒体文件名契约**（建议，与 visuals/page 对齐；如最终不同，以实际文件为准并统改页面）：
  - `media/cover.png`
  - `media/{lower,middle,upper}-hero.png`（带标题；可选 `-hero-clean.png`）
  - `media/{lower,middle,upper}-orbit.mp4`
  - `media/{lower,middle,upper}-orbit-poster.png`
  - `media/{lower,middle,upper}-fullset.png`
  - 可选 `media/{lower,middle,upper}-lod-ladder.png`
  - Full files：`{lower,middle,upper}/{Lower,Middle,Upper}_Campus_Full.blend`、
    `manifest-full.csv`、`stats-full.json`、`lod-report-full.json`
- 页面对交付物的每个主要链接都应是本地相对链接（含图片和视频）；无 JS 也能用。

### 7.2 可访问性与交互

- 语义 `<header>/<main>/<section>/<figure>/<figcaption>`；每张图中文 alt；视频带参数说明；
  heading 顺序不跳级；链接有可见 focus；颜色对比 ≥ 4.5:1（正文）；dark UI 以 `#EEF3F8` on `#080F19` 为主。
- 移动端：≤ 960 px 两列媒体叠成一列、表格横向滚动；≤ 860 px 导航折叠为按钮；
  ≤ 560 px 数字账本两列/单列自适应。点击目标 ≥ 40 px。
- 动效：只在进入视区时轻度上移/淡入（12–16 px，0.6–0.7 s）；`prefers-reduced-motion` 下全部关闭；
  no autoplay（用户点击播放）；不自动播放声音。
- 图片加载：首屏 cover/hero eager；其余 lazy。用宽高/比例避免 CLS。
- 外链：没有。锚点切换保持页面内；页面内大图用原生 `<dialog>` lightbox。

---

## 8. 交付与验收（设计包自身）

- 产物：`STYLE.md`、`atlas.css`、`atlas.js`、`shell.html`、`README.md`、`mock_data.json`、
  `media/` 占位媒体、`mockup.html`、`screenshots/`。
- 设计包只验证版式与交互：headless Chrome 打开 `mockup.html?selftest=1`，确认标题为
  `FULLSET_SELFTEST_PASS`、结果 JSON 无破图/无外部资源；保存桌面与移动端截图。
  **这不是对整个交付的 QA**，最终页面/媒体仍由 page/QA 任务复核。
  `verify_mockup.mjs` 在截图扫描时临时关闭 CSS 平滑滚动（否则 reveal 不触发、整页截图为空），
  并检查 34/34 个 reveal 触达、移动端 `#lower` 定位；最近一次样张自检为 PASS、0 外链、0 破图。
- 任何最终页面在发布前必须：替换全部 token、用真实媒体实际尺寸、核对每张图的隐藏策略说明、
  核对所有链接、运行 `?selftest=1`、检查无网络请求（DevTools/Network 或静态扫描）。
- 不修改基线交付物、`source/`、其他任务目录；本任务只写 `work/fullset/design/**`。
