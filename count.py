"""2024년 토양오염실태조사 원자료를 별표 3의 우려기준으로 세어 땅의 종류별로 묶는다."""
import csv, collections, math
from pathlib import Path
HERE = Path(__file__).parent
# 토양환경보전법 시행규칙 별표 3 (1, 2, 3지역). 불소만 2025.8.7. 개정 앞뒤가 다르다.
LIMITS = {'카드뮴': (4, 10, 60), '구리': (150, 500, 2000), '비소': (25, 50, 200), '수은': (4, 10, 20),
          '납': (200, 400, 700), '6가크롬': (5, 15, 40), '아연': (300, 600, 2000), '니켈': (100, 200, 500),
          '불소': (400, 400, 800), '유기인': (10, 10, 30), '폴리클로리네이티드비페닐': (1, 4, 12),
          '시안': (2, 2, 120), '페놀류': (4, 4, 20), '벤젠': (1, 1, 3), '톨루엔': (20, 20, 60),
          '에틸벤젠': (50, 50, 340), '크실렌': (15, 15, 45), '석유계총탄화수소': (500, 800, 2000),
          '트리클로로에틸렌': (8, 8, 40), '테트라클로로에틸렌': (4, 4, 25), '벤조(a)피렌': (0.7, 2, 7),
          '12디클로로에탄': (5, 7, 70)}
FLUORINE_NEW = (800, 1300, 2000)

def load(path=HERE / 'work/vol/15051962.raw'):
    return list(csv.DictReader(path.read_bytes().decode('cp949').splitlines()))

def exceeded(row, fluorine=None):
    zone = int(row['지역'].split('지역')[0][-1]) - 1
    out = []
    for name, lim in LIMITS.items():
        if name == '불소' and fluorine: lim = fluorine
        col = next(k for k in row if k.startswith(name))
        if row[col].strip() and float(row[col]) > lim[zone]: out.append(name)
    return out

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = p + z*z/2/n; h = z*math.sqrt(p*(1-p)/n + z*z/4/n/n)
    return (c-h)/d, (c+h)/d

def sites(rows, key=lambda r: (r['지점명칭'], r['목적']), fluorine=None):
    s = collections.defaultdict(set)
    for r in rows: s[key(r)].update(exceeded(r, fluorine))
    return s

if __name__ == '__main__':
    rows = load()
    for label, key in (('이름+목적', lambda r: (r['지점명칭'], r['목적'])),
                       ('이름+목적+면적', lambda r: (r['지점명칭'], r['목적'], r['면적(제곱미터)']))):
        s = sites(rows, key); n = collections.Counter(k[1] for k in s); x = collections.Counter(k[1] for k, v in s.items() if v)
        print('##', label, len(s), sum(x.values()), '| 새 불소 기준', sum(1 for v in sites(rows, key, FLUORINE_NEW).values() if v))
        for t, m in n.most_common():
            lo, hi = wilson(x[t], m); print(f'{t}: {x[t]}/{m} {x[t]/m:.1%} ({lo:.1%}~{hi:.1%})')
        print(collections.Counter(p for v in s.values() for p in v).most_common())
        by = collections.defaultdict(collections.Counter)
        for k, v in s.items():
            for p in v: by[k[1]][p] += 1
        for t, c in by.items(): print('  ', t, dict(c))
