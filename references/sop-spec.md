# SOP 技术规格（阴极电流三集交付）

## 输入格式自动识别
- 文件类型：`.csv` / `.txt`，可含多文件、多层子目录；自动跳过名称含 `清洗/特征/模型/报告/评估/合并` 等派生文件。
- 编码：`utf-8-sig` → `gb18030` → `gbk` → `latin-1` 依次尝试。
- 分隔符：逗号 / 制表符 / 分号 / 空格自动判断。
- 列识别：时间列匹配 `time/datetime/timestamp/时间/日期/date`；电流列匹配 `current/current_a/电流/value/i/amp/a`。
- 通道键：纯数字文件名按数值补零排序（`1.csv`→`001`），其余按文件名排序。

## 数据 A 集：清洗降噪规则
1. 去空行、去负值（电流 < 0 视为无效）。
2. Hampel 尖峰检测：窗口 11（前后各 5 点），`|x - median| > 0.08 * max(|median|, 1)` 且 `> 5 * 1.4826 * max(MAD, 2)`；标记 `Is_Spike=1`，用相邻非尖峰点线性插值替换。
3. 5 点中心移动平均降噪，输出 `Current_A_Denoised`。
4. 输出每通道 CSV：`Time, Current_A, Current_A_Denoised, Is_Spike`；另有 `合并_清洗后.csv` 与 `清洗报告.txt`。
5. 图：原始单通道/叠加、清洗前后对比、降噪后单通道/叠加、尖峰标记，全部 PNG + `A_图集预览.html`。

## 数据 B 集：特征工程
- 源列：`Current_A_Denoised`；窗口 10 点、步长 1；`x = 0..9`。
- 线性：`y = a0 + a1*x`，`R²₁ = 1 - SSE₁/SST`
- 二次：`y = b0 + b1*x + b2*x²`，`R²₂ = 1 - SSE₂/SST`
- 每条曲线输出 `<通道>_特征.csv`，列：`窗口序号, a0, a1, b0, b1, b2, R2_linear, R2_quad`；另有参数定义/总表/统计摘要。

## 数据 C 集：标签与建模
### 标签口径（自动判定）
- `drop50`（优先）：基于**原始电流**检测骤降事件——前 5 点中位数 >100A 且降幅 >50%，同通道 600s 内合并为同一事件；事件起始前 1~4 窗口标 1。若事件数 <3 或正样本 <10，自动回退 `low100`。
  - 关键：骤降点常被清洗当尖峰抹平，故事件标签必须读原始 CSV，特征仍取清洗降噪结果，两者独立无泄漏。
- `low100`：电流 <100A 视为短路状态；窗口 i 的特征预测窗口 i+1（提前 1 窗口）是否短路。

### 模型与评估
- 候选：L2 逻辑回归（主推）、决策树（16 分箱直方图加速）、规则基线。
- 阈值：在 `FPR ≤ --max-fpr`（默认 0.001）约束下最大化 F1；同时输出全阈值对标与事件级命中。
- 输出：`模型.json`、`模型对比评估.csv`、`阈值对标.csv`、`特征系数.csv`、`误报清单.csv`、`漏报清单.csv`、`预测结果.csv`、`C_建模_说明文档.md`。

## 命令示例
```bash
# 全部三集
python "<SKILL_DIR>/scripts/run.py" --data "C:/path/to/raw" --set all --outdir "C:/path/to/workspace"

# 仅 A / B / C
python "<SKILL_DIR>/scripts/run.py" --data "C:/path/to/raw" --set A
python "<SKILL_DIR>/scripts/run.py" --data "C:/path/to/newB" --set B
python "<SKILL_DIR>/scripts/run.py" --data "C:/path/to/newC" --set C --label drop50 --max-fpr 0.001

# 单独运行 A 集生成的脚本（任意 cwd）
python "<工作区>/数据A集/A_原始画图.py" "<数据目录>"
```

## 故障排查
| 现象 | 处理 |
|---|---|
| `未在 X 发现有效 CSV/TXT 数据文件` | 检查目录路径；文件需含时间列与电流列且有效行数 ≥10 |
| 通道数异常 | 确认目录内没有混入派生 CSV（合并表、特征表、报告表） |
| 时间轴刻度异常 | 检查时间格式是否 `YYYY-MM-DD HH:MM:SS` 或 `HH:MM:SS` |
| 模型退化为全 0 预测 | 正样本过少，改用 `--label low100` 或放宽 `--max-fpr` |
| 采样间隔非 100 秒 | 修改 `sop_core.py` 中 `WIN` 与时间轴换算参数 |
