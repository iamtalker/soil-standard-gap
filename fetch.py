"""2024년 원자료(공공데이터포털)와 2010년 보고서(e-나라지표)를 work/에 받는다."""
import json, re, urllib.parse, urllib.request
from pathlib import Path
WORK = Path(__file__).parent / 'work'
S = 'https://www.data.go.kr'
def get(u, ref=S + '/'):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Referer': ref}), timeout=90).read()
def portal(i):
    pk = re.search(r'publicDataDetailPk" value="([^"]+)', get(f'{S}/data/{i}/fileData.do').decode('utf-8', 'ignore'))[1]
    j = json.loads(get(f'{S}/tcs/dss/selectFileDataDownload.do?' + urllib.parse.urlencode({'publicDataPk': i, 'publicDataDetailPk': pk})))
    return get(f'{S}/cmm/cmm/fileDownload.do?' + urllib.parse.urlencode(
        {'atchFileId': j['atchFileId'], 'fileDetailSn': j['fileDetailSn'], 'dataNm': j['dataSetFileDetailInfo']['dataNm']}))
if __name__ == '__main__':
    (WORK / 'vol').mkdir(parents=True, exist_ok=True)
    (WORK / 'vol/15051962.raw').write_bytes(portal('15051962'))
    (WORK / 'r2010.pdf').write_bytes(get('https://www.index.go.kr/unity/potal/FileDown.do?id=2790&div=1&seq=7', 'https://www.index.go.kr/'))
