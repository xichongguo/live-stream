#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
migu_lnss.py — 启动自动生成 mig.m3u8 到本地目录，同时保留 Flask 解析服务
咪咕视频直播（大陆版，develop202 算法）
"""

import os
import re
import json
import time
import random
import hashlib
import html as _html
from datetime import datetime
from urllib.parse import urlparse, quote

import requests
from flask import Flask, request, Response

app = Flask(__name__)

ACCESS_TOKEN = '322936015478592488'
CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.migu_lnss_cache.json')
M3U8_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mig.m3u8")

try:
    requests.packages.urllib3.disable_warnings()
except Exception:
    pass

CHANNELS = {
    # 央视
    '1':  {'name': 'CCTV-1综合',        'pid': '608807420', 'group': '央视'},
    '2':  {'name': 'CCTV-2财经',        'pid': '631780532', 'group': '央视'},
    '3':  {'name': 'CCTV-3综艺',        'pid': '624878271', 'group': '央视'},
    '4':  {'name': 'CCTV-4中文国际',     'pid': '631780421', 'group': '央视'},
    '5':  {'name': 'CCTV-5体育',        'pid': '641886683', 'group': '央视'},
    '6':  {'name': 'CCTV-5+体育赛事',    'pid': '641886773', 'group': '央视'},
    '7':  {'name': 'CCTV-6电影',        'pid': '624878396', 'group': '央视'},
    '8':  {'name': 'CCTV-7国防军事',     'pid': '673168121', 'group': '央视'},
    '9':  {'name': 'CCTV-8电视剧',       'pid': '624878356', 'group': '央视'},
    '10': {'name': 'CCTV-9纪录',        'pid': '673168140', 'group': '央视'},
    '11': {'name': 'CCTV-10科教',       'pid': '624878405', 'group': '央视'},
    '12': {'name': 'CCTV-11戏曲',       'pid': '667987558', 'group': '央视'},
    '13': {'name': 'CCTV-12社会与法',    'pid': '673168185', 'group': '央视'},
    '14': {'name': 'CCTV-13新闻',       'pid': '608807423', 'group': '央视'},
    '15': {'name': 'CCTV-14少儿',       'pid': '624878440', 'group': '央视'},
    '16': {'name': 'CCTV-15音乐',       'pid': '673168223', 'group': '央视'},
    '17': {'name': 'CCTV-17农业农村',     'pid': '673168256', 'group': '央视'},
    '18': {'name': 'CCTV发现之旅',       'pid': '624878970', 'group': '央视'},
    '19': {'name': 'CCTV老故事',        'pid': '884121956', 'group': '央视'},
    '20': {'name': 'CCTV中学生',        'pid': '708869532', 'group': '央视'},
    '21': {'name': 'CGTN纪录',          'pid': '609006487', 'group': '央视'},
    '22': {'name': 'CCTV西班牙语',      'pid': '609006450', 'group': '央视'},
    '23': {'name': 'CCTV法语',          'pid': '609006476', 'group': '央视'},
    '24': {'name': 'CCTV阿拉伯语',      'pid': '609154345', 'group': '央视'},
    '25': {'name': 'CCTV俄语',          'pid': '609006446', 'group': '央视'},
    '26': {'name': 'CHC影迷电影',       'pid': '952383261', 'group': '央视'},
    # 卫视
    '27': {'name': '东方卫视',          'pid': '651632648', 'group': '卫视'},
    '28': {'name': '江苏卫视',          'pid': '623899368', 'group': '卫视'},
    '29': {'name': '广东卫视',          'pid': '608831231', 'group': '卫视'},
    '30': {'name': '北京卫视',          'pid': '630287636', 'group': '卫视'},
    '31': {'name': '辽宁卫视',          'pid': '630291707', 'group': '卫视'},
    '32': {'name': '河北卫视',          'pid': '962042070', 'group': '卫视'},
    '33': {'name': '江西卫视',          'pid': '783847495', 'group': '卫视'},
    '34': {'name': '河南卫视',          'pid': '790187291', 'group': '卫视'},
    '35': {'name': '陕西卫视',          'pid': '738910838', 'group': '卫视'},
    '36': {'name': '大湾区卫视',        'pid': '608917627', 'group': '卫视'},
    '37': {'name': '湖北卫视',          'pid': '947472496', 'group': '卫视'},
    '38': {'name': '吉林卫视',          'pid': '947472500', 'group': '卫视'},
    '39': {'name': '青海卫视',          'pid': '947472506', 'group': '卫视'},
    '40': {'name': '东南卫视',          'pid': '849116810', 'group': '卫视'},
    '41': {'name': '海南卫视',          'pid': '947472502', 'group': '卫视'},
    '42': {'name': '海峡卫视',          'pid': '849119120', 'group': '卫视'},
    '43': {'name': '中国农林卫视',      'pid': '956904896', 'group': '卫视'},
    '44': {'name': '兵团卫视',          'pid': '956923145', 'group': '卫视'},
    '45': {'name': '宁夏卫视',          'pid': '738910535', 'group': '卫视'},
    '46': {'name': '三沙卫视',          'pid': '961023778', 'group': '卫视'},
    '47': {'name': '黑龙江卫视',        'pid': '738906901', 'group': '卫视'},
    # 地方
    '48': {'name': '上海新闻综合',      'pid': '651632657', 'group': '地方'},
    '49': {'name': '上海第一财经',      'pid': '608780988', 'group': '地方'},
    '50': {'name': '南京新闻综合频道',  'pid': '838109047', 'group': '地方'},
    '51': {'name': '南京教科频道',      'pid': '838153729', 'group': '地方'},
    '52': {'name': '南京十八频道',      'pid': '838151753', 'group': '地方'},
    '53': {'name': '江苏城市频道',      'pid': '626064714', 'group': '地方'},
    '54': {'name': '江苏国际',          'pid': '626064674', 'group': '地方'},
    '55': {'name': '江苏教育',          'pid': '628008321', 'group': '地方'},
    '56': {'name': '江苏影视频道',      'pid': '626064697', 'group': '地方'},
    '57': {'name': '江苏综艺频道',      'pid': '626065193', 'group': '地方'},
    '58': {'name': '公共新闻频道',      'pid': '626064693', 'group': '地方'},
    '59': {'name': '优漫卡通频道',      'pid': '626064703', 'group': '地方'},
    '60': {'name': '盐城新闻综合',      'pid': '639731825', 'group': '地方'},
    '61': {'name': '淮安新闻综合',      'pid': '639731826', 'group': '地方'},
    '62': {'name': '泰州新闻综合',      'pid': '639731818', 'group': '地方'},
    '63': {'name': '连云港新闻综合',    'pid': '639731715', 'group': '地方'},
    '64': {'name': '宿迁新闻综合',      'pid': '639731832', 'group': '地方'},
    '65': {'name': '徐州新闻综合',      'pid': '639731747', 'group': '地方'},
    '66': {'name': '南通新闻综合',      'pid': '955227985', 'group': '地方'},
    '67': {'name': '宜兴新闻综合',      'pid': '955227996', 'group': '地方'},
    '68': {'name': '溧水新闻综合',      'pid': '639737327', 'group': '地方'},
    '69': {'name': '镇江新闻综合',      'pid': '639731783', 'group': '地方'},
    '70': {'name': '陕西银龄频道',      'pid': '956909362', 'group': '地方'},
    '71': {'name': '陕西都市青春频道',  'pid': '956909358', 'group': '地方'},
    '72': {'name': '陕西体育休闲频道',  'pid': '956909356', 'group': '地方'},
    '73': {'name': '陕西秦腔频道',      'pid': '956909303', 'group': '地方'},
    '74': {'name': '陕西新闻资讯频道',  'pid': '956909289', 'group': '地方'},
    '75': {'name': '财富天下',          'pid': '956923159', 'group': '地方'},
    '76': {'name': '广东珠江',          'pid': '639731952', 'group': '地方'},
    '77': {'name': '广东影视',          'pid': '614961829', 'group': '地方'},
    '78': {'name': '嘉佳卡通',          'pid': '614952364', 'group': '地方'},
    # 轮播
    '79': {'name': '红色轮播台',        'pid': '713600957', 'group': '轮播'},
    '80': {'name': '新片放映厅',        'pid': '619495952', 'group': '轮播'},
    '81': {'name': '经典香港电影',      'pid': '625703337', 'group': '轮播'},
    '82': {'name': '军事迷必看大片',    'pid': '617432318', 'group': '轮播'},
    '83': {'name': '咪咕24小时体育台',  'pid': '654102378', 'group': '轮播'},
    '84': {'name': '新动力量创一流',    'pid': '713589837', 'group': '轮播'},
}

SELF_NAME = os.path.basename(__file__)


def md5_hex(text):
    return hashlib.md5(text.encode('utf-8')).hexdigest()


def now_ms():
    return int(time.time() * 1000)


def fetch_url(url, headers=None, follow=True, timeout=15):
    headers = headers or []
    hmap = {}
    for kv in headers:
        if ':' in kv:
            k, v = kv.split(':', 1)
            hmap[k.strip()] = v.strip()
    resp_headers = {}
    error = ''
    code = 0
    ctype = ''
    body = ''
    try:
        r = requests.get(url, headers=hmap, allow_redirects=follow,
                         timeout=(8, timeout), verify=False)
        code = int(r.status_code)
        body = r.text
        ctype = r.headers.get('Content-Type', '') or ''
        for k, v in r.headers.items():
            resp_headers[k.lower()] = v.strip()
    except Exception as e:
        error = str(e)
    return {'code': code, 'body': body, 'type': ctype, 'error': error, 'headers': resp_headers}


def migu_api_url(pid):
    t = str(now_ms())
    v = '2600034600'
    cid = md5_hex(str(now_ms()))
    h = [
        'AppVersion: ' + v,
        'TerminalId: android',
        'X-UP-CLIENT-CHANNEL-ID: ' + v + '-99000-201600010010028',
        'ClientId: ' + cid,
    ]
    if pid != '641886683' and pid != '641886773':
        h.append('appCode: miguvideo_default_android')
    salt = ('%06d' % random.randint(0, 999999)) + '25'
    inner = md5_hex(t + pid + v[0:8])
    sign = md5_hex(inner + '2cac4f2c6c3346a5b34e085725ef7e33migu' + salt[0:4])
    u = ('https://play.miguvideo.com/playurl/v1/play/playurl?sign=' + sign
         + '&rateType=3&contId=' + pid + '&timestamp=' + t + '&salt=' + salt
         + '&flvEnable=true&super4k=true&h265N=true&4kvivid=true&2Kvivid=true&vivid=2')
    return u, h


def dd_calcu(pu_data, pid):
    keys = 'cdabyzwxkl'
    dd = ''
    n = len(pu_data)
    for i in range(n // 2):
        dd += pu_data[n - i - 1] + pu_data[i]
        if i == 1:
            dd += 'v'
        if i == 2:
            dd += keys[int(datetime.now().strftime('%Y%m%d')[2])]
        if i == 3:
            dd += keys[int(pid[6])]
        if i == 4:
            dd += 'a'
    return dd


def migu_resolve(pid):
    u, h = migu_api_url(pid)
    res = fetch_url(u, h)
    try:
        j = json.loads(res['body'])
    except Exception:
        return None
    try:
        url = j['body']['urlInfo']['url']
    except Exception:
        return None
    m = re.search(r'&puData=([^&]+)', url)
    if not m:
        return None
    url += '&ddCalcu=' + dd_calcu(m.group(1), pid) + '&sv=10004&ct=android'
    for _ in range(6):
        res = fetch_url(url, ['User-Agent: MiguVideo/6.2.30'], follow=False)
        if res['code'] != 302:
            return url
        loc = str(res['headers'].get('location', '') or '')
        if loc == '' or loc.startswith('http://bofang'):
            return url
        url = loc
    return url


def m3u8_body(body):
    if not isinstance(body, str) or body == '':
        return None
    t = body.lstrip('\ufeff \t\r\n')
    return t if t.upper().startswith('#EXTM3U') else None


def resolve_url(base, relative):
    if re.match(r'^https?://', relative, re.I):
        return relative
    p = urlparse(base)
    root = (p.scheme or 'http') + '://' + (p.netloc or '')
    if relative and relative[0] == '/':
        return root + relative
    path = re.sub(r'[^/]*$', '', p.path or '/') + relative
    return root + path


def rewrite_absolute(body, base_url):
    out = ''
    for line in body.split('\n'):
        line = line.strip()
        if line == '' or line[0] == '#':
            m = re.search(r'URI="([^"]+)"', line)
            if m:
                line = line.replace(m.group(1), resolve_url(base_url, m.group(1)))
            out += line + '\n'
        else:
            out += resolve_url(base_url, line) + '\n'
    return out


def send_playlist(output):
    return Response(output, mimetype='application/vnd.apple.mpegurl',
                    headers={'Cache-Control': 'no-store',
                             'Access-Control-Allow-Origin': '*'})


def upstream_fail(code):
    code = code if code > 0 else 502
    msg = ('upstream %d' % code) if code > 0 else 'upstream unreachable'
    return Response(msg, status=code, mimetype='text/plain')


def cache_read(pid, ttl):
    try:
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            j = json.load(f)
    except Exception:
        j = None
    e = j.get(pid) if isinstance(j, dict) else None
    if isinstance(e, dict) and e.get('u') and (time.time() - int(e.get('t', 0))) < ttl:
        return str(e['u'])
    return ''


def cache_write(pid, url):
    try:
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            j = json.load(f)
    except Exception:
        j = {}
    if not isinstance(j, dict):
        j = {}
    j[pid] = {'u': url, 't': int(time.time())}
    try:
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            f.write(json.dumps(j))
    except Exception:
        pass


def generate_local_mig():
    """启动时生成 mig.m3u8，固定用 127.0.0.1:5000 地址"""
    base = "http://127.0.0.1:5000/"
    out = "#EXTM3U\n"
    for cid, ch in CHANNELS.items():
        out += f'#EXTINF:-1 tvg-id="{cid}" group-title="{ch["group"]}",{ch["name"]}\n'
        out += f'{base}?id={cid}&token={quote(ACCESS_TOKEN)}\n'
    with open(M3U8_OUT, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"✅ 已生成：{M3U8_OUT}")


@app.route('/')
def handler():
    is_loopback = request.remote_addr in ('127.0.0.1', '::1', '::ffff:127.0.0.1')
    token_ok = request.args.get('token') == ACCESS_TOKEN
    want_list = ('list' in request.args) or ('id' not in request.args)

    if want_list and (is_loopback or token_ok):
        forwarded_https = request.headers.get('X-Forwarded-Proto', '')
        scheme = 'https' if (request.is_secure or forwarded_https == 'https') else 'http'
        host = request.host or '127.0.0.1'
        script = request.path or ('/' + SELF_NAME)
        self_base = scheme + '://' + host + script
        out = "#EXTM3U\n"
        for cid, ch in CHANNELS.items():
            out += ('#EXTINF:-1 tvg-id="%s" group-title="%s",%s\n'
                    % (_html.escape(ch['name'], quote=True), ch['group'], ch['name']))
            out += self_base + '?id=' + cid + '&token=' + quote(ACCESS_TOKEN) + '\n'
        return send_playlist(out)

    if not token_ok:
        return Response('403 Forbidden - 未授权访问', status=403, mimetype='text/plain')

    cid = (request.args.get('id') or '').strip()
    if cid not in CHANNELS:
        return Response('404 - 频道不存在，可用ID: 1-%d' % len(CHANNELS),
                        status=404, mimetype='text/plain')
    pid = CHANNELS[cid]['pid']

    cached = cache_read(pid, 900)
    if cached != '':
        res = fetch_url(cached)
        m3u8 = m3u8_body(res['body'])
        if m3u8 is not None and not re.search(r'#EXT-X-STREAM-INF', m3u8, re.I):
            return send_playlist(rewrite_absolute(m3u8, cached))

    final = migu_resolve(pid)
    if final is None:
        return upstream_fail(502)

    res = fetch_url(final)
    m3u8 = m3u8_body(res['body'])
    if m3u8 is None:
        return upstream_fail(res['code'])

    playlist_base = final
    if re.search(r'#EXT-X-STREAM-INF', m3u8, re.I):
        best_url = ''
        best_bw = 0
        cur_bw = 0
        for line in m3u8.split('\n'):
            line = line.strip()
            m = re.search(r'BANDWIDTH=(\d+)', line)
            if m:
                cur_bw = int(m.group(1))
            elif line != '' and line[0] != '#':
                if cur_bw >= best_bw:
                    best_bw = cur_bw
                    best_url = resolve_url(final, line)
                cur_bw = 0
        if best_url != '':
            playlist_base = best_url
            res = fetch_url(best_url)
            m3u8 = m3u8_body(res['body'])
            if m3u8 is None:
                return upstream_fail(res['code'])

    cache_write(pid, playlist_base)
    return send_playlist(rewrite_absolute(m3u8, playlist_base))


if __name__ == '__main__':
    generate_local_mig()
    app.run(host='127.0.0.1', port=5000, threaded=True)
