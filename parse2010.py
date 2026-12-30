"""2010년 토양오염실태조사 보고서 PDF 부록의 지점별 값을 좌표로 읽어 work/2010.json에 적는다.
쓰는 법: python parse2010.py <보고서.pdf>   (pymupdf 필요)"""
import collections, json, re, sys
from pathlib import Path
import pymupdf
# 칸은 순서가 아니라 가로 좌표로 정한다. 빈칸이 있는 줄에서 순서로 세면 값이 옆 칸으로 밀린다.
LEFT = dict(zip(['카드뮴', '구리', '비소', '수은', '납'], [417, 447, 477, 505, 532]))
RIGHT = dict(zip(['6가크롬', '아연', '니켈', '불소', '유기인', '폴리클로리네이티드비페닐', '시안', '페놀류', '벤젠', '톨루엔', '에틸벤젠',
         '크실렌', '석유계총탄화수소', '트리클로로에틸렌', '테트라클로로에틸렌', '벤조(a)피렌'],
         [60, 86, 117, 144, 174, 197, 216, 238, 258, 282, 306, 333, 360, 384, 408, 432]))
KINDS = {'공장 및 공업': '공장 및 공업지역', '공장폐수': '공장폐수 유입지역', '원광석': '원광석·고철 야적지역', '금속제련소': '금속제련소 주변지역',
         '폐기물 적치': '폐기물 적치·매립·소각 지역', '금속광산': '금속광산 주변지역', '교통관련': '교통관련시설지역', '사고발생': '사고발생·민원유발 지역',
         '기타 토지개발': '토지개발 등 지역', '공단주변': '공단주변 주거지역', '어린이': '어린이 놀이터지역'}
def rows(page):
    out = []
    for w in sorted(page.get_text('words'), key=lambda w: w[3]):
        if out and w[3] - out[-1][0] < 3: out[-1][1].append((w[0], w[2], w[4]))
        else: out.append([w[3], [(w[0], w[2], w[4])]])
    return [(y, sorted(a)) for y, a in out]
def num(t):
    t = t.replace(',', '')
    return float(t) if re.fullmatch(r'\d+(\.\d+)?', t) else None
def cells(row, cols):
    # PDF에 같은 줄이 겹쳐 찍힌 곳이 있어, 소수점이 있는 온전한 값을 먼저 고른다.
    best = {}
    for x0, x1, t in row:
        if num(t) is None: continue
        mid = (x0 + x1) / 2; name = min(cols, key=lambda c: abs(cols[c] - mid)); far = abs(cols[name] - mid)
        if far < 11: best[name] = min(best.get(name, (9, 99, 0)), (0 if '.' in t else 1, far, num(t)))
    return {c: best[c][2] if c in best else None for c in cols}
def main(pdf):
    doc = pymupdf.open(pdf); recs = []; bad = []
    for p in range(121, len(doc) - 1, 2):
        L = [(y, a) for y, a in rows(doc[p]) if re.fullmatch(r'\d+', a[0][2]) and len(a) > 6]
        R = [(y, a) for y, a in rows(doc[p + 1]) if y > 105 and len(a) >= 17 and a[0][2] != '조']
        for y, a in R:
            near = [l for l in L if abs(l[0] - y) < 3]
            if len(near) != 1: bad.append((p + 1, round(y), 'left')); continue
            l = near[0][1]
            rec = cells([w for w in l if w[0] > 405], LEFT) | cells([w for w in a if w[0] < 440], RIGHT)
            text = ' '.join(w[2] for w in l[1:] if w[0] < 405); rec['글'] = text; rec['연번'] = int(l[0][2])
            flat = text.replace(' ', ''); hit = [v for k, v in KINDS.items() if k.replace(' ', '') in flat[:24]]
            rec['종류'] = hit[0] if hit else '그 밖'
            recs.append(rec)
    return recs, bad
if __name__ == '__main__':
    recs, bad = main(sys.argv[1])
    out = Path(__file__).parent / 'work/2010.json'; out.write_text(json.dumps(recs, ensure_ascii=False), encoding='utf-8')
    print(len(recs), '줄, 못 읽은 줄', bad); print(collections.Counter(r['종류'] for r in recs).most_common())
    print('연번 빠짐', sorted(set(range(1, 3214)) - {r['연번'] for r in recs})[:20]); print(recs[0], recs[1500], sep='\n')
    print([r['글'] for r in recs if r['종류'] == '그 밖'][:60:6])
