#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阴极电流三集 SOP 一键入口 (纯标准库)
===================================
用法:
  python run.py --data <输入目录> --set A
  python run.py --data <输入目录> --set B
  python run.py --data <输入目录> --set C [--label auto|drop50|low100]
  python run.py --data <输入目录> --set all

每集自包含: B/C 若给新数据, 自动完成所需前置步骤。
输出归档: 数据A集/ 数据B集/ 数据C集/ (PNG图片 + 独立脚本 + 说明文档)
"""
import argparse, csv, html as htmllib, json, os, statistics, sys
import sop_core as S

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.getcwd()  # 默认输出根目录 = 运行时工作目录
SET_DIRS = {'A': '数据A集', 'B': '数据B集', 'C': '数据C集'}

# 生成脚本中固定的模块搜索路径 (指向 skill scripts 目录, 输出目录可位于任意工作区)
SCRIPT_PATH_LINE = (
    'import os, sys\n'
    'sys.path.insert(0, "' + SCRIPT_DIR.replace('\\', '/') + '")\n'
    'sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\n'
)
OUT_ROOT_LINE = 'os.path.dirname(os.path.dirname(os.path.abspath(__file__)))'

def auto_data_dir():
    """自动发现输入数据目录: 优先常见目录名, 其次当前目录直属 CSV/TXT"""
    for name in ('练习数据', 'data', '原始数据', '数据', 'input', '输入数据'):
        p = os.path.join(BASE, name)
        if os.path.isdir(p) and S.discover(p):
            return p
    if any(S.DATA_FILE_RE.search(f) for f in os.listdir(BASE)):
        return BASE
    return BASE

def wr_csv(path, header, rows):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8-sig') as fp:
        w = csv.writer(fp); w.writerow(header); w.writerows(rows)

def wr_txt(path, text):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fp: fp.write(text)

def load_pipeline(data_dir):
    raw = S.discover(data_dir)
    if not raw: raise SystemExit('未在 %s 发现有效 CSV/TXT 数据文件' % data_dir)
    t0 = min(S.parse_dt(t) for rows in raw.values() for t, v in rows)
    clean = {}; feat = {}; report = []
    for ch, rows in raw.items():
        cl, neg, sp = S.clean_series(rows)
        clean[ch] = cl
        feat[ch] = S.extract_features(cl)
        report.append((ch, len(rows), neg, sp, len(cl), len(feat[ch])))
    return raw, clean, feat, report, t0

def tlabs(t0, span_min):
    from datetime import timedelta
    return [(t0 + timedelta(minutes=span_min * k / 5)).strftime('%H:%M') for k in range(6)]

def chart_series(raw, clean, t0, ch, mode='raw'):
    """返回 (series, markers)"""
    if mode == 'raw':
        pts = [(S.parse_min(t, t0), v) for t, v in raw[ch]]
        return [('Ch %s' % ch, pts, 0)], None
    if mode == 'compare':
        r = [(S.parse_min(t, t0), v) for t, v in raw[ch]]
        c = [(S.parse_min(x[0], t0), x[1]) for x in clean[ch]]
        d = [(S.parse_min(x[0], t0), x[2]) for x in clean[ch]]
        return [('Raw', r, 1), ('Despike', c, 0), ('Denoised', d, 2)], None
    return [], None

# ==================== 数据 A 集 ====================
def run_A(data_dir, out_root):
    od = os.path.join(out_root, SET_DIRS['A'])
    img_raw = os.path.join(od, '原始图')
    img_cln = os.path.join(od, '清洗后图')
    cdir = os.path.join(od, '清洗后数据')
    for p in (img_raw, img_cln, cdir): os.makedirs(p, exist_ok=True)
    raw, clean, feat, report, t0 = load_pipeline(data_dir)
    chs = list(raw.keys())
    span = max(S.parse_min(t, t0) for rows in raw.values() for t, v in rows)
    labs = tlabs(t0, span)
    idx_files = []

    # A1 原始画图
    spike_marks = {}
    for ch in chs:
        sp = [(S.parse_min(r[0], t0), r[1]) for r in clean[ch] if r[3]]
        spike_marks[ch] = sp
        ser, _ = chart_series(raw, clean, t0, ch, 'raw')
        fn = '原始_通道%s.png' % ch
        S.draw_chart(os.path.join(img_raw, fn), ser, 'Raw Current - Ch %s' % ch,
                     xlabels=labs, markers={0: sp} if sp else None)
        idx_files.append(('原始图/' + fn, '通道 %s 原始电流（红框=Hampel尖峰）' % ch))
    # 叠加图
    ser = [('Ch %s' % ch, [(S.parse_min(t, t0), v) for t, v in raw[ch]], i)
           for i, ch in enumerate(chs[:10])]
    S.draw_chart(os.path.join(img_raw, '原始_叠加.png'), ser,
                 'Raw Current - All Channels (%d)' % len(chs), xlabels=labs)
    idx_files.append(('原始图/原始_叠加.png', '前10通道原始叠加'))
    # 低电流/骤降标记图
    low = [(S.parse_min(t, t0), v) for ch in chs for t, v in raw[ch] if v < 100]
    if low:
        ser_all = [(ch, [(S.parse_min(t, t0), v) for t, v in raw[ch]], i)
                   for i, ch in enumerate(chs[:10])]
        S.draw_chart(os.path.join(img_raw, '原始_低电流标记.png'), ser_all,
                     'Raw Current - Low Current (<100A) Marked', xlabels=labs,
                     markers={i: [(x, y) for x, y in low] for i in range(min(1, len(ser_all)))})
        idx_files.append(('原始图/原始_低电流标记.png', '电流<100A位置标记'))

    # A2 清洗降噪输出
    allrows = []
    for ch, cl in clean.items():
        wr_csv(os.path.join(cdir, '%s.csv' % ch),
               ['Time', 'Current_A', 'Current_A_Denoised', 'Is_Spike'],
               [[r[0], '%.1f' % r[1], '%.1f' % r[2], r[3]] for r in cl])
        allrows.extend([[ch, r[0], '%.1f' % r[1], '%.1f' % r[2], r[3]] for r in cl])
    wr_csv(os.path.join(cdir, '合并_清洗后.csv'),
           ['Channel', 'Time', 'Current_A_Clean', 'Current_A_Denoised', 'Is_Spike'], allrows)
    rep = ['数据A集 清洗降噪报告',
           '规则: 去负值 -> Hampel尖峰(窗口11, 相对偏差>8%且>5xMAD)线性插值 -> 5点中心移动平均',
           '通道\t原始行\t负值\t尖峰替换\t清洗后行\t特征窗口']
    for r in report: rep.append('\t'.join(map(str, r)))
    rep.append('合计\t%d\t%d\t%d\t%d\t%d' % tuple(sum(r[i] for r in report) for i in range(1, 6)))
    wr_txt(os.path.join(cdir, '清洗报告.txt'), '\n'.join(rep) + '\n')

    # A3 清洗后画图
    for ch in chs:
        ser, _ = chart_series(raw, clean, t0, ch, 'compare')
        fn = '清洗前后_通道%s.png' % ch
        S.draw_chart(os.path.join(img_cln, fn), ser, 'Raw vs Denoised - Ch %s' % ch, xlabels=labs)
        idx_files.append(('清洗后图/' + fn, '通道 %s 清洗前后对比' % ch))
    ser = [('Ch %s' % ch, [(S.parse_min(x[0], t0), x[2]) for x in clean[ch]], i)
           for i, ch in enumerate(chs[:10])]
    S.draw_chart(os.path.join(img_cln, '清洗后_叠加.png'), ser,
                 'Denoised Current - All Channels (%d)' % len(chs), xlabels=labs)
    idx_files.append(('清洗后图/清洗后_叠加.png', '前10通道降噪后叠加'))

    # HTML 索引页
    cards = ''.join('<div class="c"><img src="%s"><p>%s</p></div>' %
                    (htmllib.escape(u), htmllib.escape(d)) for u, d in idx_files)
    wr_txt(os.path.join(od, 'A_图集预览.html'),
           ('<!doctype html><meta charset="utf-8"><title>数据A集 图集</title>'
            '<style>body{font-family:sans-serif;background:#f5f6f8;margin:16px}'
            '.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(520px,1fr));gap:16px}'
            '.c{background:#fff;padding:10px;border-radius:8px}img{width:100%}p{font-size:13px;color:#444}</style>'
            '<h2>数据A集 — 原始图与清洗后图</h2><div class="g">') + cards + '</div>')

    # 独立可复跑脚本
    wr_txt(os.path.join(od, 'A_原始画图.py'),
           '#!/usr/bin/env python3\n# 数据A集-原始画图 (可独立运行)\n'
           + SCRIPT_PATH_LINE +
           'import run\ndef main():\n'
           '    data = sys.argv[1] if len(sys.argv)>1 else run.auto_data_dir()\n'
           '    run.run_A(data, ' + OUT_ROOT_LINE + ')\n'
           'if __name__ == "__main__": main()\n')
    wr_txt(os.path.join(od, 'A_清洗降噪.py'),
           '#!/usr/bin/env python3\n# 数据A集-清洗降噪 (可独立运行)\n'
           + SCRIPT_PATH_LINE +
           'import run\ndef main():\n'
           '    data = sys.argv[1] if len(sys.argv)>1 else run.auto_data_dir()\n'
           '    run.run_A(data, ' + OUT_ROOT_LINE + ')\n'
           'if __name__ == "__main__": main()\n')
    wr_txt(os.path.join(od, 'A_清洗后画图.py'),
           '#!/usr/bin/env python3\n# 数据A集-清洗后画图 (可独立运行)\n'
           + SCRIPT_PATH_LINE +
           'import run\ndef main():\n'
           '    data = sys.argv[1] if len(sys.argv)>1 else run.auto_data_dir()\n'
           '    run.run_A(data, ' + OUT_ROOT_LINE + ')\n'
           'if __name__ == "__main__": main()\n')
    wr_txt(os.path.join(od, 'A_数据说明文档.md'),
           '# 数据A集 — 原始可视化与清洗降噪\n\n'
           '## 输入\n`%s`，自动识别 CSV/TXT、编码、分隔符、时间列与电流列。\n\n'
           '## 交付\n'
           '- 原始图：`原始图/*.png` + `A_原始画图.py`（含每通道、叠加、低电流标记）\n'
           '- 清洗后数据：`清洗后数据/*.csv`、`合并_清洗后.csv`、`清洗报告.txt` + `A_清洗降噪.py`\n'
           '- 清洗后图：`清洗后图/*.png` + `A_清洗后画图.py`（含清洗前后对比、降噪后叠加）\n'
           '- 图集预览：`A_图集预览.html`\n\n'
           '## 清洗规则\n去负值 → Hampel 尖峰检测（窗口 11，相对偏差 >8%% 且 >5×MAD）线性插值替换 → '
           '5 点中心移动平均降噪。输出列：`Time, Current_A, Current_A_Denoised, Is_Spike`。\n\n'
           '## 统计\n通道数 %d；原始行 %d；负值 %d；尖峰替换 %d；清洗后行 %d；特征窗口 %d。\n\n'
           '## 复跑\n`python run.py --data <目录> --set A` 或 `python 数据A集/A_原始画图.py <目录>`\n'
           % (data_dir, len(report), sum(r[1] for r in report), sum(r[2] for r in report),
              sum(r[3] for r in report), sum(r[4] for r in report), sum(r[5] for r in report)))
    print('[A] 通道=%d 原始行=%d 负值=%d 尖峰=%d 清洗后行=%d PNG=%d' %
          (len(report), sum(r[1] for r in report), sum(r[2] for r in report),
           sum(r[3] for r in report), sum(r[4] for r in report), len(idx_files)))
    return raw, clean, feat, report

# ==================== 数据 B 集 ====================
def run_B(data_dir, out_root, pipeline=None):
    od = os.path.join(out_root, SET_DIRS['B'])
    fdir = os.path.join(od, '特征数据集')
    os.makedirs(fdir, exist_ok=True)
    if pipeline is None: pipeline = load_pipeline(data_dir)
    raw, clean, feat, report, t0 = pipeline
    allrows = []
    for ch, fs in feat.items():
        cln = clean[ch]
        wr_csv(os.path.join(fdir, '%s_特征.csv' % ch),
               ['窗口序号'] + S.FEATS,
               [[f[0]] + ['%.6f' % v for v in f[1:]] for f in fs])
        allrows.extend([[ch, f[0], cln[f[0] - 1][0]] + ['%.6f' % v for v in f[1:]] for f in fs])
    cols = ['Channel', '窗口序号', '时间'] + S.FEATS
    wr_csv(os.path.join(fdir, '特征参数总表.csv'), cols, allrows)
    # 统计摘要
    summ = []
    for j, name in enumerate(S.FEATS):
        v = sorted(float(r[3 + j]) for r in allrows)
        n = len(v)
        summ.append([name, '%.4f' % v[0], '%.4f' % v[n // 4], '%.4f' % v[n // 2],
                     '%.4f' % v[3 * n // 4], '%.4f' % v[-1], '%.4f' % (sum(v) / n)])
    wr_csv(os.path.join(fdir, '特征统计摘要.csv'),
           ['特征', 'Min', 'P25', 'Median', 'P75', 'Max', 'Mean'], summ)
    wr_csv(os.path.join(fdir, '特征参数定义.csv'),
           ['特征', '模型', '公式/定义', '含义', '量纲'],
           [['a0', '线性', '最小二乘截距', '窗口起始电流', 'A'],
            ['a1', '线性', '一次项系数', '窗口平均斜率', 'A/点'],
            ['b0', '二次', '常数项', '二次拟合起始电流', 'A'],
            ['b1', '二次', '一次项系数', '起点瞬时斜率', 'A/点'],
            ['b2', '二次', '二次项系数', '曲率', 'A/点²'],
            ['R2_linear', '线性', '1-SSE/SST', '线性拟合度', '-'],
            ['R2_quad', '二次', '1-SSE/SST', '二次拟合度', '-']])
    wr_txt(os.path.join(od, 'B_特征工程.py'),
           '#!/usr/bin/env python3\n# 数据B集-特征工程 (自包含, 可独立运行)\n'
           + SCRIPT_PATH_LINE +
           'import run\ndef main():\n'
           '    data = sys.argv[1] if len(sys.argv)>1 else run.auto_data_dir()\n'
           '    run.run_B(data, ' + OUT_ROOT_LINE + ')\n'
           'if __name__ == "__main__": main()\n')
    wr_txt(os.path.join(od, 'B_特征工程_说明文档.md'),
           '# 数据B集 — 特征工程\n\n'
           '## 输入与自包含\n`%s`；若为新数据，自动先执行清洗降噪再提特征。\n\n'
           '## 特征参数\n10 点滑动窗口、步长 1，源列 `Current_A_Denoised`，x=0~9 最小二乘：\n'
           '- 线性 `y=a0+a1*x`：a0 截距、a1 斜率、R2_linear\n'
           '- 二次 `y=b0+b1*x+b2*x²`：b0、b1、b2、R2_quad\n'
           '- R² = 1 - SSE/SST\n\n'
           '## 交付\n`特征数据集/<通道>_特征.csv`（7特征+窗口序号）、`特征参数总表.csv`、'
           '`特征统计摘要.csv`、`特征参数定义.csv`、脚本 `B_特征工程.py`。\n\n'
           '## 统计\n通道 %d；窗口总数 %d。\n\n'
           '## 复跑\n`python run.py --data <目录> --set B` 或 `python 数据B集/B_特征工程.py <目录>`\n'
           % (data_dir, len(feat), len(allrows)))
    print('[B] 通道=%d 窗口总数=%d' % (len(feat), len(allrows)))
    return allrows

# ==================== 模型对比: 决策树 ====================
def bin_data(X, nbins=12):
    cuts = []
    for j in range(len(X[0])):
        v = sorted(set(r[j] for r in X))
        if len(v) <= nbins: cuts.append(v)
        else:
            cuts.append([v[int(k * (len(v) - 1) / (nbins - 1))] for k in range(nbins)])
    B = [[0] * len(X[0]) for _ in range(len(X))]
    for j, cu in enumerate(cuts):
        for i, r in enumerate(X):
            lo, hi = 0, len(cu) - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if cu[mid] < r[j]: lo = mid + 1
                else: hi = mid
            B[i][j] = lo
    return B, cuts

def gini(ys):
    n = len(ys)
    if not n: return 0
    p = sum(ys) / n
    return 2 * p * (1 - p)

def build_tree(Bx, y, idx, depth, maxd=3, minleaf=15):
    p = sum(y[i] for i in idx) / len(idx)
    leaf = {'leaf': 1, 'p': p, 'n': len(idx)}
    if depth >= maxd or len(idx) < 2 * minleaf or p in (0, 1): return leaf
    base = gini([y[i] for i in idx])
    best = None
    d = len(Bx[0])
    for j in range(d):
        buckets = {}
        for i in idx: buckets.setdefault(Bx[i][j], []).append(i)
        if len(buckets) < 2: continue
        # 有序累积求最优切分
        keys = sorted(buckets)
        nl, pl = 0, 0
        for k in keys[:-1]:
            g = buckets[k]
            nl += len(g); pl += sum(y[i] for i in g)
            nr = len(idx) - nl; pr = sum(y[i] for i in idx) - pl
            if nl < minleaf or nr < minleaf: continue
            sc = (nl / len(idx)) * gini([1] * pl + [0] * (nl - pl)) + \
                 (nr / len(idx)) * gini([1] * pr + [0] * (nr - pr))
            if best is None or sc < best[0]: best = (sc, j, k)
    if best is None or best[0] >= base: return leaf
    _, j, k = best
    left = [i for i in idx if Bx[i][j] <= k]
    right = [i for i in idx if Bx[i][j] > k]
    return {'leaf': 0, 'j': j, 'k': k,
            'L': build_tree(Bx, y, left, depth + 1, maxd, minleaf),
            'R': build_tree(Bx, y, right, depth + 1, maxd, minleaf)}

def pred_tree(t, row):
    while not t['leaf']:
        t = t['L'] if row[t['j']] <= t['k'] else t['R']
    return t['p']

# ==================== 数据 C 集 ====================
def run_C(data_dir, out_root, label_mode='auto', max_fpr=0.001):
    od = os.path.join(out_root, SET_DIRS['C'])
    os.makedirs(od, exist_ok=True)
    pipeline = load_pipeline(data_dir)
    raw, clean, feat, report, t0 = pipeline
    rows, meta = S.build_labels(raw, clean, feat, mode=label_mode)
    X = [[float(r[3 + j]) for j in range(7)] for r in rows]
    y = [r[-1] for r in rows]
    npos = sum(y); n = len(y)
    if npos < 2: raise SystemExit('正样本仅 %d 个, 无法建模; 请用 --label 调整标签口径' % npos)
    mu, sd = S.fit_scaler(X)
    Xs = S.apply_scaler(X, mu, sd)
    Bx, cuts = bin_data(X)
    pr = npos / n
    pos_w = min(20.0, max(1.0, 0.5 / max(pr, 1e-4)))

    folds = S.strat_folds(y, 5)
    res = {k: [] for k in ['LogisticRegression', 'DecisionTree', 'RuleBaseline']}
    for va in folds:
        vas = set(va)
        if sum(y[i] for i in va) == 0: continue
        tr = [i for i in range(n) if i not in vas]
        Xtr_s = [Xs[i] for i in tr]; Xva_s = [Xs[i] for i in va]
        Xtr_b = [Bx[i] for i in tr]; Xva_b = [Bx[i] for i in va]
        ytr = [y[i] for i in tr]; yva = [y[i] for i in va]
        lr = S.train_logreg(Xtr_s, ytr, pos_w=pos_w)
        pl = S.predict_logreg(lr, Xva_s)
        tr_ = build_tree(Xtr_b, ytr, list(range(len(ytr))), 0)
        pt = [pred_tree(tr_, r) for r in Xva_b]
        # 规则基线: 标准化负斜率强度
        pru = [S.sigmoid(-1.5 * r[1] + 0.3 * r[6] - 1.0) for r in Xva_s]
        for name, p in [('LogisticRegression', pl), ('DecisionTree', pt), ('RuleBaseline', pru)]:
            c = S.conf_metrics(yva, p, 0.5)
            c['AUC'] = S.roc_auc(yva, p)
            res[name].append(c)
    avg = lambda a, k: sum(x[k] for x in a) / len(a) if a else 0
    comp = []
    for name, ms in res.items():
        comp.append([name, '%.4f' % avg(ms, 'AUC'), '%.4f' % avg(ms, 'F1'),
                     '%.4f' % avg(ms, 'Recall'), '%.4f' % avg(ms, 'Precision'), len(ms)])
    comp.sort(key=lambda r: -float(r[1]))
    wr_csv(os.path.join(od, '模型对比评估.csv'),
           ['模型', 'AUC', 'F1', 'Recall', 'Precision', '有效折数'], comp)
    best = comp[0][0]
    # 全量训练主力逻辑回归
    lr = S.train_logreg(Xs, y, pos_w=pos_w)
    p_lr = S.predict_logreg(lr, Xs)
    evmap = meta.get('event_map', {})
    def hit_events(thr):
        return len({evmap[(r[0], r[1] - 1)] for i, r in enumerate(rows)
                    if p_lr[i] >= thr and (r[0], r[1] - 1) in evmap})
    best_thr = (0.5, -1, -1, 0)
    for k in range(20, 99):
        t = k / 100.0
        c = S.conf_metrics(y, p_lr, t)
        if c['FPR'] <= max_fpr:
            cand = (hit_events(t), c['F1'], -t)
            if cand > best_thr[1:]: best_thr = (t,) + cand
    thr = best_thr[0]
    n_hit = hit_events(thr)
    cm = S.conf_metrics(y, p_lr, thr)
    # 阈值扫描
    scan = []
    for k in range(20, 99, 2):
        t = k / 100.0
        c = S.conf_metrics(y, p_lr, t)
        scan.append(['%.2f' % t, c['TP'], c['FP'], c['FN'], hit_events(t), meta['n_events'],
                     '%.4f' % c['Recall'], '%.4f' % c['Precision'],
                     '%.4f' % c['FPR'], '%.4f' % c['F1']])
    wr_csv(os.path.join(od, '阈值对标.csv'),
           ['阈值', 'TP', 'FP', 'FN', '命中事件数', '事件总数', 'Recall', 'Precision', 'FPR', 'F1'], scan)
    # 预测结果与误报漏报清单
    pred_rows = [[r[0], r[1], r[2], '%.5f' % p_lr[i], int(p_lr[i] >= thr), r[-1]] + r[3:-1]
                 for i, r in enumerate(rows)]
    wr_csv(os.path.join(od, '预测结果.csv'),
           ['Channel', '窗口序号', '时间', '风险分数', '预警(0/1)', '真实标签'] + S.FEATS, pred_rows)
    for tag, fn in [('误报清单', lambda i: p_lr[i] >= thr and not y[i]),
                    ('漏报清单', lambda i: p_lr[i] < thr and y[i])]:
        wr_csv(os.path.join(od, tag + '.csv'),
               ['Channel', '窗口序号', '时间', '风险分数', '真实标签'] + S.FEATS,
               [[r[0], r[1], r[2], '%.5f' % p_lr[i], r[-1]] + r[3:-1]
                for i, r in enumerate(rows) if fn(i)])
    # 模型文件
    model = {'version': '3.0-SOP', 'label_mode': meta['mode'], 'features': S.FEATS,
             'scaler': {'mu': mu, 'sd': sd}, 'logreg': lr, 'threshold': thr,
             'pos_weight': pos_w, 'n_events': meta['n_events'],
             'n_windows': n, 'n_positive': npos, 'cv_compare': comp}
    with open(os.path.join(od, '模型.json'), 'w', encoding='utf-8') as fp:
        json.dump(model, fp, ensure_ascii=False, indent=1)
    wr_csv(os.path.join(od, '特征系数.csv'), ['特征', '标准化系数', '绝对值'],
           [[f, '%.4f' % lr['w'][j], '%.4f' % abs(lr['w'][j])] for j, f in enumerate(S.FEATS)])
    wr_txt(os.path.join(od, 'C_建模.py'),
           '#!/usr/bin/env python3\n# 数据C集-建模 (自包含, 可独立运行)\n'
           + SCRIPT_PATH_LINE +
           'import run\ndef main():\n'
           '    data = sys.argv[1] if len(sys.argv)>1 else run.auto_data_dir()\n'
           '    label = sys.argv[2] if len(sys.argv)>2 else "auto"\n'
           '    run.run_C(data, ' + OUT_ROOT_LINE + ', label)\n'
           'if __name__ == "__main__": main()\n')
    mode_desc = ('骤降事件: 原始电流前5点中位数>100A且降幅>50%, 提前1~4窗口' if meta['mode'] == 'drop50'
                 else '低电流状态: 电流<100A, 提前1窗口')
    wr_txt(os.path.join(od, 'C_建模_说明文档.md'),
           '# 数据C集 — 建模与评估\n\n'
           '## 输入与自包含\n`%s`；若为新数据，自动执行清洗降噪与特征工程。\n\n'
           '## 标签口径（现场确认/自动判定）\n实际采用：**%s**（%s）。\n'
           '可用 `--label drop50|low100|auto` 显式指定。\n\n'
           '## 模型对比（分层5折交叉验证）\n'
           '| 模型 | AUC | F1 | Recall | Precision |\n|---|---|---|---|---|\n%s\n\n'
           '推荐模型：**%s**（AUC 最高）；最终部署为逻辑回归 + 工程阈值 %.2f。\n\n'
           '## 工程评估（阈值 %.2f）\n'
           'TP=%d / FP=%d(误报) / FN=%d(漏报)；Recall=%.3f；Precision=%.3f；FPR=%.4f。\n'
           '事件命中 %d/%d；误报率约束 ≤%.2f%%，正样本=%d/%d (%.2f%%)。\n\n'
           '## 交付\n`模型.json`、`模型对比评估.csv`、`阈值对标.csv`、`预测结果.csv`、'
           '`误报清单.csv`、`漏报清单.csv`、`特征系数.csv`、`C_建模.py`。\n\n'
           '## 复跑\n`python run.py --data <目录> --set C --label %s`\n'
           % (data_dir, meta['mode'], mode_desc,
              '\n'.join('| %s | %s | %s | %s | %s |' % tuple(r[:5]) for r in comp),
              best, thr, thr, cm['TP'], cm['FP'], cm['FN'], cm['Recall'],
              cm['Precision'], cm['FPR'], n_hit, meta['n_events'], max_fpr * 100,
              npos, n, 100 * npos / n, meta['mode']))
    print('[C] 标签=%s 事件=%d 正样本=%d/%d 推荐=%s 阈值=%.2f TP=%d FP=%d FN=%d' %
          (meta['mode'], meta['n_events'], npos, n, best, thr, cm['TP'], cm['FP'], cm['FN']))
    return model

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default=auto_data_dir(), help='输入目录(CSV/TXT)，默认自动发现')
    ap.add_argument('--set', dest='which', default='all', choices=['A', 'B', 'C', 'all'])
    ap.add_argument('--label', default='auto', choices=['auto', 'drop50', 'low100'])
    ap.add_argument('--outdir', default=BASE)
    ap.add_argument('--max-fpr', type=float, default=0.001)
    a = ap.parse_args()
    if a.which in ('A', 'all'): run_A(a.data, a.outdir)
    if a.which in ('B', 'all'): run_B(a.data, a.outdir)
    if a.which in ('C', 'all'): run_C(a.data, a.outdir, a.label, a.max_fpr)

if __name__ == '__main__':
    main()
