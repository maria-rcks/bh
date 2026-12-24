"""Speed, processor time and peak memory of bh, gh and curl with jq, in turn, against a made-up GitHub over real TLS.

    bench/run.sh [--rivals] [--second] [--only WORD] [--more NAME=PROGRAM] [--out FILE]

Every program must give the same answer before it is measured. `--second` takes other sizes, contents and
two processors: look at it to confirm, not while tuning. `--more` adds another build of bh. `--rivals` measures the clients
that rivals.sh fetched instead, at the reads that they can do; rivals.py says how each is asked.
"""
import json, os, platform, shutil, statistics as S, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + "/work"
import argparse
p = argparse.ArgumentParser(); p.add_argument("--second", action="store_true"); p.add_argument("--rivals", action="store_true"); p.add_argument("--only", default=""); p.add_argument("--more", action="append", default=[]); p.add_argument("--out"); p.add_argument("--seconds", type=float, default=2.5); a = p.parse_args()
if a.out: a.out = os.path.abspath(a.out)
GH = W + "/gh/2.108.0/gh"; BH = W + "/bin/bh"; MARK = W + "/bin/mark-2.108.0"; two = a.second
if two: os.sched_setaffinity(0, sorted(os.sched_getaffinity(0))[-2:])
d = tempfile.mkdtemp(); os.mkdir(d + "/c"); open(d + "/c/config.yml", "w").write("version: 1\n"); open(d + "/c/hosts.yml", "w").write("github.com:\n    oauth_token: gho_madeup\n    user: ada\n")
env = {"HOME": d, "GH_CONFIG_DIR": d + "/c", "PATH": "/usr/bin:/bin", "DO_NOT_TRACK": "1", "GH_NO_UPDATE_NOTIFIER": "1", "LC_ALL": "C.UTF-8"}
API = "https://api.github.com"; CURL = "/usr/bin/curl -fsS --compressed -H 'Authorization: token gho_madeup' "
n = lambda x, y: y if two else x
many, some, few = n(100, 37), n(30, 12), n(5, 9); pr = lambda k: str(n(12, 77) + 1000 * k)
J = {"names": ".[] | [.number, .title, .user.login] | @tsv", "open": "[.[] | select(.state == \"open\") | {labels: [.labels[].name], number, title}]", "one": ".default_branch"}
if two: J = {"names": ".[] | \"\\(.number) \\(.head.sha[0:7])\"", "open": "map(select(.draft | not)) | group_by(.user.login) | map({n: length, who: .[0].user.login})", "one": "{name, stars: .stargazers_count}"}
Q = "query($n:Int!){repository(owner:\"o\",name:\"r\"){pullRequest(number:$n){title state comments(first:50){nodes{author{login} body}}}}}"
def api(path, jq=None, curl=True): return ["api", path] + (["--jq", jq] if jq else []), CURL + "'%s/%s'" % (API, path) + (" | /usr/bin/jq -rc '%s'" % jq if jq else "") if curl else None
ROWS = [  # name, arguments, the same with curl and jq
    ("api, one repository", *api("repos/o/r")), ("api, one repository, --jq", *api("repos/o/r", J["one"])),
    ("api, %d pull requests, --jq" % some, *api("repos/o/r/pulls?per_page=%d" % some, J["names"])),
    ("api, %d pull requests" % many, *api("repos/o/r/pulls?per_page=%d" % many)), ("api, %d pull requests, --jq" % many, *api("repos/o/r/pulls?per_page=%d" % many, J["open"])),
    ("api, %d pull requests" % n(1000, 700), *api("repos/o/r/pulls?per_page=%d" % n(1000, 700))), ("api, %d pull requests, --jq" % n(1000, 700), *api("repos/o/r/pulls?per_page=%d" % n(1000, 700), J["names"])),
    ("api --paginate, %d pages" % n(10, 7), ["api", "repos/o/r/pulls?per_page=%d&last=%d" % (some, n(10, 7)), "--paginate", "--jq", J["names"]], None),
    ("api graphql", ["api", "graphql", "-F", "n=" + pr(20), "-f", "query=" + Q], CURL + "-d '%s' %s/graphql" % (json.dumps({"query": Q, "variables": {"n": int(pr(20))}}), API)),
    ("pr view, title and state", ["pr", "view", pr(few), "-R", "o/r", "--json", "title,state,body"], None),
    ("pr view, %d comments" % n(250, 130), ["pr", "view", pr(n(250, 130)), "-R", "o/r", "--json", "title,comments,reviews"], None),
    ("pr list", ["pr", "list", "-R", "o/r", "--json", "number,title,headRefName,author", "--limit", str(some)], None),
    ("issue view, with comments", ["issue", "view", pr(some), "-R", "o/r", "--json", "title,body,comments"], None),
    ("pr checks", ["pr", "checks", pr(some), "-R", "o/r"], None),
    ("pr diff, %d KB" % n(300, 500), ["pr", "diff", pr(n(300, 500)), "-R", "o/r"], None),
]
far = {"api, one repository, --jq", "pr view, title and state", "pr view, %d comments" % n(250, 130), "pr checks", "pr diff, %d KB" % n(300, 500), "api, %d pull requests, --jq" % many, "api --paginate, %d pages" % n(10, 7)}
ours = [("bh", BH)] + [tuple(m.split("=", 1)) for m in a.more]

# Two commands that ask nobody: one that bh answers, and one that it leaves to gh.
LOCAL = lambda ours, *c: ([(k, [x, "config", *c], dict(env, BLOOD_GH_ORIGINAL=GH)) for k, x in ours] + [("gh", [GH, "config", *c], env)], a.seconds)
SETTING = lambda ours: LOCAL(ours, "get", "git_protocol")
HANDED = lambda ours: LOCAL(ours, "list")


def once(argv, e):
    r, w = os.pipe(); p = subprocess.Popen([W + "/bin/measure"] + argv, env=e, pass_fds=(), stdin=subprocess.DEVNULL, preexec_fn=lambda: os.dup2(w, 3), close_fds=False); os.close(w); x = os.read(r, 200); os.close(r); p.wait()
    ns, cpu, kb, code = map(int, x.split()); return ns / 1e6, cpu / 1e3, kb / 1024, code


def same(x, y):
    """jq writes `<` where gh writes `\\u003c`, which is the same JSON."""
    try: return json.loads(x) == json.loads(y)
    except ValueError: return False


def costs(argv, e):
    """What one call asks for: REST requests and GraphQL points."""
    f = os.environ.get("ASKED")
    if not f: return None
    open(f, "w").close(); subprocess.run(argv, env=e, capture_output=True, stdin=subprocess.DEVNULL); ls = [l.split() for l in open(f)]
    return [sum(l[0] != "POST" for l in ls), sum(int(l[2]) for l in ls if l[0] == "POST")]


def row(name, runs, budget, alike=None):
    """Runs the programs in turn until the time is used up, and at least 5 times."""
    if a.only not in name: return
    outs = {k: subprocess.run(v, env=e, capture_output=True, stdin=subprocess.DEVNULL) for k, v, e in runs}; g = outs["gh"]
    for k, o in outs.items():
        if (o.stdout, o.returncode) != (g.stdout, g.returncode) and not (k in ("curl", "xh") and same(o.stdout, g.stdout)) and not (alike and k in alike and alike[k](o.stdout)): sys.exit("%s: %s differs from gh: exit %d and %d, %d and %d bytes %r %r" % (name, k, o.returncode, g.returncode, len(o.stdout), len(g.stdout), o.stdout[:80], o.stderr[:200]))
    got = {k: [] for k, _, _ in runs}; t = time.time(); i = 0
    while i < 6 or time.time() - t < budget and i < 400:
        for k, v, e in runs if i % 2 else runs[::-1]: got[k].append(once(v, e))
        i += 1
    out = {k: dict(ms=round(S.median(x[0] for x in v[1:]), 2), low=round(S.quantiles([x[0] for x in v[1:]], n=4)[0], 2), high=round(S.quantiles([x[0] for x in v[1:]], n=4)[2], 2), cpu=round(S.median(x[1] for x in v[1:]), 2), mb=round(S.median(x[2] for x in v[1:]), 1), runs=i - 1) for k, v in got.items()}
    if a.rivals:
        for k, v, e in runs: out[k]["asks"] = costs(v, e)
    results.append((name, out)); print("%-46s" % name + "".join("  %s %8.1f ms %7.1f cpu %5.1f MB" % (k, x["ms"], x["cpu"], x["mb"]) for k, x in out.items()), flush=True)


def finish():
    cpu = next(l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")); commit = os.environ.get("COMMIT", "unknown")
    info = dict(commit=commit, processor=cpu, processors=len(os.sched_getaffinity(0)), system=platform.release(), date=time.strftime("%Y-%m-%d"), second=two, gh="2.108.0", seconds=round(time.time() - t0))
    if a.out: json.dump(dict(info, rows=dict(results)), open(a.out, "w"), indent=1); open(a.out, "a").write("\n")
    print(info); shutil.rmtree(d, ignore_errors=True)


results = []; mine = dict(env, BLOOD_GH_ORIGINAL=MARK); t0 = time.time()
if a.rivals:
    import rivals
    rivals.measure(sys.modules[__name__]); finish(); sys.exit()
for name, args, curl in ROWS: row(name, [(k, [x] + args, mine) for k, x in ours] + [("gh", [GH] + args, env)] + ([("curl", ["/bin/bash", "-o", "pipefail", "-c", curl], env)] if curl else []), a.seconds)
row("read a setting", *SETTING(ours)); row("handed over to gh", *HANDED(ours))
delay = n(25, 60)
if "far" in a.only or not a.only:
    subprocess.run(["tc", "qdisc", "add", "dev", "lo", "root", "netem", "delay", "%dms" % (delay / 2), "limit", "100000"], check=True); keep, a.only = a.only, ""
    for name, args, curl in ROWS:
        if name in far: row(name + ", %d ms away" % delay, [(k, [x] + args, mine) for k, x in ours] + [("gh", [GH] + args, env)] + ([("curl", ["/bin/bash", "-c", curl], env)] if curl else []), a.seconds * 1.4)
finish(); s = [r["gh"]["ms"] / r["bh"]["ms"] for _, r in results]; print("gh takes %.2f times as long, geometric mean" % S.geometric_mean(s))
