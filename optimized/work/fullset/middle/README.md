# Middle Campus fullset/1.0 LOD 构建（中院）

本目录是 **中院** 全量 LOD（fullset/1.0）的工作区与验证记录。用户可见说明用中文；脚本与
报告字段沿用英文技术键名。本任务只写入 `work/fullset/middle/` 与
`deliverables/fullset/middle/`，未修改基线交付物、source/、下院/上院或根文档。

最终成功运行：**2026-12-23 02:39–02:54**（构建 + 校验 + 发布 + 报告汇总）；随后 02:55–02:56
补充报告限制说明并重跑独立检查。首次构建 02:18–02:28 因标准减面下 LOD1 覆盖率仅 98.5409%
未达标，日志保留在 `logs/run-build-ok-pathbug-failed.log` 与
`logs/run-first-build-resume-insufficient-coverage.log`；修正后完整重跑（含本 README 所述的
包围盒保护重试）得到最终交付物。全机同一时间只运行一个 Blender（`run_fullset_middle.sh`
使用 `/tmp/cuhksz-campus3d-blender.lock` + `pgrep -x blender` 等待）。

## 结果（实际文件/实际场景）

| 项目 | 数值 |
|---|---:|
| LOD0 对象 | 2,924（EXC 7 个，`_Excluded` 集合保持隐藏） |
| 非 EXC LOD0 计数三角面 | 10,575,278 |
| LOD1 目标（≥64 三角面） | 1,001 |
| 既有 LOD1（原样保留） | 40 |
| 新增 LOD1 | **954**（预期 961；失败 7） |
| LOD1 对象合计 | 994 |
| LOD2 目标（≥10,000 三角面） | 113 |
| 既有 LOD2（原样保留） | 3 |
| 新增 LOD2 | **102**（预期 110；失败 8） |
| LOD2 对象合计 | 105 |
| 最终网格对象 | **4,023**（预期 4,038；少 7 个 LOD1 + 8 个 LOD2） |
| LOD1 计数三角面覆盖率 | **99.7930%**（10,553,384 / 10,575,278，≥99.0% 达标） |
| LOD1 目标覆盖率 | 99.9616% |
| LOD2 目标覆盖率 | 88.2162%（8 个失败目标未生成 LOD2，见下） |
| 新增 LOD1 计数三角面 | 1,557,192 |
| 新增 LOD2 计数三角面 | 1,651,203 |
| 新增 LOD1 唯一网格 / 共享 | 952 个唯一网格；2 个共享组（4 个对象，节省 2 次减面） |
| 新增 LOD2 唯一网格 / 共享 | 102 个唯一网格；0 个共享组 |
| 包围盒最大漂移（新 LOD 中） | 4.7357%（<5% 硬上限；中院失败对象主要卡在此） |
| LOD0 分诊字段变更 | 2,877 个对象（仅 `is_lod_target`/`lod_skip_reason`；几何/材质/变换未动） |
| <64 三角面显式跳过 | 1,916 个 LOD0 资产（`below_fullset_lod1_min_triangles_64`） |

分诊去向：`lod1_target_with_lod1` 994、`below_fullset_lod1_min_triangles_64` 1,916、
`lod1_target_without_lod1` 7、`exc_kept` 7（合计 2,924）。

### 未生成的目标（诚实记录）

- **LOD1 失败 7 个**（各失败原因取自 build-records 的全部比例/保护重试尝试）：
  - `tri_cap`（所有比例下三角面仍高于 0.60 上限）：`MC_BLD_000184`（585→565）、
    `MC_BLD_000299`（923→899）、`MC_TER_000147`（111→103）。
  - `bbox_drift`（所有比例/保护方案下包围盒漂移仍 >5%）：`MC_BLD_000415`、
    `MC_BLD_000437`、`MC_BLD_000497`、`MC_PROP_000025`。
- **LOD2 失败 8 个**（全部为 `bbox_drift`；这些对象仍保留 LOD0 与已生成的 LOD1）：
  `MC_BLD_000559`、`MC_BLD_000567`、`MC_BLD_000892`、`MC_BLD_000893`、
  `MC_BLD_000927`、`MC_BLD_000928`、`MC_TER_000059`、`MC_TER_000093`。
- LOD2 失败目标**未**做带保护的条带重试（见下）；这 8 个目标在 `lod-report-full.json`
  与 `stats-full.json` 的 `failures` 中逐项列出。

### LOD1 包围盒保护重试（本地构建适配，已记录为 deviation）

第一次构建（标准比例）只得到 944 个新 LOD1，覆盖率 98.5409%，低于 99.0% 硬指标；
17 个 LOD1 失败中 `MC_TER_000093`（106,533 三角面）与 `MC_BLD_000893`（22,076 三角面）
权重最大。因此在 `build_fullset_lods.py` 中加入了受限的**包围盒保护重试**：

- 仅对 **唯一网格（group_size=1）的 LOD1 目标**，在标准比例 `[0.50, 0.40, 0.30, 0.25, 0.55, 0.60]`
  全部失败后，按固定顺序重试同一 **Decimate COLLAPSE** 修改器；
- 使用修改器自带的 `vertex_group` 加权（`invert_vertex_group=True`、`vertex_group_factor=1.0`）
  保护世界包围盒极端 5%/10% 条带（单轴 x/y/z 与双轴组合，按固定顺序）；
- 比例顺序、≤0.60 上限、min(64) 门槛与**全部硬检查**（三角比、包围盒、法线、UV、材质、
  矩阵、集合、命名、重复对象等）完全不变；只有全部通过才接受；
- 最终 10 个对象由此通过（含两个重权重对象）：
  `MC_BLD_000186`(z,0.1,r0.5)、`MC_BLD_000192`(x,0.1,r0.5)、`MC_BLD_000403`(z,0.1,r0.3)、
  `MC_BLD_000432`(y,0.1,r0.5)、`MC_BLD_000438`(z,0.1,r0.5)、`MC_BLD_000537`(x,0.1,r0.5)、
  `MC_BLD_000862`(x,0.1,r0.5)、`MC_BLD_000893`(x,0.1,r0.5)、`MC_TER_000093`(y,0.1,r0.5)、
  `MC_TER_000103`(y,0.1,r0.5)。LOD2 未使用该重试。
- 该适配**不属于**下院脚本的原始行为，已写入 `stats-full.json` 的 `protected_bbox_retry`、
  `lod-report-full.json` 的 `policy.bbox_protection_retry` / `deviations` 与
  `work/fullset/middle/build-records.json`（每组的尝试与保护方案）。

### 共享网格

中院的重资产以唯一建筑为主，确实没有下院灯柱/上院树木那样的大规模实例组；仍然实现了
共享网格感知：按 LOD0 网格数据块分组、每组只减面一次、LOD 对象共享结果网格，对象级
材质覆盖会拆组。实际 LOD1 有 2 个共享组（`Cylinder`、`Cylinder.001`，各 2 个对象），
节省 2 次减面；LOD2 没有共享组。数字见 `stats-full.json` 的 `full.shared_mesh`。

## 交付文件

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `deliverables/fullset/middle/Middle_Campus_Full.blend` | 3,378,910,640 | `b682f7a36ca81dd5ea324dac28d75915aad119b09067ca888d60b3440cab79a1` |
| `deliverables/fullset/middle/manifest-full.csv` | 1,346,758 | `ce5ca7675f63bdc8bf3bdf12b5fad66349d1abd3df7aff8496de6da33ff9a661` |
| `deliverables/fullset/middle/stats-full.json` | 19,336 | `73cfd62b0b9232df3b376d9f68223dc000e73dc9a4a6327a0c5296cda9708301` |
| `deliverables/fullset/middle/lod-report-full.json` | 16,796 | `17e80ede1d73c67bbb95f3303af3d385a70e814fb03d9daf1b5c481221e1da56` |

`manifest-full.csv` 共 4,023 行：LOD0 2,924、LOD1 994、LOD2 105；每个 LOD0 资产恰好一行，
既有 LOD1/LOD2 行保持原值，新增行写明比例、共享网格、`ratio_parameter`、隐藏状态等。
旧 `Asset_Library.blend` 未复制；全量变体在 `Middle_Campus_Full.blend` 内。

## 校验与证据

1. **管线校验（全新 Blender 重开）**：`validate_fullset_lods.py` 对交付文件 41/41 通过
   （`work/fullset/middle/validation-report.json`），`all_checks_ok=true`。
   - 基线对象/网格/材质/图片/集合/场景壳全部不变（LOD0 仅允许两分诊字段变化）；
   - 既有 40 LOD1 + 3 LOD2 原样保留；新 LOD 名称/属性/隐藏/同集合/材质槽/UV/法线/
     包围盒/矩阵/三角比全部通过；无临时对象/孤立网格。
   - 报告汇总一致性 27/27 通过（`work/fullset/middle/assembly-report.json`）。
2. **独立 Blender 校验**（独立编写的 `independent_validate.py`，不复用管线检查代码，
   42/42 通过，`work/fullset/middle/independent-validation.json`）：
   从场景重新计算 954 新 LOD1、102 新 LOD2、LOD1 覆盖率 99.792970%、
   原有对象/网格哈希逐一比对基线快照（`base-snapshot.json`）。
3. **独立文件一致性校验**（纯 Python `independent_assemble_check.py`，44/44 通过，
   `work/fullset/middle/independent-consistency.json`）：复核 7 个基线文件 SHA-256、
   交付文件字节/SHA-256、manifest 行/分诊/覆盖率、stats/report/图表数字与独立场景数字。
4. **基线复核**：`work/fullset/baseline.sha256` 7/7 OK（下院/中院/上院 blend + manifest 与
   `campus-standard/results.html` 均未变）。

复跑命令（项目根）：

```bash
bash work/fullset/middle/run_fullset_middle.sh
```

## 本目录文件

| 文件 | 作用 |
|---|---|
| `fullset_lod_common.py` | 共享策略/计量函数（Blender 4.0.2 内只读探测） |
| `build_fullset_lods.py` | 从基线 `.blend` 生成缺失 LOD1/LOD2（含 LOD1 包围盒保护重试）并写 staging |
| `validate_fullset_lods.py` | 全新 Blender 进程重开文件，按 build-records 与基线快照证明不变量 |
| `assemble_fullset_reports.py` | 纯 Python：生成 manifest-full、stats-full、lod-report-full 并做一致性检查 |
| `run_fullset_middle.sh` | 构建 → 校验 staging → 原子发布 → 校验交付 → 汇总 → 基线复核 |
| `independent_validate.py` | 独立 Blender 重开校验（42 项） |
| `independent_assemble_check.py` | 独立文件/报告一致性校验（44 项） |
| `base-snapshot.json` | 构建前对象/网格/场景快照（校验用） |
| `build-records.json` | 每个共享网格组、每个比例/保护方案的完整尝试记录 |
| `validation-report.json` / `staging/validation-staging.json` | 交付/暂存校验报告 |
| `assembly-report.json` | 报告汇总的一致性检查 |
| `independent-validation.json` / `independent-consistency.json` | 独立校验结果 |
| `probe-*.py` / `probe-*.json` / `logs/probe-*` | 失败原因与包围盒保护方案的探查脚本/日志 |
| `test_fallback_subset.py` | 保护重试的 4 对象小样本测试 |
| `logs/` | 最终运行与各次尝试的 stdout/stderr；`run-build-ok-pathbug-failed.log` 与 `run-first-build-resume-insufficient-coverage.log` 保留早期失败证据 |

### 本地脚本修正记录

1. **运行脚本暂存文件路径错误（原复制自下院的 bug）**：`run_fullset_middle.sh` 第 2 步原指向
   `$WORK/staging/Middle_Campus.staging.blend`，实际构建输出为 `Middle_Campus_Full.staging.blend`。
   已改为 `$STAGING`，并加 `SKIP_BUILD=1` 以便修正后从校验继续；最终完整重跑不再使用该开关。
2. **`build_fullset_lods.py` 的 `attempt_id`** 由下院残留值改为本任务
   `att-7800549a-448a-497a-b3b5-a3904e61f35e`（写入 build-records）。
3. **LOD1 包围盒保护重试**（见上）与报告/限制说明的相应字段。

## 限制（与报告一致）

- LOD1 门槛 64 个计数三角面；低于门槛的 1,916 个资产保留 LOD0，不生成 LOD1，原因逐项写入
  manifest。未做贴图降采样、材质合并，未修改 LOD0 几何/变换，未把名称写回 `.blend`。
- LOD1/LOD2 是额外隐藏对象；**没有运行时基准或加速比声明**（覆盖率只描述几何层级覆盖）。
- 7 个 LOD1 与 8 个 LOD2 目标失败（三角比上限或包围盒漂移），保留 LOD0；LOD2 失败目标
  保留已生成的 LOD1。LOD2 未做保护条带重试。
- 带保护重试只用于 LOD1，是为满足 99% 覆盖率硬指标而做的本地策略适配，已在报告显式披露，
  不是下院/上院脚本的默认行为，也不改变任何硬验收阈值。
