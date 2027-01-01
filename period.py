"""합쳐서 센 두 결과(기준에서 끊김, 0.7배 선에서 공장과 놀이시설의 차이)가 세 시기에서 따로 세어도 같은지 본다.

기준은 세기 전에 정했다: 끊김은 시기마다 두 95% 범위가 겹치지 않을 것, 차이는 시기마다 2배를 넘을 것.
"""
import json
from count import HERE, LIMITS
from cut import edge
from fair import METALS, read
from years import rows

PERIODS = ((2012, 2015), (2016, 2019), (2020, 2024))

def main():
    out = {}
    for a, b in PERIODS:
        own, other, top = [], [], {}
        for y in range(a, b + 1):
            for name, _, z, v in rows(y):
                for n, x in v.items():
                    if not z or not x or n in ('카드뮴', '불소'): continue
                    own.append((name, x / LIMITS[n][z - 1]))
                    if z == 3 and LIMITS[n][0] != LIMITS[n][2]: other.append((name, x / LIMITS[n][0]))
            for name, plant, _, _, v in read(y):
                if None not in v.values(): top[y, name, plant] = max(top.get((y, name, plant), 0), max(v[n] / LIMITS[n][0] for n in METALS))
        line = [[len(q), sum(x > .7 for x in q)] for q in ([x for i, x in top.items() if i[2] == p] for p in (True, False))]
        out[f'{a}~{b}'] = {'own': edge(own), 'other': edge(other), 'line': line}
    return out

if __name__ == '__main__':
    d = main()
    (HERE / 'data/period.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for k, x in d.items():
        (n, a), (m, b) = x['line']
        print(k, '끊김', x['own'], round(x['own'][1] / x['own'][0], 2), '견줌', x['other'], round(x['other'][1] / x['other'][0], 2), f'0.7배: {a}/{n}={100*a/n:.1f}% {b}/{m}={100*b/m:.1f}% {a/n/(b/m):.1f}배')
