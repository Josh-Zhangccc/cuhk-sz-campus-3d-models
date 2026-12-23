# Upper Campus fullset/1.0 LOD 构建（上院）

本目录是**上院**全量 LOD（fullset/1.0）的工作区与验证记录。用户可见说明用中文；脚本与报告
字段沿用英文技术键名。本任务只写入 `work/fullset/upper/` 与 `deliverables/fullset/upper/`，
未修改基线交付物、`source/`、下院/中院、根文档或任何基线 `.blend`/manifest。

最终成功运行：**2026-12-23 02:58–03:21**（构建 1,192.74 s，其中 LOD1 1,044 s、LOD2 149 s，
校验、原子发布与报告汇总）；**03:29–03:31** 完成独立 Blender 重开校验与独立文件一致性校验。
全流程同一时间只运行一个 Blender（runner 使用 `/tmp/cuhksz-campus3d-blender.lock` + `pgrep -x blender`；
独立校验也使用同一把锁）。

首次启动于 02:57 的标准比例构建在早期（约 1 分钟、尚未保存）被主动停止，以便先移植中院已验收的
LOD1 包围盒保护重试，随后完整重跑；本 README 的全部数字来自这次完整运行。

## 结果（实际文件/实际场景）

| 项目 | 数值 |
|---|---:|
| LOD0 对象 | 3,343（EXC 15 个，`_Excluded` 集合保持隐藏） |
| 非 EXC LOD0 计数三角面 | 59,799,301 |
| LOD0 唯一网格三角面（去重） | 11,551,085（LOD0 唯一网格 3,080 个；网格数据块 3,123 个） |
| LOD1 目标（≥64 三角面） | 1,787 |
| 既有 LOD1（原样保留） | 40 |
| 新增 LOD1 | **1,743**（预期 1,747；失败 4） |
| LOD1 对象合计 | 1,783 |
| LOD2 目标（≥10,000 三角面） | 208 |
| 既有 LOD2（原样保留） | 3 |
| 新增 LOD2 | **205**（预期 205；失败 0） |
| LOD2 对象合计 | 208 |
| 最终网格对象 | **5,334**（预期 5,338；少 4 个 LOD1） |
| LOD1 计数三角面覆盖率 | **99.939957%**（59,763,396 / 59,799,301，≥99.0% 达标） |
| LOD1 目标覆盖率 | 99.9974%（59,763,396 / 59,764,972） |
| LOD2 目标覆盖率 | 100.0000%（58,440,330 / 58,440,330） |
| 新增 LOD1 计数三角面 | 28,738,699（唯一网格 4,614,309） |
| 新增 LOD2 计数三角面 | 14,496,801（唯一网格 2,439,281） |
| 替换后三角比（计数，新增/目标） | LOD1 0.49995573；LOD2 0.24999809 |
| LOD1 比例分布（按新建对象） | 0.50×1,724、0.40×6、0.30×5、0.25×2、0.55×2、0.60×4 |
| LOD2 比例分布（按新建对象） | 0.25×205 |
| 新 LOD 最大包围盒漂移 | 4.7620%（<5% 硬上限） |
| 分诊字段变更的 LOD0 | 3,288 个（只改 `is_lod_target`/`lod_skip_reason`） |
| <64 三角面显式跳过 | 1,541 个 LOD0 资产（`below_fullset_lod1_min_triangles_64`） |
| 最终网格数据块 | 4,777（基线 3,123 + 新 LOD1 1,571 + 新 LOD2 83） |

分诊去向：`lod1_target_with_lod1` 1,783、`below_fullset_lod1_min_triangles_64` 1,541、
`lod1_target_without_lod1` 4、`exc_kept` 15（合计 3,343）。

### 共享实例（上院重点）

上院重资产集中在树木、枝叶与大型道具。构建按 LOD0 网格数据块分组，**每组只减面一次**，同一组的
LOD 对象共享结果网格；对象级材质覆盖会拆组（检查这 5 个重组的 LOD0 材质槽均为 `DATA` 链接，未触发拆组）。
`build-records.json` 记录：LOD1 1,747 个目标 → 1,575 个减面组（共享节省 172 次）；LOD2 205 个目标 →
83 个组（共享节省 122 次）。

| LOD0 共享网格 | 类别 | 实例数 | LOD1 三角面 | LOD1 比例 | LOD2 三角面 | LOD2 比例 |
|---|---|---:|---:|---:|---:|---:|
| `Cube.004`（大型道具） | PROP | 57 | 15,358 → 7,679 | 0.50 | 3,838 | 0.25 |
| `tree`（树） | VEG | 27 | 205,568 → 102,784 | 0.50 | 51,392 | 0.25 |
| `leaves.002`（枝叶） | VEG | 25 | 425,560 → 212,780 | 0.50 | 106,390 | 0.25 |
| `tmpneu1npv_.obj`（大型道具） | PROP | 13 | 1,985,712 → 992,856 | 0.50 | 496,428 | 0.25 |
| `tmpyjzl7fga.obj`（大型道具） | PROP | 5 | 1,995,904 → 997,952 | 0.50 | 498,976 | 0.25 |

实测共享汇总（全新 Blender 重开统计）：LOD1 新对象 1,743 个、唯一网格 1,571 个、共享组 26 个、
共享实例 198 个、节省 172 次减面、最大组 57；LOD2 新对象 205 个、唯一网格 83 个、共享组 5 个、
共享实例 127 个、节省 122 次、最大组 57。**仅上述 5 个重共享组就节省 244 次减面**（每级 122 次）。
独立校验逐个重查这 5 组 × 2 级：57/27/25/13/5 个实例各自只对应**1 个** LOD 网格，
对象属性、父 LOD0 链接、隐藏状态、同集合与三角面上限全部通过。

### 组装（LOD2 从 LOD0 生成）

- LOD1 与 LOD2 均直接从 LOD0 复制后用 `Decimate`（`COLLAPSE`）减面；LOD2 不是对 LOD1 再减面。
- 比例与硬检查遵循 SPEC §3.2：LOD1 依次尝试 `[0.50, 0.40, 0.30, 0.25, 0.55, 0.60]`，
  LOD2 依次尝试 `[0.25, 0.20, 0.15, 0.10]`；LOD1 必须 ≤0.60、LOD2 必须 ≤0.25；包围盒尺寸/边缘漂移
  ≤5%；材质槽/UV/法线/矩阵/集合/命名/隐藏与“非空”检查全部在 `validate_fullset_lods.py` 中复验。
- 新 LOD 对象名为 `<asset_id>_LOD<n>`，与 LOD0 同集合，视口与渲染隐藏，保留 `asset_id`/`category`/
  `zone_id`/`source_*`/`display_name`，`is_lod_target=0`、`lod_skip_reason=""`。
- 既有 40 个 LOD1 与 3 个 LOD2 原样保留（校验逐对象与基线快照比对）；LOD0 只允许两个分诊字段变化。

### LOD1 包围盒保护重试（本地构建适配，已披露）

中院已在 2026-12-23 验收“LOD1 唯一网格包围盒保护重试”；上院按负责人建议移植同一实现。规则：

- 仅对**唯一网格（group_size=1）的 LOD1 目标**，在标准 6 个比例**全部**被硬检查否决后重试；
- 仍用同一 `Decimate COLLAPSE`，用修改器自带 `vertex_group` 加权（`invert_vertex_group=True`、
  `vertex_group_factor=1.0`）保护世界包围盒极端 5%/10% 条带（单轴与双轴，固定顺序），比例顺序不变；
- ≤0.60 三角比上限、≥64 门槛、包围盒/法线/UV/材质/矩阵/集合/命名等**全部硬检查保持不变**；
- **LOD2 不使用**保护重试；每个失败目标记录全部 78 次尝试（6 标准 + 72 保护）。

最终 **24 个 LOD1 对象**通过该重试生成（均为唯一网格）：`UC_BLD_000033`、`UC_BLD_000483`、
`UC_BLD_000596`、`UC_BLD_000599`、`UC_BLD_000750`、`UC_BLD_000754`、`UC_BLD_000761`、
`UC_BLD_000865`、`UC_BLD_000876`、`UC_BLD_000880`、`UC_BLD_001028`、`UC_BLD_001055`、
`UC_BLD_001120`、`UC_BLD_001287`、`UC_BLD_001407`、`UC_BLD_001875`、`UC_BLD_001896`、
`UC_PROP_000207`、`UC_PROP_000209`、`UC_RD_000001`、`UC_TER_000008`、`UC_TER_000112`、
`UC_TER_000234`、`UC_TER_000243`。逐项轴向/条带/比例/保护顶点数见 `lod-report-full.json` 的
`protected_bbox_retry.entries`；全部尝试在 `build-records.json`。共享网格组不参与该重试。

### 未生成的目标（诚实记录）

- **LOD1 失败 4 个**（每个目标均尝试 78 次）：
  - `UC_BLD_000143`（185 三角面，`Mesh668`）— 所有比例/保护方案下 `bbox_drift` 仍超过 5%；
  - `UC_BLD_000470`（72 三角面，`Mesh1536`）— 所有比例/保护方案下 `bbox_drift` 仍超过 5%；
  - `UC_BLD_000558`（424 三角面，`Mesh476`）— 各比例结果均超出 0.60 三角比上限（最后一试 327 > 254.4）；
  - `UC_TER_000052`（895 三角面，`Mesh101`）— 各比例结果均超出 0.60 三角比上限（最后一试 895 > 537）。
- **LOD2 失败 0 个**。
- 4 个失败 LOD1 目标保留 LOD0（低于 64 的 1,541 个资产同样保留 LOD0 并写明原因）；失败逐项列在
  `lod-report-full.json` 与 `stats-full.json`，并在 LOD0 上记 `fullset_lod1_failed:<原因>`。
- 覆盖率 99.939957% ≥99.0% 硬指标；**没有**再对这些失败目标做额外重试。

## 交付文件

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `deliverables/fullset/upper/Upper_Campus_Full.blend` | 3,130,129,996 | `7d7c1360c3304b1fc8d524cea41804f0afb79cbb57cbc3821a4cb4564f53261c` |
| `deliverables/fullset/upper/manifest-full.csv` | 1,739,113 | `94f697d8bf3a405218fb7cdc673ca13b4301542f74f9b9e42ad63b283f58ec49` |
| `deliverables/fullset/upper/stats-full.json` | 21,367 | `0c8c7b49bf7eae99995c5e650a9db5956f6ed33bfd5fe1a60ba3aaaf5fedd90d` |
| `deliverables/fullset/upper/lod-report-full.json` | 34,490 | `901ba4c82f147c93cd380a26efe2f7bf234a309dcb820aa5e54ca45c5dfee876` |

`manifest-full.csv` 共 5,334 行：LOD0 3,343、LOD1 1,783、LOD2 208；每个 LOD0 资产恰好一行；
既有 LOD1/LOD2 行保持原值；新增行写明比例、共享网格、隐藏状态等。`deliverables/fullset/upper/`
仅含这 4 个文件。旧 `Asset_Library.blend` 未复制；全量变体在 `Upper_Campus_Full.blend` 内。
全量 `.blend` 为 3,130,129,996 B；原基线 `Upper_Campus.blend` 未变（基线 SHA-256 复核 7/7 OK）。

## 校验与证据

1. **管线校验（全新 Blender 重开）**：`validate_fullset_lods.py` 对暂存文件与交付文件各 41/41 通过
   （`staging/validation-staging.json`、`validation-report.json`），`all_checks_ok=true`。
   - 基线 3,386 个对象、3,123 个网格数据块、156 张图片、材质、集合与集合树全部与构建前快照一致；
   - LOD0 只允许 `is_lod_target`/`lod_skip_reason` 变化；既有 40 LOD1 + 3 LOD2 逐对象与快照一致；
   - 新 LOD 命名/属性/隐藏/同集合/材质槽/UV/法线/包围盒/矩阵/三角比全部通过；无临时对象、无孤立网格；
   - 共享汇总与覆盖率的场景实测值写入 `validation-report.json`。
2. **报告汇总一致性**：`assembly-report.json` 27/27 通过（manifest 行/分诊/覆盖率、基线 SHA-256、
   stats/report 数字与校验报告一致）。
3. **独立 Blender 重开校验**（独立编写的 `independent_validate.py`，不复用管线检查代码，
   **44/44 通过**，`independent-validation.json`，74.86 s）：从场景重新计算 1,743 个新 LOD1、
   205 个新 LOD2、LOD1 覆盖率 99.939957%、LOD2 目标覆盖率 100%；逐一比对 `base-snapshot.json`
   中原对象的属性/几何哈希；并对 5 个重共享组 × 2 级做上述共享网格证明。
4. **独立文件一致性校验**（纯 Python `independent_assemble_check.py`，**44/44 通过**，
   `independent-consistency.json`）：复核 7 个基线文件 SHA-256、交付文件字节/SHA-256、manifest 行/
   分诊/覆盖率、stats/report 数字与独立场景数字。
5. **基线复核**：按 `work/fullset/baseline.sha256` 7/7 OK（三个校区 `.blend` + manifest 与
   `campus-standard/results.html` 均未变）。

复跑命令（项目根）：

```bash
bash work/fullset/upper/run_fullset_upper.sh
```

独立校验命令（全新 Blender，使用同一把 Blender 锁）：

```bash
/usr/bin/blender -b deliverables/fullset/upper/Upper_Campus_Full.blend \
  --python-exit-code 1 --python work/fullset/upper/independent_validate.py -- \
  --out work/fullset/upper/independent-validation.json \
  --blend deliverables/fullset/upper/Upper_Campus_Full.blend
python3 work/fullset/upper/independent_assemble_check.py
```

## 本目录文件

| 文件 | 作用 |
|---|---|
| `fullset_lod_common.py` | 共享策略/计量函数（Blender 4.0.2 内只读探测） |
| `build_fullset_lods.py` | 从基线 `.blend` 生成缺失 LOD1/LOD2（含 LOD1 包围盒保护重试）并写 staging |
| `validate_fullset_lods.py` | 全新 Blender 进程重开文件，按 build-records 与基线快照证明不变量 |
| `assemble_fullset_reports.py` | 纯 Python：生成 manifest-full、stats-full、lod-report-full 并做一致性检查 |
| `run_fullset_upper.sh` | 构建 → 校验 staging → 原子发布 → 校验交付 → 汇总 → 基线复核 |
| `independent_validate.py` | 独立 Blender 重开校验（44 项，含重共享组证明） |
| `independent_assemble_check.py` | 独立文件/报告一致性校验（44 项） |
| `base-snapshot.json` | 构建前对象/网格/场景快照（校验用） |
| `build-records.json` | 每个共享网格组、每个比例/保护方案的完整尝试记录 |
| `validation-report.json` / `staging/validation-staging.json` | 交付/暂存校验报告 |
| `assembly-report.json` | 报告汇总的一致性检查 |
| `independent-validation.json` / `independent-consistency.json` | 独立校验结果 |
| `LEAD_NOTE.md` / `logs/` | 任务初始说明；构建、校验、发布、独立校验的全部 stdout/stderr |

### 本地脚本修正记录

1. **运行脚本暂存文件路径错误**（从下院复制的旧问题）：`run_fullset_upper.sh` 第 2 步原指向
   `$WORK/staging/Upper_Campus.staging.blend`（构建实际写入 `Upper_Campus_Full.staging.blend`）；
   已改为使用 `$STAGING`。
2. **`build_fullset_lods.py` 的 `attempt_id`** 由下院残留值改为本任务
   `att-2fd68f40-65e9-4ac7-be17-b7ac508a9225`（写入 build-records）。
3. **移植 LOD1 包围盒保护重试**（见上），并同步移植 `assemble_fullset_reports.py` 中对
   `protected_bbox_retry` 的披露（stats/report 的 `protected_bbox_retry` 与限制说明）。
4. **独立校验脚本的两处本地修正**（不改交付物）：把报告侧覆盖率只保留 8 位小数造成的比较误差
   容差由 1e-9 放宽到 1e-8；修正计时变量被逐对象三角面数覆盖导致 `seconds` 记录失真的问题
   （修正后该次独立校验耗时 74.86 s）。

## 限制（与报告一致）

- LOD1 门槛 64 个计数三角面；低于门槛的 1,541 个上院资产保留 LOD0、不生成 LOD1，原因逐项写入
  manifest-full.csv。未做贴图降采样、材质合并，未修改 LOD0 几何/变换，未把名称写回 `.blend`。
- 4 个 LOD1 目标失败（2 个 `bbox_drift`、2 个 `tri_cap`），LOD2 全部成功；失败目标保留 LOD0。
  带保护的包围盒条带重试只用于 LOD1，LOD2 未重试。
- LOD1/LOD2 是额外隐藏对象；**没有运行时基准或加速比声明**。覆盖率只描述几何层级覆盖，
  “替换后三角比”只是 LOD 对象与对应 LOD0 的三角面计数比。
- 保护重试是为满足 99% 覆盖率硬指标而做的本地策略适配，已在中院验收；它不属于下院/上院脚本的
  原始默认行为，也不改变任何硬验收阈值。
- 基线交付物与 `source/` 保持原样（7/7 SHA-256 复核通过）；下院/中院与根文档未修改。
