"""지점 이름 없이 종류별 합계만 data/result.json에 적는다."""
import collections, json
from compare import samples, over
from count import HERE, wilson
def summary():
    out = {}
    for year in (2010, 2024):
        s = collections.defaultdict(lambda: [set(), set(), 0]); own = year == 2024
        for key, v, z in samples(year):
            s[key][1] |= over(v, 0, True)
            if own: s[key][0] |= over(v, z, True); s[key][2] = z + 1
        def row(q):
            r = {'n': len(q)}
            for name, i in (('own', 0), ('strict', 1)):
                if i == 0 and not own: continue
                r[name] = sum(1 for x in q if x[i] - {'카드뮴'}); r[name + '_cd'] = sum(1 for x in q if x[i])
            r['ci'] = [round(100 * c, 1) for c in wilson(r['strict'], r['n'])]
            return r
        kinds = collections.Counter(k[1] for k in s)
        out[year] = {t: row([x for k, x in s.items() if k[1] == t]) for t, m in kinds.most_common() if m >= 50}
        if own: out['zones'] = {z: row([x for x in s.values() if x[2] == z]) for z in (1, 2, 3)}
    return out
if __name__ == '__main__':
    r = json.loads(json.dumps(summary())); (HERE / 'data/result.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    for a in r:
        for t, x in r[a].items(): print(a, t, x, f"{x['strict']/x['n']:.1%}", f"{x['own']/x['n']:.1%}" if 'own' in x else '')
