# cathode-current-sop

阴极电流数据 A/B/C 三集交付流水线（WorkBuddy Skill / 独立 CLI）。**只输入数据，自动产出全部交付文件**：原始图、清洗降噪数据与图、7 特征数据集、短路预判模型对比与最终模型，每集均含可复跑脚本与说明文档。

Pure Python standard library — no network, no third-party packages, self-written PNG renderer.

## 交付清单

| 集 | 输入 | 交付 |
|---|---|---|
| **数据 A 集** | 原始 CSV/TXT | 原始图 PNG + 画图脚本；清洗降噪新数据 + 清洗脚本 + 说明文档；清洗后图 PNG + 画图脚本；`A_图集预览.html` |
| **数据 B 集** | 新数据或原数据 | 10 点窗口线性/二次拟合 7 特征数据集 + 特征脚本 + 说明文档（含参数表、统计摘要） |
| **数据 C 集** | 新数据或原数据 | 推荐模型对比 → 最终模型 + 建模脚本 + 说明文档（含误报/漏报、事件级命中、阈值对标） |

每集**自包含**：B/C 若给新数据，自动跑完所需前置步骤。

## 安装为 WorkBuddy Skill

将整个目录复制到用户级 skills 目录：

```bash
cp -r cathode-current-sop ~/.workbuddy/skills/cathode-current-sop
```

新会话起自动生效。之后只需提供数据路径，并说明「按 SOP 跑」或「数据A集 / 数据B集 / 数据C集」即可；不给路径时自动发现常见数据目录。

## 独立命令行用法

```bash
# A → B → C 全部跑完
python scripts/run.py --data /path/to/raw --set all --outdir /path/to/workspace

# 只跑某一集
python scripts/run.py --data /path/to/raw --set A
python scripts/run.py --data /path/to/newB --set B
python scripts/run.py --data /path/to/newC --set C --label drop50 --max-fpr 0.001
```

| 参数 | 默认 | 说明 |
|---|---|---|
| `--data` | 自动发现 | 输入 CSV/TXT 目录 |
| `--set` | `all` | `A` / `B` / `C` / `all` |
| `--outdir` | cwd | 输出根目录，生成 `数据A集/`、`数据B集/`、`数据C集/` |
| `--label` | `auto` | C 集标签：`auto` / `drop50` / `low100` |
| `--max-fpr` | `0.001` | 误报率上限 |

运行后在 `<outdir>` 下生成：

```
数据A集/
  A_图集预览.html        A_数据说明文档.md
  A_原始画图.py          A_清洗降噪.py          A_清洗后画图.py
  原始图/*.png           清洗后图/*.png
  清洗后数据/*.csv       合并_清洗后.csv        清洗报告.txt
数据B集/
  B_特征工程.py          B_特征工程_说明文档.md
  特征数据集/<通道>_特征.csv  特征参数总表.csv  特征参数定义.csv  特征统计摘要.csv
数据C集/
  C_建模.py              C_建模_说明文档.md
  模型.json              模型对比评估.csv      阈值对标.csv      特征系数.csv
  误报清单.csv           漏报清单.csv          预测结果.csv
```

生成的独立脚本自带 `sys.path` 指向本仓库 `scripts/`，因此在任意工作目录均可单独复跑：

```bash
python /path/to/workspace/数据A集/A_原始画图.py /path/to/raw
```

## 输入格式

- CSV / TXT，可多文件、多层子目录；UTF-8 / GBK / GB18030；逗号 / 制表符 / 分号分隔；中英文表头自动识别。
- 必须含时间列与电流列；通道数任意（文件名数字按数值排序）。
- 默认采样间隔 100 秒（10 点窗口 ≈ 16.7 分钟）。间隔变化需调整 `scripts/sop_core.py` 中 `WIN` 与时间轴换算。

## 方法摘要

- **清洗**：去负值 → Hampel 尖峰检测（窗口 11，相对偏差 >8% 且 >5×MAD）线性插值 → 5 点中心移动平均。
- **特征**：窗口 10 点、步长 1、x=0..9；线性 `y=a0+a1*x` 与二次 `y=b0+b1*x+b2*x²`，最小二乘，输出 `a0, a1, b0, b1, b2, R²₁, R²₂`。
- **建模**：`drop50`（原始电流前 5 点中位数 >100A 且降幅 >50%，同通道 600s 合并为事件，提前 1~4 窗口标 1）或 `low100`（电流 <100A，提前 1 窗口）；候选逻辑回归 / 决策树 / 规则基线，按误报率约束选阈值。

详细规格见 [references/sop-spec.md](references/sop-spec.md)，Skill 执行规范见 [SKILL.md](SKILL.md)。

## License

MIT — 见 [LICENSE](LICENSE)。
