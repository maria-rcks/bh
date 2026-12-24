"""Spellings of config.yml and hosts.yml: `conf.py OURS GH MARK`. Whatever we accept, gh has to read the same way."""
import os, shutil, socket, subprocess, sys, tempfile, threading
ours, gh, mark = map(os.path.abspath, sys.argv[1:4]); d = tempfile.mkdtemp(prefix="gh-conf-"); shutil.copy(mark, d + "/mark"); seen = []; bad = here = 0
s = socket.socket(socket.AF_UNIX); s.bind(d + "/s"); s.listen(50)


def serve():
    while True:
        c, _ = s.accept(); b = c.recv(65536)
        if not b.startswith(b"GET"): print("not a GET:", b[:60], file=sys.stderr); c.close(); continue
        b = b.decode("latin-1"); seen.append([l for l in b.split("\r\n") if l.lower().startswith("authorization")])
        c.sendall(b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 8\r\n\r\n{"ok":1}'); c.close()


threading.Thread(target=serve, daemon=True).start()
T = "gho_madeup"; S = d + "/s"; must = {'1', '"1"', "'1'", '"%s"' % T, "'%s'" % T, '"%s"' % S, "'%s'" % S}
V = ["1", '"1"', "'1'", ' "1" ', '"1', '1"', '"1" # c', '"1"x', '"\\x31"', "'1''1'", "'1' '1'", "!!str 1", '"1\\"', "''", '""', '"01"', "1.0", '"1.0"', "|-\n  1", "&a 1", "[1]", "{a: 1}", "\"1\t\"", '"1 "', '" 1"']
W = [T, '"%s"' % T, "'%s'" % T, '"%s" # c' % T, '"%s' % T, "'%s\"" % T, '"g\\x68o_madeup"', '"gho_made\\u0075p"', "'gho_made''up'", '"gho_a: b"', "'gho_#x'", "gho_#x", "gho_a #x", '""', "", '"null"', "null", '"true"', "true", '"gho \\"x\\""', "'gho_\\n'", '"é"', "'{x}'", '"[1]"', "'*a'", "*a"]
U = [S, '"%s"' % S, "'%s'" % S, '"%s" ' % S]
B = ("version: %s\nhttp_unix_socket: %s\n", "github.com:\n    oauth_token: %s\n    user: ada\n")
CASES = [(v, S, T, "") for v in V] + [("1", S, t, "") for t in W] + [("1", u, T, "") for u in U] + [('"1"', '"%s"' % S, '"%s"' % T, x) for x in ("", 'editor: ""\n', "pager: ''\n", 'browser: "a b" \n', 'telemetry: "enabled"\n', 'telemetry: "disabled"\n', 'telemetry: "log"\n', 'telemetry: ""\n', 'telemetry: "off"\n', 'prompt: "disabled"\n', 'editor: ""\n  x: 1\n', 'aliases:\n    co: "pr checkout"\n', "aliases:\n    x: '!echo'\n", '"editor": vim\n', 'editor: "vim"\n  deeper: 1\n')]
HOSTS = ["github.com:\n    user: ada\ngithub.com:\n    oauth_token: %s\n" % T, "github.com:\n    oauth_token: %s\n    users:\n        ada:\n     user: ada\n" % T, "github.com:\n    oauth_token: \"%s \"\n" % T, "github.com:\n    oauth_token: a\n    oauth_token: %s\n" % T, "github.com:\n    users:\n        ada:\n            oauth_token: x\n    oauth_token: %s\n" % T]
CASES += [("1", S, T, "", h) for h in HOSTS]
for v, u, t, x, *h in CASES:
    c = tempfile.mkdtemp(dir=d); open(c + "/config.yml", "w").write(B[0] % (v, u) + x); open(c + "/hosts.yml", "w").write(h[0] if h else B[1] % t); r = []
    for p in (ours, gh):
        seen.clear(); q = subprocess.run([p, "api", "x"], env={"HOME": d, "GH_CONFIG_DIR": c, "BLOOD_GH_ORIGINAL": d + "/mark", "DO_NOT_TRACK": "true", "PATH": "/usr/bin", "DBUS_SESSION_BUS_ADDRESS": "unix:path=/none"}, capture_output=True, stdin=subprocess.DEVNULL, timeout=20); r.append((q.returncode, q.stdout, q.stderr, [list(z) for z in seen]))
    mine = r[0][0] != 77; here += mine; plain = v in must and t in must and u.strip() in must | {S} and not x
    if mine and r[0] != r[1] or plain and not mine: bad += 1; print("WRONG", repr((v, u, t, x)), "\n   ours", r[0], "\n   gh  ", r[1])
# `config get`, which asks nobody: the same words and exit code as gh, or left to it.
KEYS = ["git_protocol", "prompt", "editor", "pager", "version", "http_unix_socket", "telemetry", "aliases", "nosuch", "oauth_token", "GIT_PROTOCOL", ""]
MORE = ["", "git_protocol: ssh\n", "git_protocol: 'ssh'\n", "git_protocol:\n", "git_protocol: \"\"\n", "git_protocol: null\n", "git_protocol: ssh # c\n", "git_protocol: ssh\ngit_protocol: https\n", "# c\ngit_protocol: https\neditor:\nprompt: disabled\npager: less\naliases:\n    co: pr checkout\nbrowser:\n", "git_protocol: https\r\n", "prompt: 1\n", "pager: a: b\n", "git_protocol: true\n", "git_protocol: \u00e9\n", "telemetry: disabled\n"]
FILES = [("version: 1\n" + m, "github.com:\n    oauth_token: %s\n    git_protocol: ssh\n    user: ada\n" % T) for m in MORE] + [(m, "") for m in MORE] + [("version: 1\n", h) for h in HOSTS + ["", "a: [", "ghe.example:\n    oauth_token: x\n    user: b\n", None]] + [(None, "")]
gets = got = 0
for conf, hosts in FILES:
    for args in [[k] for k in KEYS] + [["git_protocol", "-h", "github.com"], ["git_protocol", "x"], []]:
        r = []
        for p in (ours, gh):
            c = tempfile.mkdtemp(dir=d)
            for name, text in (("config.yml", conf), ("hosts.yml", hosts)):
                if text is not None: open(c + "/" + name, "w").write(text)
            q = subprocess.run([p, "config", "get"] + args, env={"HOME": d, "GH_CONFIG_DIR": c, "BLOOD_GH_ORIGINAL": d + "/mark", "DO_NOT_TRACK": "true", "PATH": "/usr/bin", "DBUS_SESSION_BUS_ADDRESS": "unix:path=/none"}, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            r.append((q.returncode, q.stdout, q.stderr.replace(c, "DIR"), sorted((f, open(c + "/" + f).read()) for f in os.listdir(c))))
        mine = r[0][0] != 77; gets += 1; got += mine
        if mine and r[0] != r[1] or not mine and (conf, args) in (("version: 1\n", ["git_protocol"]), ("version: 1\n" + MORE[1], ["git_protocol"])) and hosts and "[" not in hosts and "ada" in hosts and hosts not in HOSTS: bad += 1; print("WRONG config get", repr((conf, hosts, args)), "\n   ours", r[0], "\n   gh  ", r[1])
print("config get: %d calls, %d answered here" % (gets, got))
print("%d spellings, %d read here, %d wrong" % (len(CASES), here, bad)); shutil.rmtree(d, ignore_errors=True); sys.stdout.flush(); os._exit(bad > 0)
