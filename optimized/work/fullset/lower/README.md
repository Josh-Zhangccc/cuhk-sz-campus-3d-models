# fullset/1.0 Lower Campus LOD build (reusable for middle/upper)

本目录是 fullset 政策的 LOD 构建工作区，所有用户可见说明用中文；脚本与报告字段沿用英文技术键名。

## 文件

| 文件 | 作用 |
|---|---|
| `fullset_lod_common.py` | 共享策略/计量函数（在 Blender 4.0.2 内使用，只读探测） |
| `build_fullset_lods.py` | 从基线 `.blend` 新建缺失的 LOD1/LOD2，写入 `staging/`（不原地保存） |
| `validate_fullset_lods.py` | 在全新 Blender 进程中重开文件，用构建前快照证明全部不变量 |
| `assemble_fullset_reports.py` | 纯 Python：汇总 `manifest-full.csv`、`stats-full.json`、`lod-report-full.json` |
| `run_fullset_lower.sh` | 编排：构建 → 校验 staging → 原子复制 → 校验交付文件 → 汇总报告 → 基线 sha256 复核 |
| `base-snapshot.json` | 构建前对象/网格/场景快照（校验用） |
| `build-records.json` | 每个共享网格组/每个 ratio 的完整尝试记录 |
| `validation-report.json` | 交付文件的最终校验报告 |
| `assembly-report.json` | manifest 与报告一致性检查 |
| `logs/` | 各步骤 stdout/stderr 日志 |

## 运行

```bash
cd <project root>
bash work/fullset/lower/run_fullset_lower.sh
```

脚本用 `flock /tmp/cuhksz-campus3d-blender.lock` 并等待 `pgrep -x blender` 为空后才启动 Blender，
确保全机同一时间只有一个 Blender。**中院/上院的 LOD 构建、视觉渲染等所有 Blender 任务都应使用同一把锁。**

复用方法：把本目录四个脚本复制到 `work/fullset/middle/` 或 `work/fullset/upper/`，将
`--campus lower` 改为 `middle`/`upper`，并把 `run_fullset_lower.sh` 中的 `CAMPUS`/`CODE`/
`BASE_REL`/`OUT_NAME` 等改成对应校区即可。期望计数在 `fullset_lod_common.CAMPUS_CONFIGS`
（以及 `assemble_fullset_reports.CAMPUS_CONFIGS`）中，与 `work/fullset/SPEC.md §3.1` 一致；
若实际场景与基线 manifest 或这些期望值不一致，构建会直接报错退出，不会“静默修正”输入。

## 策略（SPEC §3）

- LOD1 目标：非 EXC 且计数三角面 ≥64 的 LOD0；LOD2 目标：非 EXC 且 ≥10,000，均由 LOD0 直接减面。
- LOD1 ratios `[0.50, 0.40, 0.30, 0.25, 0.55, 0.60]`，LOD2 `[0.25, 0.20, 0.15, 0.10]`，取首个全部通过的。
- 共享网格：同一 LOD0 网格数据块只减面一次，多个 LOD 对象共享结果网格；有对象级材质覆盖时拆成独立组。
- 硬约束：非空；三角比 LOD1 ≤0.60 / LOD2 ≤0.25；包围盒漂移 ≤5%；材质槽/UV 不变；法线有限；退化面不增；矩阵不变。
- LOD 对象命名 `<asset_id>_LOD<n>`，同集合，视口+渲染隐藏；保留 `asset_id/category/zone_id/source_*` 等属性。
- 已有 40 个 LOD1、3 个 LOD2 保持原样；LOD0 只允许改 `is_lod_target` / `lod_skip_reason` 两个分诊字段。
