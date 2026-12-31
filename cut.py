"""기록이 자기 땅의 기준에서 끊기는지 보고, 끊김이 닿지 않는 낮은 선에서 공장과 놀이시설을 다시 견준다. 판정 기준은 세기 전에 정했다."""
import collections, json, random, re
from count import HERE, LIMITS
from fair import METALS, read
from years import rows

def edge(pairs, times=2000):
    """기준의 (0.8, 1.0]배, (1.0, 1.2]배인 값의 수와, 뒤를 앞으로 나눈 비율의 95% 범위. 같은 이름의 곳을 통째로 다시 뽑는다."""
    g = collections.defaultdict(lambda: [0, 0])
    for k, x in pairs:
        g[k][0] += .8 + 1e-7 < x <= 1 + 1e-7; g[k][1] += 1 + 1e-7 < x <= 1.2 + 1e-7
    q, rnd = [a for a in g.values() if any(a)], random.Random(1)
    s = sorted(sum(a[1] for a in z) / max(1, sum(a[0] for a in z)) for z in (rnd.choices(q, k=len(q)) for _ in range(times)))
    return [sum(a[0] for a in q), sum(a[1] for a in q), [round(s[int(times * p)], 2) for p in (.025, .975)]]

def plain(name):
    return re.sub(r'\(주\)|㈜|주식회사|\(유\)|\(구\)|[\s().,·\-]', '', name)

def main():
    since = {}                                # 이름이 자료에 처음 나온 해. 기준에 가까운 곳은 다음 해에 다시 조사하므로 따로 본다
    for y in range(2010, 2025):
        for name, *_ in rows(y): since.setdefault(plain(name), y)
    first = []
    own, other = [], []                       # 자기 땅의 기준으로 나눈 값, 3지역 땅의 값을 1지역 기준으로 나눈 것
    for y in range(2012, 2025):
        for name, _, z, v in rows(y):
            for n, x in v.items():
                if not z or not x or n in ('카드뮴', '불소'): continue
                own.append((name, x / LIMITS[n][z - 1]))
                if since[plain(name)] == y: first.append(own[-1])
                if z == 3 and LIMITS[n][0] != LIMITS[n][2]: other.append((name, x / LIMITS[n][0]))
    top = {}                                  # 한 해의 한 곳에서 금속 일곱 가지의 가장 높은 배수(1지역 기준)
    for y in range(2010, 2025):
        for name, plant, _, _, v in read(y):
            if None not in v.values(): top[y, name, plant] = max(top.get((y, name, plant), 0), max(v[n] / LIMITS[n][0] for n in METALS))
    kinds = {k: [x for i, x in top.items() if i[2] == p] for k, p in (('공장', True), ('놀이시설', False))}
    steps = lambda q: [sum(i / 10 < x <= (i + 1) / 10 for _, x in q) for i in range(5, 15)]
    return {'own': edge(own), 'other': edge(other), 'first': edge(first), 'steps': {'own': steps(own), 'other': steps(other)},
            'lines': {str(f): {k: [len(q), sum(x > f for x in q)] for k, q in kinds.items()} for f in (.5, .7, .9, 1)},
            'play': [sum(.9 < x <= 1 for x in kinds['놀이시설']), sum(1 < x <= 1.1 for x in kinds['놀이시설'])]}

if __name__ == '__main__':
    d = main()
    (HERE / 'data/cut.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(d)
    for f, x in d['lines'].items(): a, b = (v[1] / v[0] for v in x.values()); print(f, f'{100*a:.1f}% {100*b:.1f}% {a/b:.1f}배')
