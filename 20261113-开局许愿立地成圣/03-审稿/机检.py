# -*- coding: utf-8 -*-
"""五章笔迹与硬指标机检（只读）。"""
import re, os, hashlib, sys, glob

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
TXT = os.path.join(BASE, "机检副本")

PAT_PANEL = re.compile(r'^【.*】$')


def chars_cn(s):
    return len(re.findall(r'[\u4e00-\u9fff]', s))


def analyze(path):
    raw = open(path, encoding="utf-8").read()
    body = raw
    # 去掉标题、章末标记、下章预告
    body = re.sub(r'^#.*$', '', body, flags=re.M)
    body = re.sub(r'（第.+?章 完）', '', body)
    body = re.sub(r'下章预告：.*', '', body, flags=re.S)
    paras = [p.strip() for p in body.split("\n") if p.strip()]
    # 面板
    panels = [p for p in paras if PAT_PANEL.match(p)]
    text_paras = [p for p in paras if not PAT_PANEL.match(p)]
    total = sum(chars_cn(p) for p in paras)
    pc = sum(chars_cn(p) for p in panels)
    lens = [len(p) for p in text_paras]
    short = sum(1 for l in lens if l <= 15)
    longp = sum(1 for l in lens if l >= 80)
    return dict(
        file=os.path.basename(path),
        total=total, paras=len(paras),
        plat=len(re.sub(r'\s', '', raw)),
        avg=round(total / len(paras), 1),
        over60=sum(1 for l in lens if l > 60),
        longest=max(lens),
        panels=len(panels), panel_ratio=round(pc / total * 100, 1) if total else 0,
        panel_max=max((len(p) for p in panels), default=0),
        short=short, long=longp,
    )


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


print("=" * 78)
print("一、笔迹与面板（第2-6章）")
print("  ※「汉字」列＝剔除章末与预告后的汉字数，只用于段/面板比例；")
print("    「平台」列＝含标点、不含空白、含章末与预告，这才是平台字数（上限 2600）。")
print("=" * 78)
print(f"{'章':<6}{'平台':>6}{'汉字':>6}{'段数':>6}{'均段':>7}{'破60':>6}{'最长段':>7}{'面板':>6}{'最长条':>7}{'占比':>8}{'短段':>5}{'长段':>5}")
for i in range(2, 7):
    p = os.path.join(ROOT, "01-正文", f"第{i:02d}章.md")
    r = analyze(p)
    flag = "" if r['plat'] <= 2600 else "  <= 超线!"
    print(f"Ch.{i:<4}{r['plat']:>6}{r['total']:>6}{r['paras']:>6}{r['avg']:>7}{r['over60']:>6}{r['longest']:>7}"
          f"{r['panels']:>6}{r['panel_max']:>7}{r['panel_ratio']:>7}%{r['short']:>5}{r['long']:>5}{flag}")

print()
print("=" * 78)
print("二、第1章 md5（必须 2b2d94d7d0790e7eb02fddd7e88768d2）")
print("=" * 78)
h = md5(os.path.join(ROOT, "01-正文", "第01章.md"))
print(h, "OK" if h == "2b2d94d7d0790e7eb02fddd7e88768d2" else "!!! 已变")

print()
print("=" * 78)
print("三、机检副本 txt 与 md 逐章 sha256")
print("=" * 78)
for i in range(1, 7):
    md = os.path.join(ROOT, "01-正文", f"第{i:02d}章.md")
    tx = os.path.join(TXT, f"第{i:02d}章.txt")
    if not os.path.exists(tx):
        print(f"Ch.{i}: txt 缺失")
        continue
    a, b = sha256(md), sha256(tx)
    print(f"Ch.{i}: {a[:12]}  {b[:12]}  {'一致' if a == b else '!!! 不一致'}")

print()
print("=" * 78)
print("四、倒计时链条读数（按出现顺序）")
print("=" * 78)
for i in range(1, 7):
    p = os.path.join(ROOT, "01-正文", f"第{i:02d}章.md")
    txt = open(p, encoding="utf-8").read()
    hits = re.findall(r'[\u4e00-\u9fff]*(?:[\d,]+\s*(?:小时|分|天)|不足\s*\d+\s*小时)[^\n]{0,8}', txt)
    hits = [h for h in hits if any(k in h for k in ("剩余", "还剩", "小时", "天"))]
    print(f"Ch.{i}: {hits}")

print()
print("=" * 78)
print("五、正文禁用项扫描")
print("=" * 78)
ban = {
    "收院": r'收院', "西下院": r'西下院',
    "禁用句-第一步已完成": r'第一步.{0,4}已完成',
    "md粗体": r'\*\*', "md标题": r'^#{1,6}\s',
    "已清零现代词": r'意识到|整个过程|反应过来|表情',
}
for i in range(2, 7):
    p = os.path.join(ROOT, "01-正文", f"第{i:02d}章.md")
    txt = open(p, encoding="utf-8").read()
    bad = [k for k, v in ban.items() if re.search(v, txt, flags=re.M)]
    print(f"Ch.{i}: {'干净' if not bad else '!!! ' + '、'.join(bad)}")

print()
print("=" * 78)
print("六、信息点抽查")
print("=" * 78)
def has(i, s):
    txt = open(os.path.join(ROOT, "01-正文", f"第{i:02d}章.md"), encoding="utf-8").read()
    return s in txt
checks = [
    (1, "天道法则残缺度99.8%"), (1, "他大手一挥：“执行！"),
    (3, "实现方式以实际为准"), (3, "不归本系统管"),
    (5, "它盖的是他填的那两个字：凡人"),
    (5, "待观察"),
]
for i, s in checks:
    print(f"Ch.{i} 「{s[:26]}」: {'在' if has(i, s) else '!!! 缺'}")
