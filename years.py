"""2010~2024년 원자료(공공데이터포털의 지금 파일과 지난 파일)를 같은 방법으로 세어 data/years.json에 적는다.

받기까지 하려면: python years.py fetch
"""
import collections, concurrent.futures, csv, io, json, re, sys, urllib.parse
from compare import ODD_ROWS, over
from count import HERE, LIMITS

DIR = HERE / 'work/years'
# 해마다 조금씩 다른 이름을 묶는다. '공장폐수 유입지역'과 2010년에만 있는 매립지역은 넣지 않는다
GROUPS = {'공장': '공업지역|산업단지 및', '교통 시설': '교통', '폐기물': '폐기물 ?(적치|처리)', '고철·원광석': '고철', '어린이 놀이시설': '놀이'}

def fetch():
    from fetch import S, get
    DIR.mkdir(parents=True, exist_ok=True)
    paths = json.loads(get('https://infuser.odcloud.kr/oas/docs?namespace=15051962/v1'))['paths']
    def one(item):
        pk, year = item[0].split('/')[-1], item[1]['get']['summary'][-8:-4]
        j = json.loads(get(f'{S}/tcs/dss/selectFileDataDownload.do?' + urllib.parse.urlencode({'publicDataPk': '15051962', 'publicDataDetailPk': pk})))
        (DIR / f'{year}.raw').write_bytes(get(f'{S}/cmm/cmm/fileDownload.do?' + urllib.parse.urlencode(
            {'atchFileId': j['atchFileId'], 'fileDetailSn': j['fileDetailSn'], 'dataNm': j['dataSetFileDetailInfo']['dataNm']})))
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        list(ex.map(one, paths.items()))

def number(x):
    try: return float((x or '').strip().replace(',', ''))
    except ValueError: return None

def rows(year):
    raw = (DIR / f'{year}.raw').read_bytes()
    try: text = raw.decode('utf-8-sig')
    except UnicodeDecodeError: text = raw.decode('cp949', 'replace')
    for i, r in enumerate(csv.DictReader(io.StringIO(text))):
        if not r.get('지점명칭') or (year == 2024 and i in ODD_ROWS): continue
        cols = {k.replace('1 2-', '12'): v for k, v in r.items() if k}
        vals = {n: number(next((v for k, v in cols.items() if k.startswith(n)), None)) for n in LIMITS}
        z = re.search('[123]', r['지역'] or '')
        yield r['지점명칭'].strip(), r['목적'].strip(), int(z[0]) if z else None, vals

def summary(year):
    s = collections.defaultdict(lambda: [set(), set(), None])
    for name, use, z, v in rows(year):
        x = s[name, use]; x[1] |= over(v, 0, True) - {'카드뮴'}
        if z: x[0] |= over(v, z - 1, True) - {'카드뮴'}; x[2] = z
    row = lambda q: [len(q), sum(bool(x[1]) for x in q)]
    out = {g: row([x for k, x in s.items() if re.search(w, k[1])]) for g, w in GROUPS.items()}
    z3 = [x for x in s.values() if x[2] == 3]
    # 3지역: [곳, 1지역 기준 초과, 지금 기준 초과]
    out['3지역'] = row(z3) + [sum(bool(x[0]) for x in z3)] if z3 else None
    return out

def low_zinc(year):
    """아연이 10 mg/kg 미만인 시료 비율이 가장 높은 100줄 구간(%). 2024년도 빼지 않고 본다."""
    raw = (DIR / f'{year}.raw').read_bytes()
    try: text = raw.decode('utf-8-sig')
    except UnicodeDecodeError: text = raw.decode('cp949', 'replace')
    R = list(csv.DictReader(io.StringIO(text))); k = next(c for c in R[0] if c and c.startswith('아연')); best = 0
    for i in range(0, len(R), 100):
        z = [x for r in R[i:i + 100] if (x := number(r[k])) is not None]
        if len(z) >= 30: best = max(best, round(100 * sum(x < 10 for x in z) / len(z)))
    return best

if __name__ == '__main__':
    if 'fetch' in sys.argv: fetch()
    out = {y: summary(y) | {'low_zinc': low_zinc(y)} for y in range(2010, 2025)}
    (HERE / 'data/years.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for y, x in out.items(): print(y, x['low_zinc'], {k: f'{v[1]}/{v[0]}={100*v[1]/v[0]:.1f}' + (f' own {v[2]}={100*v[2]/v[0]:.1f}' if len(v) > 2 else '') for k, v in x.items() if isinstance(v, list)})
