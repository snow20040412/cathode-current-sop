#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SOP 三集共用核心库 (纯标准库, 无第三方依赖)
包含: PNG 绘图引擎 / 数据自动发现 / 清洗降噪 / 7 特征提取 / 建模与评估
"""
import csv, math, os, re, statistics, struct, zlib
from datetime import datetime

# ==================== 1. 纯标准库 PNG 绘图引擎 ====================
FONT = {
    '0': ["01110","10001","10011","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00010","00100","01000","11111"],
    '3': ["11110","00001","00001","01110","00001","00001","11110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","11110","00001","00001","10001","01110"],
    '6': ["00110","01000","10000","11110","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00010","01100"],
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11110","10001","10001","10001","10001","10001","11110"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01110","10001","10000","10111","10001","10001","01111"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["01110","00100","00100","00100","00100","00100","01110"],
    'J': ["00111","00010","00010","00010","10010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'Q': ["01110","10001","10001","10001","10101","10010","01101"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","11011","10001"],
    'X': ["10001","10001","01010","00100","01010","10001","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
    'a': ["00000","00000","01110","00001","01111","10001","01111"],
    'b': ["10000","10000","11110","10001","10001","10001","11110"],
    'c': ["00000","00000","01110","10000","10000","10001","01110"],
    'd': ["00001","00001","01111","10001","10001","10001","01111"],
    'e': ["00000","00000","01110","10001","11111","10000","01110"],
    'f': ["00110","01000","11100","01000","01000","01000","01000"],
    'g': ["00000","01111","10001","10001","01111","00001","01110"],
    'h': ["10000","10000","11110","10001","10001","10001","10001"],
    'i': ["00100","00000","01100","00100","00100","00100","01110"],
    'j': ["00010","00000","00110","00010","00010","10010","01100"],
    'k': ["10000","10000","10010","10100","11000","10100","10010"],
    'l': ["01100","00100","00100","00100","00100","00100","01110"],
    'm': ["00000","00000","11010","10101","10101","10101","10101"],
    'n': ["00000","00000","11110","10001","10001","10001","10001"],
    'o': ["00000","00000","01110","10001","10001","10001","01110"],
    'p': ["00000","11110","10001","10001","11110","10000","10000"],
    'q': ["00000","01111","10001","10001","01111","00001","00001"],
    'r': ["00000","00000","10110","11001","10000","10000","10000"],
    's': ["00000","00000","01111","10000","01110","00001","11110"],
    't': ["01000","01000","11100","01000","01000","01001","00110"],
    'u': ["00000","00000","10001","10001","10001","10011","01101"],
    'v': ["00000","00000","10001","10001","10001","01010","00100"],
    'w': ["00000","00000","10001","10001","10101","10101","01010"],
    'x': ["00000","00000","10001","01010","00100","01010","10001"],
    'y': ["00000","10001","10001","01111","00001","00010","01100"],
    'z': ["00000","00000","11111","00010","00100","01000","11111"],
    ' ': ["00000"]*7, '.': ["00000","00000","00000","00000","00000","01100","01100"],
    ',': ["00000","00000","00000","00000","00110","00110","00100"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    '+': ["00000","00100","00100","11111","00100","00100","00000"],
    ':': ["00000","01100","01100","00000","01100","01100","00000"],
    '/': ["00001","00010","00010","00100","01000","01000","10000"],
    '(': ["00010","00100","01000","01000","01000","00100","00010"],
    ')': ["01000","00100","00010","00010","00010","00100","01000"],
    '%': ["11001","11010","00010","00100","01000","01011","10011"],
    '_': ["00000","00000","00000","00000","00000","00000","11111"],
    '=': ["00000","00000","11111","00000","11111","00000","00000"],
    '[': ["01110","01000","01000","01000","01000","01000","01110"],
    ']': ["01110","00010","00010","00010","00010","00010","01110"],
    '#': ["01010","01010","11111","01010","11111","01010","01010"],
}
COLORS = [(31,78,121),(219,68,55),(46,139,87),(148,103,189),(230,126,34),
          (0,150,199),(179,57,57),(64,64,64),(120,144,156),(133,94,31)]

class PNGCanvas:
    def __init__(self, w, h, bg=(255, 255, 255)):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i+3] = bytes(c)

    def line(self, x0, y0, x1, y1, c, width=1):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx - dy
        r = width // 2
        while True:
            for oy in range(-r, r + 1):
                for ox in range(-r, r + 1):
                    self.px(x0 + ox, y0 + oy, c)
            if x0 == x1 and y0 == y1: break
            e2 = 2 * err
            if e2 > -dy: err -= dy; x0 += sx
            if e2 < dx: err += dx; y0 += sy

    def rect(self, x0, y0, x1, y1, c, fill=False):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        if fill:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    self.px(x, y, c)
        else:
            self.line(x0, y0, x1, y0, c); self.line(x1, y0, x1, y1, c)
            self.line(x1, y1, x0, y1, c); self.line(x0, y1, x0, y0, c)

    def text(self, x, y, s, c=(30, 30, 30), scale=2):
        cx = int(x)
        for ch in str(s):
            g = FONT.get(ch, FONT['?'] if '?' in FONT else FONT[' '])
            for ry, row in enumerate(g):
                for rx, bit in enumerate(row):
                    if bit == '1':
                        for dy in range(scale):
                            for dx in range(scale):
                                self.px(cx + rx * scale + dx, int(y) + ry * scale + dy, c)
            cx += 6 * scale

    def save(self, path):
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            raw.extend(self.buf[y * self.w * 3:(y + 1) * self.w * 3])
        def chunk(tag, data):
            return struct.pack('>I', len(data)) + tag + data + \
                   struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + \
              chunk(b'IDAT', zlib.compress(bytes(raw), 6)) + chunk(b'IEND', b'')
        with open(path, 'wb') as fp:
            fp.write(png)


def draw_chart(path, series, title="", xlabel="Time (min)", ylabel="Current (A)",
               w=1100, h=460, legend=True, markers=None, xlabels=None):
    """series: [(name, [(x,y), ...], color_index), ...]"""
    pad_l, pad_r, pad_t, pad_b = 72, 24, 46, 52
    if legend: pad_r = 190
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b
    cv = PNGCanvas(w, h)
    cv.rect(0, 0, w - 1, h - 1, (220, 224, 230))
    cv.rect(1, 1, w - 2, h - 2, (255, 255, 255), fill=True)
    allx = [p[0] for _, pts, _ in series for p in pts]
    ally = [p[1] for _, pts, _ in series for p in pts]
    if not allx:
        cv.save(path); return
    xmin, xmax = min(allx), max(allx)
    ymin, ymax = min(ally), max(ally)
    if xmax == xmin: xmax = xmin + 1
    if ymax == ymin: ymin -= 1; ymax += 1
    span = ymax - ymin
    ymin -= span * 0.06; ymax += span * 0.06
    def sx(x): return pad_l + (x - xmin) / (xmax - xmin) * cw
    def sy(y): return pad_t + ch - (y - ymin) / (ymax - ymin) * ch
    grid = (232, 236, 240)
    axis = (70, 76, 84)
    for k in range(6):
        yy = pad_t + ch * k / 5
        cv.line(pad_l, yy, pad_l + cw, yy, grid)
        val = ymax - (ymax - ymin) * k / 5
        cv.text(8, yy - 6, "%.0f" % val, axis, 1)
        xx = pad_l + cw * k / 5
        cv.line(xx, pad_t, xx, pad_t + ch, grid)
        xv = xmin + (xmax - xmin) * k / 5
        lab = xlabels[k] if xlabels else ("%.0f" % xv)
        cv.text(xx - len(str(lab)) * 3, pad_t + ch + 8, str(lab), axis, 1)
    cv.rect(pad_l, pad_t, pad_l + cw, pad_t + ch, axis)
    if title: cv.text(pad_l, 12, title, (25, 30, 38), 2)
    cv.text(pad_l + cw // 2 - len(xlabel) * 6, h - 20, xlabel, axis, 2)
    cv.text(8, h - 20, ylabel[:12], axis, 1)
    for idx, (name, pts, ci) in enumerate(series):
        col = COLORS[ci % len(COLORS)]
        prev = None
        for x, y in pts:
            p = (sx(x), sy(y))
            if prev is not None:
                cv.line(prev[0], prev[1], p[0], p[1], col, 1)
            prev = p
        if markers and idx in markers:
            for x, y in markers[idx]:
                px, py = sx(x), sy(y)
                cv.rect(px - 3, py - 3, px + 3, py + 3, (220, 30, 30), fill=True)
        if legend:
            ly = pad_t + 8 + idx * 18
            cv.rect(w - pad_r + 10, ly, w - pad_r + 28, ly + 8, col, fill=True)
            cv.text(w - pad_r + 34, ly - 3, name, axis, 1)
    cv.save(path)


# ==================== 2. 数据自动发现 ====================
DATA_FILE_RE = re.compile(r'\.(csv|txt)$', re.I)
SKIP_NAME = ('合并', '报告', '特征', '预警', 'summary', 'report', 'feature', 'result', 'clean')

def norm_header(s):
    return re.sub(r'\s+', '', str(s)).lower()

TIME_KEYS = ('time', 'datetime', 'timestamp', '时间', '日期时间', 'date')
CUR_KEYS = ('current_a', 'current', '电流', 'value', 'amp', 'currenta')

def read_table(path):
    """自动识别编码/分隔符/表头, 返回 (timestr, value, header)"""
    raw = None
    for enc in ('utf-8-sig', 'utf-8', 'gbk', 'gb18030'):
        try:
            with open(path, encoding=enc) as fp:
                raw = fp.read()
            break
        except UnicodeDecodeError:
            continue
    if raw is None:
        return []
    first = raw.splitlines()[0] if raw.splitlines() else ''
    delim = '\t' if '\t' in first else (';' if ';' in first else ',')
    rows = list(csv.reader(raw.splitlines(), delimiter=delim))
    if not rows:
        return []
    hdr = [norm_header(x) for x in rows[0]]
    ti = ci = None
    for exact in (True, False):
        if ti is None:
            for k, h in enumerate(hdr):
                if (h in TIME_KEYS) if exact else any(t in h for t in TIME_KEYS):
                    ti = k; break
        if ci is None:
            for k, h in enumerate(hdr):
                if k != ti and ((h in CUR_KEYS) if exact else any(c in h for c in CUR_KEYS)):
                    ci = k; break
    if ti is None or ci is None:
        # 无表头时按前两列
        try:
            float(rows[0][1])
            ti, ci, start = 0, 1, 0
        except (ValueError, IndexError):
            return []
    else:
        start = 1
    out = []
    for r in rows[start:]:
        if len(r) <= max(ti, ci): continue
        t, v = r[ti].strip(), r[ci].strip()
        if not t or not v: continue
        try:
            out.append((t, float(v)))
        except ValueError:
            continue
    return out


def discover(directory):
    """扫描目录(含一层子目录), 返回 {通道标签: [(time,value), ...]}"""
    files = []
    for root, dirs, fs in os.walk(directory):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for f in fs:
            if not DATA_FILE_RE.search(f): continue
            low = f.lower()
            if any(k in low for k in SKIP_NAME): continue
            files.append(os.path.join(root, f))
    result = {}
    for p in sorted(files):
        rows = read_table(p)
        if len(rows) < 10: continue
        name = os.path.splitext(os.path.basename(p))[0]
        # 数值型文件名按数值排序
        key = ('%03d' % int(name)) if name.isdigit() else name
        result[key] = rows
    return dict(sorted(result.items()))


def parse_dt(t):
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y/%m/%d %H:%M:%S',
                '%Y/%m/%d %H:%M', '%H:%M:%S', '%H:%M'):
        try: return datetime.strptime(t, fmt)
        except ValueError: pass
    return datetime(1900, 1, 1)

def parse_min(t, t0=None):
    dt = parse_dt(t)
    if t0 is None: t0 = dt
    elif isinstance(t0, str): t0 = parse_dt(t0)
    return (dt - t0).total_seconds() / 60.0


# ==================== 3. 清洗降噪 ====================
K_REL, K_MAD, MA_WIN = 0.08, 5.0, 5

def is_spike(v, i):
    w = v[max(0, i - 5):min(len(v), i + 6)]
    m = statistics.median(w)
    mad = statistics.median([abs(a - m) for a in w])
    d = abs(v[i] - m)
    return d > K_REL * max(abs(m), 1) and d > K_MAD * 1.4826 * max(mad, 2)

def clean_series(rows):
    """去负值 -> Hampel 尖峰插值 -> 5点中心移动平均"""
    valid = [(t, v) for t, v in rows if v >= 0]
    v = [x[1] for x in valid]
    neg = len(rows) - len(valid)
    flags = [is_spike(v, i) for i in range(len(v))]
    for i, fl in enumerate(flags):
        if fl:
            j, k = i - 1, i + 1
            while j >= 0 and flags[j]: j -= 1
            while k < len(v) and flags[k]: k += 1
            left = v[j] if j >= 0 else (v[k] if k < len(v) else v[i])
            right = v[k] if k < len(v) else left
            v[i] = (left + right) / 2 if (j >= 0 or k < len(v)) else v[i]
    sm = []
    for i in range(len(v)):
        w = v[max(0, i - MA_WIN // 2):min(len(v), i + MA_WIN // 2 + 1)]
        sm.append(sum(w) / len(w))
    return [(valid[i][0], v[i], sm[i], int(flags[i])) for i in range(len(v))], neg, sum(flags)


# ==================== 4. 7 特征提取 ====================
WIN, STEP = 10, 1
X = list(range(WIN))
SX = [sum(x ** k for x in X) for k in range(5)]

def solve(A, b):
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        if abs(pv) < 1e-12: raise ValueError('singular')
        for j in range(col, n + 1): M[col][j] /= pv
        for r in range(n):
            if r == col: continue
            f = M[r][col]
            if f:
                for j in range(col, n + 1): M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]

def r_squared(y, pred):
    ybar = sum(y) / len(y)
    sst = sum((v - ybar) ** 2 for v in y)
    return 1.0 if sst == 0 else 1.0 - sum((y[i] - pred[i]) ** 2 for i in range(len(y))) / sst

def fit_window(y):
    sy = sum(y)
    sxy = sum(X[i] * y[i] for i in range(WIN))
    sxy2 = sum(X[i] ** 2 * y[i] for i in range(WIN))
    a0, a1 = solve([[SX[0], SX[1]], [SX[1], SX[2]]], [sy, sxy])
    b0, b1, b2 = solve([[SX[0], SX[1], SX[2]], [SX[1], SX[2], SX[3]], [SX[2], SX[3], SX[4]]],
                       [sy, sxy, sxy2])
    return (a0, a1, b0, b1, b2,
            r_squared(y, [a0 + a1 * x for x in X]),
            r_squared(y, [b0 + b1 * x + b2 * x * x for x in X]))

FEATS = ['a0', 'a1', 'b0', 'b1', 'b2', 'R2_linear', 'R2_quad']

def extract_features(clean_rows):
    y = [r[2] for r in clean_rows]
    return [(s + 1,) + fit_window(y[s:s + WIN]) for s in range(0, len(y) - WIN + 1, STEP)]


# ==================== 5. 建模与评估 ====================
def sigmoid(z):
    if z >= 0: return 1.0 / (1.0 + math.exp(-min(z, 500)))
    ez = math.exp(max(z, -500))
    return ez / (1.0 + ez)

def fit_scaler(X):
    n, d = len(X), len(X[0])
    mu = [sum(r[j] for r in X) / n for j in range(d)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in X) / n) or 1.0 for j in range(d)]
    return mu, sd

def apply_scaler(X, mu, sd):
    return [[(r[j] - mu[j]) / sd[j] for j in range(len(mu))] for r in X]

def train_logreg(X, y, epochs=400, l2=0.01, pos_w=None):
    n, d = len(X), len(X[0])
    pr = sum(y) / max(n, 1)
    if pos_w is None: pos_w = min(20.0, max(1.0, 0.5 / max(pr, 1e-4)))
    w = [0.0] * d
    b = -math.log((sum(y) + 1) / (n - sum(y) + 1))
    for ep in range(epochs):
        lr = 0.5 / (1 + ep / 80.0)
        gw, gb = [0.0] * d, 0.0
        for i in range(n):
            z = b + sum(w[j] * X[i][j] for j in range(d))
            c = (sigmoid(z) - y[i]) * (pos_w if y[i] else 1.0)
            gb += c
            for j in range(d): gw[j] += c * X[i][j]
        for j in range(d): w[j] -= lr * (gw[j] / n + l2 * w[j])
        b -= lr * gb / n
    return {'w': w, 'b': b, 'pos_w': pos_w}

def predict_logreg(model, X):
    w, b = model['w'], model['b']
    return [sigmoid(b + sum(w[j] * r[j] for j in range(len(w)))) for r in X]

def conf_metrics(y, p, thr):
    tp = fp = tn = fn = 0
    for i in range(len(y)):
        pred = 1 if p[i] >= thr else 0
        if pred and y[i]: tp += 1
        elif pred: fp += 1
        elif y[i]: fn += 1
        else: tn += 1
    return {
        'TP': tp, 'FP': fp, 'TN': tn, 'FN': fn,
        'Recall': tp / (tp + fn) if tp + fn else 0,
        'Precision': tp / (tp + fp) if tp + fp else 0,
        'F1': 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0,
        'FPR': fp / (fp + tn) if fp + tn else 0,
        'FNR': fn / (tp + fn) if tp + fn else 0,
    }

def strat_folds(y, k=5):
    pos = [i for i, v in enumerate(y) if v]
    neg = [i for i, v in enumerate(y) if not v]
    return [( [pos[i] for i in range(len(pos)) if i % k == f] +
              [neg[i] for i in range(len(neg)) if i % k == f] ) for f in range(k)]

def cv_logreg(X, y, k=5):
    folds = strat_folds(y, k)
    aucs, f1s, recalls, precs = [], [], [], []
    for va in folds:
        if not va or sum(y[i] for i in va) == 0: continue
        vas = set(va)
        tr = [i for i in range(len(y)) if i not in vas]
        mu, sd = fit_scaler([X[i] for i in tr])
        Xtr = apply_scaler([X[i] for i in tr], mu, sd)
        Xva = apply_scaler([X[i] for i in va], mu, sd)
        m = train_logreg(Xtr, [y[i] for i in tr])
        p = predict_logreg(m, Xva)
        yva = [y[i] for i in va]
        c = conf_metrics(yva, p, 0.5)
        aucs.append(roc_auc(yva, p))
        f1s.append(c['F1']); recalls.append(c['Recall']); precs.append(c['Precision'])
    avg = lambda a: sum(a) / len(a) if a else 0
    return {'AUC': avg(aucs), 'F1': avg(f1s), 'Recall': avg(recalls),
            'Precision': avg(precs), 'Folds': len(aucs)}

def roc_auc(y, p):
    pairs = [(p[i], y[i]) for i in range(len(y))]
    P = sum(y); N = len(y) - P
    if P == 0 or N == 0: return 0.5
    order = sorted(pairs, key=lambda x: -x[0])
    rank_sum = 0.0; i = 0
    while i < len(order):
        j = i
        while j < len(order) and order[j][0] == order[i][0]: j += 1
        avg_rank = (i + j + 1) / 2.0
        rank_sum += avg_rank * sum(order[t][1] for t in range(i, j))
        i = j
    return 1.0 - (rank_sum - P * (P + 1) / 2.0) / (P * N)

def select_threshold(y, p, max_fpr=0.01):
    """在误报率约束下最大化 F1"""
    best = (0.5, 0)
    for k in range(20, 99):
        thr = k / 100.0
        c = conf_metrics(y, p, thr)
        if c['FPR'] <= max_fpr and c['F1'] > best[1]:
            best = (thr, c['F1'])
    return best[0]


def build_labels(raw_by_ch, clean_by_ch, feat_by_ch, mode='auto', lead=1):
    """构造建模标签。返回 (rows, meta)
    rows: [Channel, 窗口序号, 时间] + 7特征 + [预判标签]
    """
    mode_used = mode
    if mode == 'auto':
        # 先试骤降事件口径
        _, ev_meta = detect_drop_events(raw_by_ch, clean_by_ch, feat_by_ch, lead=4)
        npos = sum(r[-1] for r in ev_meta['rows'])
        mode_used = 'drop50' if (ev_meta['n_events'] >= 3 and npos >= 10) else 'low100'
    if mode_used == 'drop50':
        rows, meta = detect_drop_events(raw_by_ch, clean_by_ch, feat_by_ch, lead=4)
    else:
        rows, meta = detect_low100_labels(clean_by_ch, feat_by_ch, lead=lead)
    meta['mode'] = mode_used
    return rows, meta

def detect_drop_events(raw_by_ch, clean_by_ch, feat_by_ch, lead=4, base_n=5, ratio=0.50, base_min=100, merge_sec=600):
    events = []
    for ch, raw in raw_by_ch.items():
        v = [x[1] for x in raw]
        hits = []
        for i in range(base_n, len(v)):
            base = statistics.median(v[i - base_n:i])
            if base > base_min and (base - v[i]) / base > ratio:
                hits.append((i, raw[i][0], base, v[i]))
        grp = []
        for h in hits:
            if grp and (parse_dt(h[1]) - parse_dt(grp[-1][1])).total_seconds() <= merge_sec:
                grp.append(h)
            else:
                if grp: events.append((ch, grp[0]))
                grp = [h]
        if grp: events.append((ch, grp[0]))
    events.sort(key=lambda e: (e[0], e[1][1]))
    alert = {}
    for k, (ch, (_, t0, base, cur)) in enumerate(events, 1):
        cln = clean_by_ch[ch]
        tsec = parse_dt(t0)
        cand = [i for i, r in enumerate(cln) if parse_dt(r[0]) >= tsec]
        idx = cand[0] if cand else len(cln) - 1
        if abs((parse_dt(cln[idx][0]) - tsec).total_seconds()) > 200:
            idx = min(range(len(cln)), key=lambda i: abs((parse_dt(cln[i][0]) - tsec).total_seconds()))
        for j in range(max(0, idx - lead), idx):
            alert[(ch, j)] = ('E%02d' % k, idx - j)
        events[k - 1] = (ch, t0, base, cur, idx, 'E%02d' % k)
    rows = []
    for ch, feats in feat_by_ch.items():
        cln = clean_by_ch[ch]
        for f in feats:
            j = f[0] - 1
            eid, ahead = alert.get((ch, j), ('', 0))
            rows.append([ch, f[0], cln[j][0] if j < len(cln) else ''] +
                        ['%.6f' % v for v in f[1:]] + [1 if eid else 0])
    return rows, {'n_events': len(events), 'events': events, 'rows': rows, 'lead': lead,
                  'event_map': {(ch, j): eid for (ch, j), (eid, _) in alert.items()}}

def detect_low100_labels(clean_by_ch, feat_by_ch, lead=1, th=100.0):
    alert = {}
    for ch, cln in clean_by_ch.items():
        for j in range(len(cln) - lead):
            if any(cln[k][1] < th for k in range(j + lead, min(len(cln), j + lead + WIN))):
                alert[(ch, j)] = 1
    rows = []
    for ch, feats in feat_by_ch.items():
        cln = clean_by_ch[ch]
        for f in feats:
            j = f[0] - 1
            rows.append([ch, f[0], cln[j][0] if j < len(cln) else ''] +
                        ['%.6f' % v for v in f[1:]] + [1 if alert.get((ch, j)) else 0])
    return rows, {'n_events': sum(alert.values()), 'events': [], 'rows': rows, 'lead': lead}
