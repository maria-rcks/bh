"""How each other client is asked for the same thing, and how its answer is checked. Used by `bench.py --rivals`.

A client that prints something else than gh is measured where the facts asked for are all in what it prints.
`less` marks those that print fewer facts than were asked for."""
import json, os, statistics as S, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE) + "/work"; R = W + "/rivals/"


def served(b, P, title, where):
    """GitHub's MCP server isn't a command: a program keeps it running and asks over pipes. So this is what one
    question costs when the server has to be started for it, and when it runs and its connection is open."""
    say = lambda p, **m: (p.stdin.write(json.dumps(dict(jsonrpc="2.0", **m)).encode() + b"\n"), p.stdin.flush())
    ask = dict(method="tools/call", params=dict(name="pull_request_read", arguments=dict(method="get", owner="o", repo="r", pullNumber=P)))
    fresh, warm = [], []
    for i in range(8):
        t = time.perf_counter(); p = subprocess.Popen([R + "github-mcp-server", "stdio"], env=dict(b.env, GITHUB_PERSONAL_ACCESS_TOKEN="gho_madeup"), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        say(p, id=1, method="initialize", params=dict(protocolVersion="2025-06-18", capabilities={}, clientInfo=dict(name="bench", version="1"))); p.stdout.readline(); say(p, method="notifications/initialized")
        for k in range(12):
            u = time.perf_counter(); say(p, id=k + 2, **ask); x = p.stdout.readline(); e = time.perf_counter(); assert str(P).encode() in x and b"error" not in x[:40], x[:300]
            if k == 0: fresh.append((e - t) * 1e3)
            else: warm.append((e - u) * 1e3)
        mb = int(next(l for l in open("/proc/%d/status" % p.pid) if l.startswith("VmHWM")).split()[1]) / 1024; p.stdin.close(); p.wait()
    r = {"MCP server, started for it": dict(ms=round(S.median(fresh), 2), mb=round(mb, 1)), "MCP server, running": dict(ms=round(S.median(warm), 2), mb=round(mb, 1))}
    b.results.append(("mcp, one pull request" + where, r)); print("mcp, one pull request" + where, r, flush=True)


def measure(b):
    d, n = b.d, b.n; API = b.API; H = "-H 'Authorization: token gho_madeup'"
    # Every client's own settings, with the same token.
    for k in (".config/gcli", ".config/gitar", "cache", "repo"): os.makedirs(d + "/" + k)
    open(d + "/.config/hub", "w").write("github.com:\n- user: ada\n  oauth_token: gho_madeup\n  protocol: https\n")
    open(d + "/.config/gcli/config", "w").write("defaults {\n  editor=vi\n  github-default-account=me\n}\nme {\n  account=ada\n  token=gho_madeup\n  forge-type=github\n}\n")
    open(d + "/.config/gitar/gitar.toml", "w").write('[github_com]\napi_token="gho_madeup"\ncache_location="%s/cache"\n' % d)
    subprocess.run("git init -q . && git remote add origin https://github.com/o/r.git", shell=True, check=True, cwd=d + "/repo"); os.chdir(d + "/repo")
    env = b.env; E = {"bh": b.mine, "octo": dict(env, GITHUB_TOKEN="gho_madeup"), "cha": dict(env, CHA_TOKEN="gho_madeup"), "gh-rs": dict(env, GH_RS_TEST_TOKEN="gho_madeup")}
    sh = lambda c: ["/bin/bash", "-o", "pipefail", "-c", c]; JAQ = R + "jaq"
    prog = {"bh": b.BH, "gh": b.GH, "gitar, its cache": R + "gitar"}

    def go(name, asked, others, facts=(), far=False):
        """`asked` is gh's command line. Of `others`, each prints the same, or all of `facts`."""
        runs = [("bh", [b.BH] + asked, E["bh"]), ("gh", [b.GH] + asked, env)]
        for k, v in others.items(): runs.append((k, sh(v) if isinstance(v, str) else [prog.get(k, R + k)] + v, E.get(k.split("|")[0], env)))
        has = lambda o: all(f in o for f in facts); g = subprocess.run([b.GH] + asked, env=env, capture_output=True).stdout
        alike = {k: (lambda o: b.same(o, g) or bool(facts) and has(o)) for k in others}
        b.row(name, runs, b.a.seconds * (1.4 if far else 1), alike)

    def api(path, jq=None, wide=True):
        u = "%s/%s" % (API, path); xh = R + "xh -Ib GET '%s' 'Authorization: token gho_madeup'" % u; pipe = " | %s -rc '%s'" % (JAQ, jq) if jq else ""
        o = {"curl": b.CURL + "'%s'" % u + (" | /usr/bin/jq -rc '%s'" % jq if jq else "")}
        if jq: o["curl|jaq"] = b.CURL + "'%s'" % u + pipe
        o["xh|jaq" if jq else "xh"] = xh + pipe
        o["hub|jaq" if jq else "hub"] = R + "hub api '%s'" % path + pipe
        o["gh-rs"] = ["api", path] + (["--jq", jq] if jq else [])
        if wide: o["restish|jaq" if jq else "restish"] = R + "restish get '%s' %s -o json --rsh-no-cache" % (u, H) + pipe
        return ["api", path] + (["--jq", jq] if jq else []), o

    names = '.[] | "\\(.number) \\(.title) \\(.user.login)"' if not b.two else '.[] | "\\(.number) \\(.head.sha) \\(.state)"'
    one = ".default_branch" if not b.two else ".full_name"
    P = int(b.pr(b.few)); I = int(b.pr(b.some)); seen = lambda *a: subprocess.run([b.GH] + list(a), env=env, capture_output=True).stdout
    v = json.loads(seen("pr", "view", str(P), "-R", "o/r", "--json", "title,state,body")); l = json.loads(seen("pr", "list", "-R", "o/r", "--json", "number,title", "--limit", str(b.some)))
    title = v["title"].encode(); numbers = [str(x["number"]).encode() for x in l]
    rows = [("api, one repository", *api("repos/o/r")), ("api, one repository, --jq", *api("repos/o/r", one)),
            ("api, %d pull requests" % b.many, *api("repos/o/r/pulls?per_page=%d" % b.many)), ("api, %d pull requests, --jq" % b.many, *api("repos/o/r/pulls?per_page=%d" % b.many, names)),
            ("api, %d pull requests" % n(1000, 700), *api("repos/o/r/pulls?per_page=%d" % n(1000, 700))), ("api, %d pull requests, --jq" % n(1000, 700), *api("repos/o/r/pulls?per_page=%d" % n(1000, 700), names))]
    pages = "repos/o/r/pulls?per_page=%d&last=%d" % (b.some, n(10, 7))
    rows.append(("api --paginate, %d pages, --jq" % n(10, 7), ["api", pages, "--paginate", "--jq", names], {"gh-rs": ["api", pages, "--paginate", "--jq", names], "hub|jaq": R + "hub api --paginate '%s' | %s -rc '%s'" % (pages, JAQ, names)}))
    view = ("pr view, title, state and text", ["pr", "view", str(P), "-R", "o/r", "--json", "title,state,body"], {
        "cha": ["pr", "view", str(P), "-R", "github.com/o/r", "--json", "title,state,body"], "gh-rs": ["pr", "view", str(P), "--repo", "o/r", "--json"],
        "gcli": ["-t", "github", "--no-spinner", "pulls", "-o", "o", "-r", "r", "-i", str(P), "op", "status"], "hub": ["pr", "show", "-f", "%t%n%S%n%b", str(P)],
        "octo|jaq": R + "octo pulls get --repo o/r --pull_number %d --raw-output | %s -c '{title,state,body}'" % (P, JAQ), "gitar": ["mr", "get", str(P), "--repo", "github.com/o/r", "--no-cache"], "gitar, its cache": ["mr", "get", str(P), "--repo", "github.com/o/r"]}, [title])
    lst = ("pr list, %d" % b.some, ["pr", "list", "-R", "o/r", "--json", "number,title,author", "--limit", str(b.some)], {
        "cha": ["pr", "list", "-R", "github.com/o/r", "--json", "number,title,user.login", "--limit", str(b.some)], "gh-rs": ["pr", "list", "--repo", "o/r", "--json", "--limit", str(b.some)],
        "gcli": ["-t", "github", "--no-spinner", "pulls", "-o", "o", "-r", "r", "-n", str(b.some)], "hub": ["pr", "list", "-L", str(b.some), "-f", "%I %t %au%n"],
        "octo|jaq": R + "octo pulls list --repo o/r --per_page %d --raw-output | %s -c '[.[]|{number,title,author:.user.login}]'" % (b.some, JAQ), "gitar": ["mr", "list", "opened", "--repo", "github.com/o/r", "--no-cache", "--page", "1"]}, numbers)
    k = str(b.pr(n(300, 500))); w = seen("pr", "diff", k, "-R", "o/r")
    dif = ("pr diff, %d KB" % n(300, 500), ["pr", "diff", k, "-R", "o/r"], {"cha": ["pr", "diff", k, "-R", "github.com/o/r"], "gh-rs": ["pr", "diff", k, "--repo", "o/r"], "curl": b.CURL + "-H 'Accept: application/vnd.github.v3.diff' '%s/repos/o/r/pulls/%s'" % (API, k)}, [w[:3000], w[-3000:].strip()])
    com = json.loads(seen("issue", "view", str(I), "-R", "o/r", "--json", "comments"))["comments"]
    iss = ("issue view, with %d comments" % len(com), ["issue", "view", str(I), "-R", "o/r", "--json", "title,body,comments"], {"cha": ["issue", "view", str(I), "--comments", "-R", "github.com/o/r", "--json"], "gcli": ["-t", "github", "--no-spinner", "issues", "-o", "o", "-r", "r", "-i", str(I), "op", "comments"]}, [com[0]["createdAt"][:4].encode()])
    chk = ("pr checks", ["pr", "checks", str(I), "-R", "o/r"], {"cha": ["pr", "checks", str(I), "-R", "github.com/o/r"]}, [b"build"])
    more = [(x[0], x[1], x[2], x[3]) for x in (view, lst, dif, iss, chk)]
    for x in rows + more: go(*x)
    start = {"gh": ["--version"], "hub": ["--version"], "octo": ["--version"], "restish": ["--version"], "cha": ["version"], "gitar": ["--version"], "gcli": ["-V"], "gh-rs": ["--version"], "xh": ["--version"], "github-mcp-server": ["--version"]}
    runs = [("bh", [b.BH, "--version"], dict(env, BLOOD_GH_ORIGINAL=b.GH))] + [(k, [prog.get(k, R + k)] + v, E.get(k, env)) for k, v in start.items()] + [("curl", ["/usr/bin/curl", "--version"], env)]
    b.row("--version", runs, b.a.seconds, {k: lambda o: True for k in list(start) + ["curl"]})
    b.row("list settings", *b.LOCAL([("bh", b.BH)], "config", "list"))
    b.row("read a setting", *b.SETTING([("bh", b.BH)])); b.row("handed over to gh", *b.HANDED([("bh", b.BH)]))
    if not b.a.only or "mcp" in b.a.only: served(b, P, title, "")
    if not b.a.only or "away" in b.a.only:
        ms = n(25, 60); subprocess.run(["tc", "qdisc", "add", "dev", "lo", "root", "netem", "delay", "%dms" % (ms / 2), "limit", "100000"], check=True); keep, b.a.only = b.a.only, ""
        for x in [rows[1], rows[3], rows[6]] + more: go(x[0] + ", %d ms away" % ms, x[1], x[2], x[3] if len(x) > 3 else (), far=True)
        served(b, P, title, ", %d ms away" % ms)
    size = {k: os.path.getsize(os.path.realpath(prog.get(k, R + k))) for k in ["bh"] + list(start) + ["jaq"]}; size["curl"] = os.path.getsize("/usr/bin/curl"); size["jq"] = os.path.getsize(os.path.realpath("/usr/bin/jq"))
    b.results.append(("size on disk, MB", {k: dict(size=round(x / 1e6, 2)) for k, x in size.items()})); print("size on disk, MB", {k: round(x / 1e6, 2) for k, x in size.items()})
