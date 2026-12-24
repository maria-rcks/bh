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
MORE = ["", "hosts:\n    github.com:\n        oauth_token: other\n        user: z\n", "hosts:\n", "k" * 990 + ": 1\n", "k" * 1100 + ": 1\n", "git_protocol: ssh\n", "git_protocol: 'ssh'\n", "git_protocol:\n", "git_protocol: \"\"\n", "git_protocol: null\n", "git_protocol: ssh # c\n", "git_protocol: ssh\ngit_protocol: https\n", "# c\ngit_protocol: https\neditor:\nprompt: disabled\npager: less\naliases:\n    co: pr checkout\nbrowser:\n", "git_protocol: https\r\n", "prompt: 1\n", "pager: a: b\n", "git_protocol: true\n", "git_protocol: \u00e9\n", "telemetry: disabled\n"]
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
        if mine and r[0] != r[1] or not mine and (conf, args) in (("version: 1\n", ["git_protocol"]), ("version: 1\ngit_protocol: ssh\n", ["git_protocol"])) and hosts and "[" not in hosts and "ada" in hosts and hosts not in HOSTS: bad += 1; print("WRONG config get", repr((conf, hosts, args)), "\n   ours", r[0], "\n   gh  ", r[1])
print("config get: %d calls, %d answered here" % (gets, got))
# Where the settings lie and what they are: the same words, exit code and files left as gh, or left to it.
G = "version: 1\ngit_protocol: ssh\nhttp_unix_socket: %s\n" % S; H = "github.com:\n    oauth_token: %s\n    git_protocol: https\n    user: ada\n" % T
def put(p, text, mode=0o644):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(text); os.chmod(p, mode)
def both(w): put(w + "/config.yml", G); put(w + "/hosts.yml", H)
def link(w): both(w + "/real"); os.symlink("real/config.yml", w + "/config.yml"); os.symlink("real/hosts.yml", w + "/hosts.yml")
def dangling(w): both(w); os.unlink(w + "/config.yml"); os.symlink("nowhere", w + "/config.yml")
def ring(w): both(w); os.unlink(w + "/config.yml"); os.symlink("config.yml", w + "/config.yml")
def folder(w): both(w); os.unlink(w + "/config.yml"); os.mkdir(w + "/config.yml")
def closed(w): both(w); os.chmod(w + "/config.yml", 0)
def closed_hosts(w): both(w); os.chmod(w + "/hosts.yml", 0)
def shut(w): both(w); os.chmod(w, 0)
def text(conf, hosts=H): return lambda w: (put(w + "/config.yml", conf), hosts is None or put(w + "/hosts.yml", hosts))
def nothing(w): os.makedirs(w, exist_ok=True)
def gone(w): pass
MAKE = dict(both=both, link=link, dangling=dangling, ring=ring, folder=folder, closed=closed, closed_hosts=closed_hosts, shut=shut, nothing=nothing, gone=gone, no_hosts=text(G, None), no_config=lambda w: put(w + "/hosts.yml", H),
    newer=text(G.replace("version: 1", "version: 2")), newer_quoted=text(G.replace("version: 1", 'version: "2"')), newer_keys=text(G + "color_labels: enabled\naccessible_prompter: disabled\nspinner: enabled\nsomething_new: 7\nlater:\n    deep: er\n"), old=text(G.replace("version: 1\n", "")), empty=text("", ""), only_remarks=text("# a\n# b\n"), half=text(G + "aliases:\n    co: pr che"),
    broken=text(G + "a: [\n"), tab=text(G + "\ta: b\n"), bom=text("\ufeff" + G), zero=text(G + "\0"), marks=text("---\n" + G), two=text(G + "---\n" + G), crlf=text(G.replace("\n", "\r\n")), no_end=text(G[:-1]), anchor=text("x: &a ssh\nversion: 1\ngit_protocol: *a\n"), wide=text(G + "editor: " + "e" * 70000 + "\n"), broken_hosts=text(G, "github.com: [\n"), list_hosts=text(G, "- a\n"),
    enterprise=text(G, "ghe.example:\n    oauth_token: x\n    git_protocol: https\n    user: b\n"), several=text(G, H + "ghe.example:\n    oauth_token: x\n    git_protocol: https\n    user: b\n"), renewed=text(G, H + "    refreshable_oauth_token: x\n"), users=text(G, H + "    users:\n        ada:\n            oauth_token: %s\n" % T))
PLACES = {"GH_CONFIG_DIR": ("%s/c", {"GH_CONFIG_DIR": "%s/c"}), "HOME": ("%s/.config/gh", {}), "XDG": ("%s/x/gh", {"XDG_CONFIG_HOME": "%s/x"}), "both named": ("%s/c", {"GH_CONFIG_DIR": "%s/c", "XDG_CONFIG_HOME": "%s/x"}), "relative": ("%s/c", {"GH_CONFIG_DIR": "c"}), "relative XDG": ("%s/x/gh", {"XDG_CONFIG_HOME": "x"}), "empty names": ("%s/.config/gh", {"GH_CONFIG_DIR": "", "XDG_CONFIG_HOME": ""}),
    "a slash more": ("%s/c", {"GH_CONFIG_DIR": "%s/c/"}), "no HOME": ("%s/c", {"HOME": None}), "GH_HOST": ("%s/c", {"GH_CONFIG_DIR": "%s/c", "GH_HOST": "ghe.example"}), "a token beside": ("%s/c", {"GH_CONFIG_DIR": "%s/c", "GH_TOKEN": T}), "blanks behind a token": ("%s/c", {"GH_CONFIG_DIR": "%s/c", "GH_TOKEN": T + " "}), "a token of blanks": ("%s/c", {"GH_CONFIG_DIR": "%s/c", "GITHUB_TOKEN": "  "}), "state elsewhere": ("%s/c", {"GH_CONFIG_DIR": "%s/c", "XDG_STATE_HOME": "%s/s", "XDG_DATA_HOME": "%s/d"})}
def left(w):
    out = []
    for a, ds, fs in os.walk(w):
        if "blood-gh" in a or a.startswith(w + "/.cache"): ds[:] = []; continue
        for f in sorted(ds + fs):
            q = os.path.join(a, f); m = os.lstat(q)
            if f != ".cache": out.append((os.path.relpath(q, w), oct(m.st_mode), os.readlink(q) if os.path.islink(q) else open(q, errors="replace").read()[:900] if os.path.isfile(q) and os.access(q, os.R_OK) else ""))
    return sorted(out)
def tried(make, place, args, who):
    r = []
    for p in (ours, gh):
        w = tempfile.mkdtemp(dir=d); at, more = PLACES[place]; MAKE[make](at % w)
        e = {"HOME": w, "XDG_CACHE_HOME": d + "/cache%d" % who, "BLOOD_GH_ORIGINAL": d + "/mark", "DO_NOT_TRACK": "true", "PATH": "/usr/bin", "DBUS_SESSION_BUS_ADDRESS": "unix:path=/none"}
        for k, x in more.items(): e.pop(k, 0) if x is None else e.update({k: x.replace("%s", w)})
        if who: subprocess.run(["chown", "-R", str(who), w])
        q = subprocess.run([p] + args, env=e, cwd=w, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, user=who or None, group=who or None)
        r.append((q.returncode, q.stdout, q.stderr.replace(w, "DIR"), left(w)))
    return r
os.chmod(d, 0o777); os.chmod(d + "/s", 0o777)
from concurrent.futures import ThreadPoolExecutor
ALL = [(make, place, args, who) for who in ([0, 1234] if os.getuid() == 0 else [0]) for make in MAKE for place in (PLACES if make in ("both", "gone", "no_hosts", "broken", "several") else ("GH_CONFIG_DIR", "HOME")) for args in (["config", "get", "git_protocol"], ["config", "get", "prompt"], ["api", "x"])]
with ThreadPoolExecutor(os.cpu_count()) as pool: RESULTS = list(pool.map(lambda c: tried(*c), ALL))
tries = len(ALL); took = 0
for c, r in zip(ALL, RESULTS):
    mine = r[0][0] != 77; took += mine
    if mine and r[0] != r[1]: bad += 1; print("WRONG", *c, "\n   ours", str(r[0])[:700], "\n   gh  ", str(r[1])[:700])
print("places and kinds of settings: %d calls, %d answered here" % (tries, took))
print("%d spellings, %d read here, %d wrong" % (len(CASES), here, bad)); shutil.rmtree(d, ignore_errors=True); sys.stdout.flush(); os._exit(bad > 0)
