"""공장과 어린이 놀이시설의 차이가 재는 물질, 시료의 수, 지역이 달라서 생긴 것인지 본다. 규칙은 결과를 보기 전에 정했다."""
import collections, csv, io, json, re
import numpy as np
from compare import ODD_ROWS
from count import HERE, LIMITS
from years import DIR, GROUPS, number

METALS = ('구리', '비소', '수은', '납', '6가크롬', '아연', '니켈')
TIMES = 1000

def read(year):
    """[이름, 공장인가, 시군구 코드, 줄 묶음, 금속 일곱의 값, 넘은 물질(카드뮴 빼고 모두)]"""
    raw = (DIR / f'{year}.raw').read_bytes()
    try: text = raw.decode('utf-8-sig')
    except UnicodeDecodeError: text = raw.decode('cp949', 'replace')
    for i, r in enumerate(csv.DictReader(io.StringIO(text))):
        if not r.get('지점명칭') or (year == 2024 and i in ODD_ROWS): continue
        kind = next((g for g in ('공장', '어린이 놀이시설') if re.search(GROUPS[g], r['목적'])), None)
        if not kind: continue
        v = {n: number(next((x for k, x in r.items() if k and k.startswith(n)), None)) for n in METALS}
        yield r['지점명칭'].strip(), kind == '공장', (r.get('지점표준코드') or '')[:5], i // 100, v

def sites(first=False):
    """한 해의 한 곳을 한 줄로. 일곱 금속을 모두 잰 시료만 쓴다."""
    out = {}
    for y in range(2010, 2025):
        for name, plant, code, block, v in read(y):
            if any(x is None for x in v.values()): continue
            hit = any(v[n] > LIMITS[n][0] for n in METALS)
            k = (y, name, plant)
            if k not in out: out[k] = [hit, (y, code) if len(code) == 5 else None, (y, block)]
            elif not first: out[k][0] |= hit
    return [(k[1], k[2], *v) for k, v in out.items()]

def compare(rows, cell):
    """(차이, 95% 범위, 공장 [곳, 넘음], 놀이시설 [곳, 넘음]). 수는 견줄 짝이 있는 칸만 센다."""
    ids, cells = {}, {}
    g = np.array([ids.setdefault(r[0], len(ids)) for r in rows])
    c = np.array([cells.setdefault(cell(r), len(cells)) for r in rows]) * 2 + np.array([0 if r[1] else 1 for r in rows])
    hit = np.array([r[2] for r in rows])
    def once(times):
        w = times[g]
        n = np.bincount(c, w, 2 * len(cells)).reshape(-1, 2); x = np.bincount(c[hit], w[hit], 2 * len(cells)).reshape(-1, 2)
        ok = (n > 0).all(1); n, x = n[ok], x[ok]; m = n.prod(1) / n.sum(1)
        return (m * (x[:, 0] / n[:, 0] - x[:, 1] / n[:, 1])).sum() / m.sum(), n.sum(0), x.sum(0)
    d, n, x = once(np.ones(len(ids)))
    rnd = np.random.default_rng(1)
    s = np.sort([once(np.bincount(rnd.integers(len(ids), size=len(ids)), minlength=len(ids)))[0] for _ in range(TIMES)])
    pair = lambda i: [int(n[i]), int(x[i])]
    return [round(100 * d, 1), [round(100 * s[int(TIMES * q)], 1) for q in (.025, .975)], pair(0), pair(1)]

def main():
    a, one = sites(), sites(True)
    coded = [r for r in a if r[3]]
    return {'금속 일곱': compare(a, lambda r: 0), '첫 시료만': compare(one, lambda r: 0),
            '같은 시군구': compare(coded, lambda r: r[3]), '가까운 줄': compare(a, lambda r: r[4])}

if __name__ == '__main__':
    out = main()
    (HERE / 'data/fair.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for k, v in out.items(): print(k, v)
