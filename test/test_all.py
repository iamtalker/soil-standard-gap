import json, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).parent.parent; sys.path.insert(0, str(ROOT))
import build, compare, count
D = json.loads((ROOT / 'data/result.json').read_text(encoding='utf-8'))
RAW = (ROOT / 'work/vol/15051962.raw').exists() and (ROOT / 'work/2010.json').exists()
class Limits(unittest.TestCase):
    def test_zone_changes_result(self):
        self.assertEqual(compare.over({'아연': 652.1}, 1, True), {'아연'}); self.assertEqual(compare.over({'아연': 652.1}, 2, True), set())
        self.assertEqual(compare.over({'아연': 300}, 0, True), set())
    def test_fluorine_change(self):
        self.assertEqual(compare.over({'불소': 500}, 0, True), set()); self.assertEqual(compare.over({'불소': 500}, 0, False), {'불소'})
    def test_stricter_zone_is_never_looser(self):
        for a, b, c in list(count.LIMITS.values()) + [count.FLUORINE_NEW]: self.assertTrue(a <= b <= c)
class Text(unittest.TestCase):
    def test_numbers_in_readme(self):
        t = (ROOT / 'README.md').read_text(encoding='utf-8')
        Y = json.loads((ROOT / 'data/years.json').read_text(encoding='utf-8')); self.assertEqual(len(Y), 15)
        for y, d in Y.items():
            for k in ('공장', '교통 시설', '폐기물', '고철·원광석', '어린이 놀이시설'): self.assertIn(f"{100*d[k][1]/d[k][0]:.1f}% ({d[k][1]}/{d[k][0]})", t)
            self.assertGreater(d['공장'][1] / d['공장'][0], 3 * d['어린이 놀이시설'][1] / d['어린이 놀이시설'][0])
        page = (ROOT / 'index.html').read_text(encoding='utf-8')
        for k, i in (('공장', 1), ('어린이 놀이시설', 1), ('3지역', 1), ('3지역', 2)):
            q = [100 * d[k][i] / d[k][0] for d in Y.values() if d[k]]; s = f'{min(q):.1f}~{max(q):.1f}%'
            self.assertIn(s, t); self.assertIn(s, page)
        self.assertEqual(max(d['low_zinc'] for y, d in Y.items() if y != '2024'), 12); self.assertGreater(Y['2024']['low_zinc'], 70)
        # 따로 짠 build.py의 2024년 합계와 같아야 한다
        for a, b in (('공장', '산업단지 및 공장지역'), ('어린이 놀이시설', '어린이 놀이시설지역')): self.assertEqual(Y['2024'][a], [D['2024'][b]['n'], D['2024'][b]['strict']])
        self.assertEqual(Y['2024']['3지역'], [890, 129, 8])
        z = D['zones']['3']; self.assertEqual((z['n'], z['own'], z['strict'], round(100*z['strict_cd']/z['n'], 1)), (890, 8, 129, 20.0))
class Fair(unittest.TestCase):
    F = json.loads((ROOT / 'data/fair.json').read_text(encoding='utf-8'))
    def test_every_check_holds(self):
        self.assertEqual(len(self.F), 4)
        for k, (d, (lo, hi), a, b) in self.F.items():
            self.assertTrue(8 < lo < d < hi, k); self.assertGreater(a[1] / a[0], 5 * b[1] / b[0])
    def test_numbers(self):
        page = (ROOT / 'index.html').read_text(encoding='utf-8'); t = (ROOT / 'README.md').read_text(encoding='utf-8')
        _, _, a, b = self.F['금속 일곱']; self.assertEqual((round(100*a[1]/a[0], 1), round(100*b[1]/b[0], 1)), (10.9, 1.0))
        self.assertIn('공장 10.9%, 놀이시설 1.0%', page); self.assertEqual(self.F['같은 시군구'][:2], [10.9, [8.8, 13.4]]); self.assertIn('8.8~13.4', page)
        for v in self.F.values(): self.assertIn(str(v[0]), t)
class Cut(unittest.TestCase):
    K = json.loads((ROOT / 'data/cut.json').read_text(encoding='utf-8'))
    def test_edge(self):
        import cut
        self.assertEqual(cut.edge([(1, .8), (1, .81), (2, 1), (2, 1.01), (3, 1.2), (3, 1.21)], 50)[:2], [2, 2])
    def test_resurvey_rule_does_not_explain(self):
        import cut
        self.assertEqual(cut.plain('㈜가나 다'), cut.plain('가나다(주)'))
        f = self.K['first']; self.assertEqual(f, [461, 65, [.11, .18]]); self.assertLess(f[2][1], self.K['other'][2][0])
        page = (ROOT / 'index.html').read_text(encoding='utf-8'); t = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('0.8~1.0배 461개, 1.0~1.2배 65개', page); self.assertIn('461개와 65개로 0.14(0.11~0.18)', t)
    def test_cut_only_at_own_limit(self):
        a, b = self.K['own'], self.K['other']
        self.assertEqual((a, b), ([905, 117, [.1, .16]], [1208, 732, [.55, .66]])); self.assertLess(a[2][1], b[2][0])  # 세기 전에 정한 기준
        self.assertEqual((sum(self.K['steps']['own'][3:5]), sum(self.K['steps']['other'][5:7])), (905, 732))
    def test_text(self):
        page = (ROOT / 'index.html').read_text(encoding='utf-8'); t = (ROOT / 'README.md').read_text(encoding='utf-8')
        for k in ('own', 'other'):
            for i, x in enumerate(self.K['steps'][k][2:7]): self.assertRegex(page, f'<td>(<strong>)?{x:,}(</strong>)?</td>')
        for x in self.K['lines'].values():
            a, b = (v[1] / v[0] for v in x.values()); self.assertIn(f'<td>{100*a:.1f}%</td><td>{100*b:.1f}%</td><td>{a/b:.1f}배</td>', page)
        for s in ('424개', '52개', '530개', '403개'): self.assertIn(s, page); self.assertIn(s, t)
        for s in ('18.9%', '5.9%', '3.2배', '11.4배'): self.assertIn(s, t)

class Period(unittest.TestCase):
    def test_both_findings_hold_in_every_period(self):
        P = json.loads((ROOT / 'data/period.json').read_text(encoding='utf-8')); K = json.loads((ROOT / 'data/cut.json').read_text(encoding='utf-8'))
        page = (ROOT / 'index.html').read_text(encoding='utf-8'); t = (ROOT / 'README.md').read_text(encoding='utf-8'); ratio = []
        for x in P.values():
            self.assertLess(x['own'][2][1], x['other'][2][0]); (n, a), (m, b) = x['line']; ratio.append(a / n / (b / m))  # 세기 전에 정한 기준
        self.assertGreater(min(ratio), 2)
        for k in ('own', 'other'):
            self.assertEqual([sum(x[k][i] for x in P.values()) for i in (0, 1)], K[k][:2])
            self.assertIn(', '.join(f'{x[k][1] / x[k][0]:.2f}' for x in P.values()), t)
        s = ', '.join(f'{r:.1f}배' for r in ratio); self.assertIn(s, page); self.assertIn(s, t)

@unittest.skipUnless(RAW, '원자료 없음')
class Raw(unittest.TestCase):
    def test_odd_rows_are_the_odd_ones(self):
        rows = count.load(); low = lambda q: (sum(1 for r in q if r['아연(mg_kg)'].strip() and float(r['아연(mg_kg)']) < 10), sum(1 for r in q if r['아연(mg_kg)'].strip()))
        self.assertEqual(low([r for i, r in enumerate(rows) if i in compare.ODD_ROWS]), (282, 469))
        self.assertEqual(low([r for i, r in enumerate(rows) if i not in compare.ODD_ROWS]), (6, 2330))
        self.assertEqual(len({(r['지점명칭'], r['목적']) for i, r in enumerate(rows) if i in compare.ODD_ROWS}), 297)
    def test_result_is_current(self): self.assertEqual(json.loads(json.dumps(build.summary())), D)
    def test_gyeonggi_announcement(self):
        got = {(r['목적'][:3], r[k]) for r in count.load() for n in count.exceeded(r) for k in r if k.startswith(n)}
        for x in (('폐기물', '652.1'), ('산업단', '5487'), ('교통관', '2218')): self.assertIn(x, got)
    def test_2010_against_report(self):
        rs = json.loads((ROOT / 'work/2010.json').read_text(encoding='utf-8')); self.assertEqual(len(rs), 3213)
        top = lambda k: max(r[k] or 0 for r in rs)
        for k, v in {'카드뮴': 432.5, '구리': 5591.33, '비소': 1689.906, '수은': 5.459, '납': 4375.5, '6가크롬': 10.5, '아연': 17492, '니켈': 311.378, '불소': 4357.5, '시안': 6.889}.items(): self.assertEqual(top(k), v)
    def test_official_count_of_old_and_new_limits(self):
        rows = count.load(); f = lambda n: sum(1 for v in count.sites(rows, fluorine=n).values() if v)
        self.assertEqual((f(None), f(count.FLUORINE_NEW)), (38, 30))
    def test_top_substance_is_zinc(self):
        for y in (2010, 2024):
            c = {}
            for _, (x, m, top) in compare.table(y, skip=('카드뮴',)).items():
                for p, n in top: c[p] = c.get(p, 0) + n
            self.assertEqual(max(c, key=c.get), '아연')


if __name__ == '__main__':
    unittest.main()
