"""The cache of run logs, which gh and bh share: `python3 logs.py OURS GH MARK`.

Each reads what the other wrote, a file is there whole or not at all, only its owner may read it, and nothing of
a log or of the address it came from shows anywhere but on standard output.
"""
import glob, io, os, random, shutil, signal, subprocess, sys, tempfile, time, zipfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ours, gh, mark = map(os.path.abspath, sys.argv[1:4]); d = tempfile.mkdtemp(prefix="gh-logs-"); shutil.copy(mark, d + "/mark"); N = 420; bad = 0; used = iter(range(1, N))
sys.path.insert(0, HERE); from fake_github import job, run_zip, rng
for i in range(N): os.makedirs("%s/conf/%d" % (d, i)); open("%s/conf/%d/config.yml" % (d, i), "w").write("version: 1\nhttp_unix_socket: %s/s%d\n" % (d, i)); open("%s/conf/%d/hosts.yml" % (d, i), "w").write("github.com:\n    oauth_token: gho_madeup\n    user: ada\n")
log = open(d + "/log", "w"); fake = subprocess.Popen([sys.executable, HERE + "/fake_github.py", "--many", d, str(N)], stderr=log)
while not os.path.exists(d + "/ready"): time.sleep(.02)


def start(prog, run, cache, i, *more, **how):
    env = {"HOME": d, "PATH": "/usr/bin:/bin", "GH_CONFIG_DIR": "%s/conf/%d" % (d, i), "XDG_CACHE_HOME": cache, "BLOOD_GH_ORIGINAL": d + "/mark", "DO_NOT_TRACK": "true", "GH_NO_UPDATE_NOTIFIER": "1"}
    return subprocess.Popen([prog, "run", "view", str(run), "-R", "o1/r-1", "--log", *more], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **how)


def ask(prog, run, cache, *more):
    i = next(used); p = start(prog, run, cache, i, *more); out, err = p.communicate(timeout=60)
    return (p.returncode, out, err), sum(1 for l in open(d + "/tally") if l.split()[0] == str(i) and l.split()[3].endswith("/logs"))


def is_(what, ok, *seen):
    global bad; bad += not ok; print("%-58s %s" % (what, "ok" if ok else "WRONG " + " ".join(repr(s)[:300] for s in seen)))


def files(cache): return sorted(os.listdir(cache + "/gh")) if os.path.isdir(cache + "/gh") else []


# Finished runs whose logs GitHub has, with something in them.
good = [n for n in range(10**10, 10**10 + 300) if rng("jobs", "o1/r-1", str(n)).choice([0, 1, 3, 120]) == 3 and rng("logs", "o1/r-1", "runs", str(n)).random() >= .08]
probe = []
for n in good:
    (c, out, err), k = ask(gh, n, d + "/probe")
    if c == 0 and len(out) > 200 and k == 1: probe.append((n, out))
    if len(probe) == 12: break
assert len(probe) == 12, "too few good runs"

ok1 = ok2 = ok3 = True; seen = []
for k, (n, want) in enumerate(probe):
    a, b = "%s/a%d" % (d, k), "%s/b%d" % (d, k)
    (x, i), (y, j) = ask(ours, n, a), ask(gh, n, a); (u, _), (v, m) = ask(gh, n, b), ask(ours, n, b)
    ok1 &= x == y == (0, want, b"") and (i, j) == (1, 0); ok2 &= u == v == (0, want, b"") and m == 0; ok3 &= files(a) == files(b) and open(a + "/gh/" + files(a)[0], "rb").read() == open(b + "/gh/" + files(b)[0], "rb").read(); seen += [(i, j, m)]
is_("gh reads what bh kept, and asks for no logs", ok1, seen); is_("bh reads what gh kept, and asks for no logs", ok2, seen); is_("the same name and the same bytes", ok3, files(a), files(b))
os.umask(0); (x, _) = ask(ours, probe[0][0], d + "/rights"); os.umask(0o022); f = d + "/rights/gh/" + files(d + "/rights")[0]
is_("only the owner may read the file", os.stat(f).st_mode & 0o777 == 0o600, oct(os.stat(f).st_mode))

n, want = probe[1]; at = [next(used) for _ in range(24)]
with ThreadPoolExecutor(24) as ex: got = list(ex.map(lambda i: (lambda p: (p.communicate(timeout=60), p.returncode))(start(ours if i % 3 else gh, n, d + "/many", i)), at))
is_("24 at once, gh among them", all(g == ((want, b""), 0) for g in got) and len(files(d + "/many")) == 1, files(d + "/many"), [g for g in got if g[1]][:2])

r = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1); left = half = whole = 0; t = time.time(); start(ours, n, d + "/time", next(used)).communicate(); full = time.time() - t
for k in range(150):
    c = "%s/kill" % d; shutil.rmtree(c, ignore_errors=True); p = start(ours, n, c, next(used)); time.sleep(r.random() * full * 1.1); p.send_signal(signal.SIGKILL); p.communicate(); fs = files(c)
    for f in fs:
        if not f.endswith(".zip"): left += 1; continue
        try: whole += zipfile.ZipFile(c + "/gh/" + f).testzip() is None
        except Exception: half += 1
is_("150 kills: no half file, nothing left over (%d were through)" % whole, left == half == 0, left, half)

(x, _) = ask(ours, probe[2][0], d + "/cut"); f = d + "/cut/gh/" + files(d + "/cut")[0]; b = open(f, "rb").read(); open(f, "wb").write(b[:len(b) // 2])
(x, _), (y, _) = ask(ours, probe[2][0], d + "/cut"), ask(gh, probe[2][0], d + "/cut"); is_("half a file from another gh: gh's words", x == y and x[0] == 1 and b"not a valid zip file" in x[2], x, y)
if os.getuid():
    os.makedirs(d + "/shut/gh"); os.chmod(d + "/shut/gh", 0o500); p = start(ours, probe[2][0], d + "/shut", next(used)); o = p.communicate(); is_("a cache that can't be written to is left to gh", p.returncode == 77 and not o[0], p.returncode, o[1])
open_run = next(n for n in range(10**10, 10**10 + 300) if (lambda x: b"still in progress" in x[2])(ask(gh, n, d + "/open")[0])); before = files(d + "/open"); (x, k) = ask(ours, open_run, d + "/open2"); is_("the logs of an unfinished run are neither asked for nor kept", k == 0 and not files(d + "/open2") and b"still in progress" in x[2], x, k)

said = b"".join(ask(ours, n, d + "/words", *m)[0][2] for n in list(range(10**10 + 100, 10**10 + 150)) for m in ([],)); is_("no address of a log and no token in any error", b"SECRET" not in said and b"gho_" not in said and b"blob" not in said, said)
fake.kill(); log.close(); is_("the token stayed with GitHub", "TOKEN SENT" not in open(d + "/log").read()); others = [f for f in glob.glob(d + "/**", recursive=True) if os.path.isfile(f) and "/gh/" not in f and not f.startswith(d + "/conf") and os.path.basename(f) not in ("log", "tally", "ready", "mark", "original", "words") and not ("/blood-gh/original." in f and os.path.getsize(f) < 200)]
is_("no log anywhere else on the disk", not others, others[:5]); subprocess.run(["chmod", "-R", "u+w", d]); shutil.rmtree(d); sys.exit(bad > 0)
