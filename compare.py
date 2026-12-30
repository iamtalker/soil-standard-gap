"""모든 땅에 가장 엄한 1지역 기준을 대면 몇 곳이 넘는지 2010년과 2024년을 각각 센다."""
import collections, json, statistics as st
from count import LIMITS, FLUORINE_NEW, load, sites, exceeded, wilson, HERE
# 2024년 자료의 이 줄들은 경기도 시료다. 아연의 60%(469개 중 282개)가 10 mg/kg 미만인데,
# 다른 시도에서는 0.3%(2,330개 중 6개)다. 입력이나 단위의 문제로 보여 뺀다. 까닭은 확인하지 못했다.
ODD_ROWS = range(900, 1455)
def over(vals, zone, fnew):
    return {n for n, v in vals.items() if v is not None and v > (FLUORINE_NEW if n == '불소' and fnew else LIMITS[n])[zone]}
def samples(year, keep_odd=False):
    if year == 2024:
        for i, r in enumerate(load()):
            if i in ODD_ROWS and not keep_odd: continue
            v = {n: (float(x) if (x := r[next(k for k in r if k.startswith(n))].strip()) else None) for n in LIMITS}
            yield (r['지점명칭'], r['목적']), v, int(r['지역'].split('지역')[0][-1]) - 1
    else:
        for r in json.loads((HERE / 'work/2010.json').read_text(encoding='utf-8')):
            yield (' '.join(r['글'].split()[:-2]), r['종류']), {n: r.get(n) for n in LIMITS}, None
def table(year, fnew=True, skip=()):
    s = collections.defaultdict(set)
    for key, v, _ in samples(year): s[key] |= over(v, 0, fnew) - set(skip)
    n = collections.Counter(k[1] for k in s); out = {}
    for t, m in n.most_common():
        hit = [v for k, v in s.items() if k[1] == t and v]
        out[t] = (len(hit), m, collections.Counter(p for v in hit for p in v).most_common(4))
    return out
if __name__ == '__main__':
    for y in (2010, 2024):
        for label, kw in (('개정 불소 기준', {}), ('옛 불소 기준', {'fnew': False}), ('카드뮴 빼고', {'skip': ('카드뮴',)})):
            print('##', y, label)
            for t, (x, m, c) in table(y, **kw).items():
                if m >= 50: lo, hi = wilson(x, m); print(f'  {t}: {x}/{m} {x/m:.1%} ({lo:.1%}~{hi:.1%}) {c if not kw else ""}')
    print('## 2024년, 지금 기준 지역별: 제 기준 초과 / 1지역 기준 초과 / 카드뮴 빼고')
    a = collections.defaultdict(lambda: [set(), set(), set(), 0])
    for key, v, z in samples(2024):
        s = a[(z + 1, key)]; s[0] |= over(v, z, True); s[1] |= over(v, 0, True); s[2] |= over(v, 0, True) - {'카드뮴'}
    for z in (1, 2, 3):
        q = [s for (zz, _), s in a.items() if zz == z]; print(z, '지역', len(q), [f'{sum(1 for s in q if s[i])} ({sum(1 for s in q if s[i])/len(q):.1%})' for i in (0, 1, 2)])
    # 2010년 최대값을 보고서의 표와 맞춤
    m = collections.defaultdict(float)
    for _, v, _ in samples(2010):
        for k, x in v.items(): m[k] = max(m[k], x or 0)
    print(dict(m))
