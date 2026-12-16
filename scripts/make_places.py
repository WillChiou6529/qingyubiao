# -*- coding: utf-8 -*-
"""產生 vendor/places.json：全台鄉鎮市區、聚落地名、車站、山名（離線搜尋用）

資料來源：GeoNames 台灣地名檔（CC BY 4.0，https://www.geonames.org/）
用法：
  1. 下載 https://download.geonames.org/export/dump/TW.zip 解壓出 TW.txt
  2. python scripts/make_places.py <TW.txt 路徑>

輸出格式（為了檔案小）：
  c: 縣市名稱
  d: 鄉鎮市區 [縣市序號, 中文名, 英文名, 緯度, 經度]
  p: 其他地名 [中文名, 類型(1 車站, 2 聚落, 3 山), 所屬鄉鎮序號(-1 不明), 緯度, 經度, 英文名(車站才有)]
"""
import json, re, sys, os

COUNTY = {  # GeoNames admin2 代碼 → 縣市（排序＝北到南、離島最後）
    'KEE': '基隆市', 'TPE': '臺北市', 'TPQ': '新北市', 'TAO': '桃園市', 'HSQ': '新竹市', 'HSZ': '新竹縣',
    'MIA': '苗栗縣', 'TXG': '臺中市', 'CHA': '彰化縣', 'NAN': '南投縣', 'YUN': '雲林縣', 'CYI': '嘉義市',
    'CYQ': '嘉義縣', 'TNN': '臺南市', 'KHH': '高雄市', 'PIF': '屏東縣', 'ILA': '宜蘭縣', 'HUA': '花蓮縣',
    'TTT': '臺東縣', 'PEN': '澎湖縣', 'KIN': '金門縣', 'LIE': '連江縣',
}
CK = list(COUNTY)
CJK = re.compile('^[一-鿿]+$')
tw = lambda s: s.replace('台', '臺')


def zh_names(r):
    return [tw(a) for a in r[3].split(',') if CJK.match(a)]


def main(src, out):
    rows = [l.rstrip('\n').split('\t') for l in open(src, encoding='utf-8')]
    # 鄉鎮市區：別名裡優先取「區」，再來「市、鎮、鄉」（升格過的地方會同時有舊名）
    dist, dkey = [], {}
    for r in rows:
        if r[7] != 'ADM3' or r[11] not in COUNTY:
            continue
        zs = zh_names(r)
        pick = None
        for suf in '區市鎮鄉':
            c = [z for z in zs if z.endswith(suf) and len(z) >= 2]
            if c:
                pick = min(c, key=len); break
        if not pick:
            continue
        en = re.sub(r' (District|Township|City)$', '', r[2])
        dkey[r[11] + '.' + r[12]] = len(dist)
        dist.append([CK.index(r[11]), pick, en, round(float(r[4]), 4), round(float(r[5]), 4)])
    # 其他地名
    kinds = {'RSTN': 1, 'PPL': 2, 'PPLX': 2, 'PK': 3, 'MT': 3, 'PASS': 3}
    pl, seen = [], set()
    for r in rows:
        k = kinds.get(r[7])
        if not k:
            continue
        zs = zh_names(r)
        if not zs:
            continue
        nm = min(zs, key=len) if k != 1 else max(zs, key=len)
        if len(nm) < 2:
            continue
        di = dkey.get(r[11] + '.' + r[12], -1)
        # 和所屬鄉鎮同名的聚落（例如 三峽 vs 三峽區）不重複列
        if k == 2 and di >= 0 and dist[di][1].startswith(nm):
            continue
        lat, lon = round(float(r[4]), 4), round(float(r[5]), 4)
        key = (nm, round(lat, 2), round(lon, 2))
        if key in seen:
            continue
        seen.add(key)
        e = [nm, k, di, lat, lon]
        if k == 1:
            e.append(r[2])
        pl.append(e)
    pl.sort(key=lambda e: (e[1], e[0]))
    data = {'src': 'GeoNames (CC BY 4.0)', 'c': [COUNTY[c] for c in CK], 'd': dist, 'p': pl}
    s = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    open(out, 'w', encoding='utf-8', newline='').write(s)
    print('districts', len(dist), 'places', len(pl), 'bytes', len(s.encode()))


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, '..', 'vendor', 'places.json'))
