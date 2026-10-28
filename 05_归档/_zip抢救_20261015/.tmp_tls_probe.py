import socket
import ssl

PROXY = ('127.0.0.1', 7897)


def probe(host, port=443):
    try:
        s = socket.create_connection(PROXY, timeout=10)
        req = "CONNECT %s:%d HTTP/1.1\r\nHost: %s:%d\r\n\r\n" % (host, port, host, port)
        s.sendall(req.encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            d = s.recv(4096)
            if not d:
                break
            buf += d
        status = buf.split(b'\r\n')[0].decode(errors='replace')
        if '200' not in status:
            print("%-45s proxy CONNECT failed -> %s" % (host, status))
            return
        ctx = ssl.create_default_context()
        try:
            t = ctx.wrap_socket(s, server_hostname=host)
            print("%-45s TLS OK  %s / %s" % (host, t.version(), t.cipher()[0]))
            t.sendall(("HEAD / HTTP/1.1\r\nHost: %s\r\nConnection: close\r\n\r\n" % host).encode())
            r = t.recv(300)
            line = r.split(b'\r\n')[0].decode(errors='replace') if r else '(no response)'
            print("%-45s HTTP: %s" % ('', line))
            t.close()
        except Exception as e:
            print("%-45s TLS FAIL  %s: %s" % (host, type(e).__name__, e))
    except Exception as e:
        print("%-45s CONNECT FAIL  %s: %s" % (host, type(e).__name__, e))


for h in [
    "aistudio.google.com",
    "gemini.google.com",
    "generativelanguage.googleapis.com",
    "accounts.google.com",
    "www.google.com",
    "api.openai.com",
]:
    probe(h)
