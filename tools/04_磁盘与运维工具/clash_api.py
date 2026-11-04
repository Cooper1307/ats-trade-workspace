# -*- coding: utf-8 -*-
"""Clash Verge Rev / mihomo 诊断工具（经 Windows 命名管道调用核心 API）。

背景：Clash Verge Rev 默认只开命名管道（external-controller-pipe），不开 TCP 控制端口，
普通 curl 连不上，本工具用来替代 GUI 手工点选排查。

用法（python 需 -X utf8）：
  python -X utf8 tools/04_磁盘与运维工具/clash_api.py status                 # 代理组当前选择
  python -X utf8 tools/04_磁盘与运维工具/clash_api.py list                   # 列出真实节点
  python -X utf8 tools/04_磁盘与运维工具/clash_api.py test [关键词]           # 全量/按关键词延迟测试（默认目标 gstatic）
  python -X utf8 tools/04_磁盘与运维工具/clash_api.py testurl <URL> [关键词]   # 指定任意 URL 做全节点连通测试
  python -X utf8 tools/04_磁盘与运维工具/clash_api.py tls <host|IP> [SNI]     # 经代理做 TLS 握手探测（可 IP+SNI 组合定位阻断层）
  python -X utf8 tools/04_磁盘与运维工具/clash_api.py probe <节点序号>        # 切到该节点真实请求一次并抓核心日志
  python -X utf8 tools/04_磁盘与运维工具/clash_api.py switch <组名> <节点名>   # 手动切换代理组
  python -X utf8 tools/04_磁盘与运维工具/clash_api.py raw GET /configs        # 任意 API 调用

设计要点：
- 密钥/管道名从 Clash Verge 的运行时 config.yaml 自动读取，无需硬编码。
- 节点用「序号」定位，避免命令行传中文/emoji 名称被编码破坏。
- 服务商爱在节点列表顶部塞「剩余流量/套餐到期」等假节点（信息节点），
  它们没有真实服务器，会污染自动选择结果，本工具默认过滤。
"""
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

APP_DIR = os.path.join(os.environ.get('APPDATA', ''), 'io.github.clash-verge-rev.clash-verge-rev')
TEST_URL = 'http://www.gstatic.com/generate_204'
INFO_PREFIX = ('剩余流量', '距离下次重置', '套餐到期', '发布页', '无法更新')
DEFAULT_GROUPS = ('魔法喵', '自动选择', '故障转移', 'GLOBAL')


def _read_cfg():
    """从运行时 config.yaml 读取命名管道与密钥。"""
    pipe, secret, log_dir = r'\\.\pipe\verge-mihomo', '', APP_DIR
    cfg = os.path.join(APP_DIR, 'config.yaml')
    try:
        with open(cfg, 'r', encoding='utf-8', errors='replace') as f:
            txt = f.read()
    except OSError:
        return pipe, secret, log_dir
    m = re.search(r'^external-controller-pipe:\s*(.+)$', txt, re.M)
    if m:
        # YAML 里写的就是 Windows 需要的 \\.\pipe\xxx 形式，不要再做转义替换
        pipe = m.group(1).strip().strip('"').strip("'")
    m = re.search(r'^secret:\s*(.+)$', txt, re.M)
    if m:
        secret = m.group(1).strip().strip('"').strip("'")
    log_dir = os.path.join(APP_DIR, 'logs', 'sidecar')
    return pipe, secret, log_dir


PIPE, SECRET, SIDECAR_DIR = _read_cfg()
LATEST_LOG = os.path.join(SIDECAR_DIR, 'sidecar_latest.log')


def api(path, method='GET', body=None, timeout=15):
    """对核心 API 发一次性 HTTP 请求（走命名管道，Connection: close）。"""
    req = ['%s %s HTTP/1.1' % (method, path),
           'Host: localhost',
           'Connection: close']
    if SECRET:
        req.append('Authorization: Bearer %s' % SECRET)
    req.append('Content-Type: application/json')
    data = b''
    if body is not None:
        data = json.dumps(body).encode('utf-8')
        req.append('Content-Length: %d' % len(data))
    payload = ('\r\n'.join(req) + '\r\n\r\n').encode('utf-8') + data

    with open(PIPE, 'r+b', buffering=0) as f:
        f.write(payload)
        chunks, deadline = [], time.time() + timeout
        while time.time() < deadline:
            try:
                c = f.read(65536)
            except OSError:
                break
            if not c:
                break
            chunks.append(c)
    raw = b''.join(chunks)
    head, _, pl = raw.partition(b'\r\n\r\n')
    status = head.split(b'\r\n', 1)[0].decode('utf-8', 'replace')
    if b'transfer-encoding: chunked' in head.lower():   # 手动解 chunked
        out, rest = b'', pl
        while True:
            i = rest.find(b'\r\n')
            if i < 0:
                break
            try:
                n = int(rest[:i].split(b';')[0], 16)
            except ValueError:
                break
            if n == 0:
                break
            out += rest[i + 2:i + 2 + n]
            rest = rest[i + 2 + n + 2:]
        pl = out
    return status, pl


def proxies():
    _, body = api('/proxies')
    return json.loads(body).get('proxies', {})


def real_nodes(allp=None):
    allp = allp or proxies()
    return [n for n, m in allp.items()
            if m.get('type', '').lower() == 'vless' and not n.startswith(INFO_PREFIX)]


def cmd_status():
    allp = proxies()
    for g in DEFAULT_GROUPS:
        d = allp.get(g)
        if d:
            print('组 %-6s %-9s 当前 -> %s' % (g, d.get('type'), d.get('now')))


def cmd_list(kw=None):
    nodes = real_nodes()
    for i, n in enumerate(nodes):
        if not kw or kw in n:
            print('%3d  %s' % (i, n))
    print('共 %d 个真实节点' % len(nodes))


def cmd_test(kw=None, target=None):
    tgt = target or TEST_URL
    nodes = real_nodes()
    todo = [(i, n) for i, n in enumerate(nodes) if not kw or kw in n]
    print('测试 %d 个节点（%s）...\n' % (len(todo), tgt))

    def delay(item):
        i, name = item
        q = urllib.parse.quote(name, safe='')
        url = '/proxies/%s/delay?timeout=5000&url=%s' % (q, urllib.parse.quote(tgt, safe=''))
        try:
            _, bd = api(url, timeout=20)
            j = json.loads(bd)
        except Exception as e:  # noqa
            return i, name, 'CONN_ERR %s' % e, None
        if 'delay' in j:
            return i, name, '%d ms' % j['delay'], j['delay']
        return i, name, j.get('message', '未知错误'), None

    res = []
    with ThreadPoolExecutor(max_workers=6) as ex:   # 并发过高会让命名管道报 Errno 22
        for r in ex.map(delay, todo):
            res.append(r)
    ok = sorted([r for r in res if r[3] is not None], key=lambda x: x[3])
    bad = [r for r in res if r[3] is None]
    print('--- 可用 %d 个 ---' % len(ok))
    for i, name, msg, _ in ok:
        print('%3d  %-34s %s' % (i, name, msg))
    print('--- 不可用 %d 个 ---' % len(bad))
    for i, name, msg, _ in bad:
        print('%3d  %-34s %s' % (i, name, msg))


def _mixed_port():
    """从运行时配置读取混合端口，读不到则退回 7897。"""
    try:
        with open(os.path.join(APP_DIR, 'config.yaml'), 'r', encoding='utf-8', errors='replace') as f:
            m = re.search(r'^mixed-port:\s*(\d+)', f.read(), re.M)
        if m:
            return int(m.group(1))
    except OSError:
        pass
    return 7897


def cmd_tls(rest):
    """经代理做一次 TLS 握手探测，用于定位「某域名不通」发生在哪一层。

    tls <host|IP>              # 按域名握手（SNI 同域名）
    tls <host|IP> <SNI>        # 指定 SNI：用 IP + 域名的组合可区分「域名层被断」还是「TLS 层被断」
    """
    if not rest:
        print('用法: tls <host或IP> [SNI] [port]')
        return
    target = rest[0]
    sni = rest[1] if len(rest) > 1 else target
    port = int(rest[2]) if len(rest) > 2 else 443
    label = '%s:%d (SNI=%s)' % (target, port, sni)
    try:
        s = socket.create_connection(('127.0.0.1', _mixed_port()), timeout=10)
        s.sendall(('CONNECT %s:%d HTTP/1.1\r\nHost: %s:%d\r\n\r\n' % (target, port, target, port)).encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            d = s.recv(4096)
            if not d:
                break
            buf += d
        st = buf.split(b'\r\n')[0].decode(errors='replace')
        if '200' not in st:
            print('%-52s 代理 CONNECT 失败 -> %s' % (label, st))
            return
        ctx = ssl.create_default_context()
        try:
            t = ctx.wrap_socket(s, server_hostname=sni)
            print('%-52s TLS OK  %s' % (label, t.version()))
            t.close()
        except Exception as e:  # noqa
            print('%-52s TLS FAIL  %s: %s' % (label, type(e).__name__, e))
    except Exception as e:  # noqa
        print('%-52s CONNECT FAIL  %s: %s' % (label, type(e).__name__, e))


def _log_size():
    try:
        with open(LATEST_LOG, 'rb') as f:
            return f.seek(0, 2)
    except OSError:
        return 0


def _log_since(off):
    try:
        with open(LATEST_LOG, 'rb') as f:
            f.seek(off)
            return f.read().decode('utf-8', 'replace')
    except OSError:
        return ''


def cmd_probe(idx, group='魔法喵'):
    """手动切到指定节点、真实发一次请求、抓核心日志，最后还原自动组。"""
    nodes = real_nodes()
    node = nodes[int(idx)]
    print('切到节点 -> %s' % node)
    api('/proxies/%s' % urllib.parse.quote(group, safe=''), 'PUT', {'name': node})
    time.sleep(1.5)

    off = _log_size()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler(
        {'http': 'http://127.0.0.1:7897', 'https': 'http://127.0.0.1:7897'}))
    t0 = time.time()
    try:
        r = opener.open(TEST_URL, timeout=15)
        print('代理请求: HTTP %s (%.2fs)' % (r.status, time.time() - t0))
    except Exception as e:  # noqa
        print('代理请求失败: %s (%.2fs)' % (e, time.time() - t0))

    time.sleep(2)
    print('\n--- 核心日志新增 ---')
    for line in _log_since(off).splitlines():
        if line.strip():
            print(line.strip()[:260])

    api('/proxies/%s' % urllib.parse.quote(group, safe=''), 'PUT', {'name': '故障转移'})


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    cmd, rest = args[0], args[1:]
    if cmd == 'status':
        cmd_status()
    elif cmd == 'list':
        cmd_list(rest[0] if rest else None)
    elif cmd == 'test':
        cmd_test(rest[0] if rest else None)
    elif cmd in ('testurl', 'tu'):
        cmd_test(rest[1] if len(rest) > 1 else None, rest[0] if rest else None)
    elif cmd == 'tls':
        cmd_tls(rest)
    elif cmd == 'probe':
        cmd_probe(rest[0])
    elif cmd == 'switch':
        g, n = rest[0], rest[1]
        st, bd = api('/proxies/%s' % urllib.parse.quote(g, safe=''), 'PUT', {'name': n})
        print(st, bd.decode('utf-8', 'replace')[:150])
    elif cmd == 'raw':
        st, bd = api(rest[1], rest[0])
        print(st)
        print(bd.decode('utf-8', 'replace')[:3000])
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
