"""Calls without -R in checkouts of every kind: `alone.sh python3 checkout.py OURS GH MARK [seed] [count]`.

Makes repositories with real git and settings at random, and asks both programs for the pull requests. The
made-up GitHub has others in each repository, so the output tells which one was meant. Runs as root of a
private namespace, with a home folder and ssh settings of its own.
"""
import os, random, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

assert os.environ.get("ALONE") and os.getuid() == 0, "run it under alone.sh"
HERE = os.path.dirname(os.path.abspath(sys.argv[0])); ours, gh, mark = map(os.path.abspath, sys.argv[1:4]); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1; count = int(sys.argv[5]) if len(sys.argv) > 5 else 300
SOLE = os.environ.get("NO_GH") == "1"; sys.path.insert(0, HERE); HOSTS = "github.com:\n    oauth_token: gho_madeup\n    user: ada\n"
URLS = ["https://github.com/o1/r-1.git", "https://github.com/o1/r-1", "https://github.com/o2/r-1.git/", "https://ada@github.com/o1/r-0.git", "https://ada:pw@github.com/o1/r-0", "http://github.com/o1/r-1", "https://github.com:443/o2/r-0", "git@github.com:o1/r-1.git", "git@github.com:o2/r-0", "git@github.com:/o2/r-1.git", "ssh://git@github.com/o1/r-1.git", "ssh://git@github.com:22/o1/r-0", "ssh://git@ssh.github.com:443/o2/r-1.git", "git+ssh://git@github.com/o2/r-1", "git://github.com/o1/r-1.git", "org-1@github.com:o1/r-0.git",
        "https://gitlab.com/o1/r-1.git", "git@gitlab.com:o1/r-1.git", "git@work:o2/r-1.git", "work:o1/r-0", "git@gh-alias:o1/r-1.git", "/srv/x.git", "../other", "file:///srv/x", "https://www.github.com/o1/r-1", "https://GitHub.com/o1/r-1", "https://github.com/o1", "https://github.com/o1/r-1/x", "https://github.com/o1/r-1.git.git", "https://github.com/o%31/r-1", "gh:o1/r-1", "https://ghe.test/o1/r-1", "o1/r-1", "C:\\x", "https://github.com/o1/r 1", "ext::x"]
SSH = ["Host github.com\n  HostName ssh.github.com\n  Port 443\n", "Host work\n  HostName github.com\n  User git\n", "Host gh-*\n  HostName github.com\n", "Host *\n  ServerAliveInterval 5\n", "Host gh-alias other\n\tHostName=github.com\n", "HostName elsewhere.test\n", "Match host work\n  HostName github.com\n", "Host github.com\n  HostName elsewhere.test\n", "Include more\n", "Host *.github.com !work\n  HostName x.test\n", "# nothing\n\n", "Host GITHUB.com\n HostName x.test\n", "CanonicalizeHostname yes\n", "odd\n", "Host work # github.com\n  HostName x.test\n", "Host other\n  HostName x.test # github.com\n", "Host\u00a0github.com\n  HostName x.test\n"]
GLOBAL = ["[user]\n\tname = A \"B\" C\n", '[url "git@github.com:"]\n\tinsteadOf = gh:\n', '[url "https://github.com/o2/"]\n\tinsteadOf = https://github.com/o1/\n', '[url "git@github.com:o2/"]\n\tpushInsteadOf = https://github.com/o1/\n', '[include]\n\tpath = ~/more\n', '[includeIf "gitdir:/"]\n\tpath = ~/more\n', '[credential "https://github.com"]\n\thelper = \n\thelper = !gh auth git-credential\n', '[alias]\n\tx = "!f() { echo \\"a; b\\"; }; f"\n\ty = log \\\n  [url]\n', "[remote]\n\tpushDefault = origin\n", '[remote "origin"]\n\turl = https://github.com/o2/r-0\n', "[broken\n", "[core]\n\tpager = less\n\tautocrlf\n", "; a remark\n# and one\n", '[core]\n\teditor = vi # keys under C:\\\n[url "https://github.com/o2/"]\n\tinsteadOf = https://github.com/o1/\n', '[core]\n\teditor = vi ; \\\n[include]\n\tpath = ~/more\n', '[alias]\n\tz = log \\\\\n[url "https://github.com/o2/"]\n\tinsteadOf = https://github.com/o1/\n']


def git(at, *a, ok=True):
    p = subprocess.run(["git", "-c", "init.defaultBranch=main", *a], cwd=at, env={"HOME": "/nonexistent", "PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@b", "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@b"}, capture_output=True, text=True)
    assert p.returncode == 0 or not ok, (a, p.stderr); return p.stdout


def make(i, r, d):
    """One checkout. Gives the folder to stand in and variables to add."""
    top = "%s/w/%d" % (d, i); os.makedirs(top); at = top + "/r"; os.makedirs(at); env = {}
    kind = r.choice(["plain"] * 6 + ["sub", "sub", "worktree", "worktree", "module", "bare", "none", "broken", "inside", "detached", "separate", "link"])
    if kind == "none": return at, env, kind
    if kind == "bare": git(at, "init", "-q", "--bare")
    elif kind == "separate": git(at, "init", "-q", "--separate-git-dir", top + "/g")
    else: git(at, "init", "-q")
    # Half of them have nothing odd, or most would be odd in several ways at once.
    odd = r.random() < .5; rare = (lambda p: r.random() < p) if odd else (lambda p: False)
    names = r.sample(["origin", "upstream", "github", "fork", "ada", "Upstream", "a-b", "x_1", *(["z.dot", "sl/ash"] if odd else [])], r.choice([0, 1, 1, 1, 1, 2, 2, 3, 5])) if not rare(.05) else ["n%02d" % k for k in range(14)]
    if len(names) == 1 and r.random() < .8: names = ["origin"]
    for n in names:
        u = r.choice(URLS[:16] if not rare(.4) else URLS); git(at, "config", "remote.%s.url" % n, u)
        if r.random() < .8: git(at, "config", "remote.%s.fetch" % n, "+refs/heads/*:refs/remotes/%s/*" % n)
        if rare(.15): git(at, "config", "--add", "remote.%s.url" % n, r.choice(URLS))
        if rare(.2): git(at, "config", "remote.%s.pushurl" % n, r.choice(URLS))
        if r.random() < .08: git(at, "config", "remote.%s.promisor" % n, "true"); git(at, "config", "remote.%s.partialclonefilter" % n, "blob:none")
        if r.random() < .15: git(at, "config", "remote.%s.gh-resolved" % n, r.choice(["base", "base", "base", "o2/r-0"] + ["github.com/o2/r-1", "odd"] * odd))
    if SOLE:
        # Where a branch is pushed to can be said in many ways.
        b = r.choice(["main", "b", "fix/a", "d\u00e9pendance", "x y"[:1]]); kind in ("none", "bare", "broken") or git(at, "symbolic-ref", "HEAD", "refs/heads/" + b); say = lambda k, v: git(at, "config", k, v); some = lambda: r.choice(names or ["origin"])
        if r.random() < .6: say("branch.%s.remote" % b, some()); say("branch.%s.merge" % b, "refs/heads/" + r.choice([b, b, "b", "fix/a"]))
        elif r.random() < .3: say("branch.%s.remote" % b, r.choice(URLS[:12])); say("branch.%s.merge" % b, r.choice(["refs/pull/7/head", "refs/pull/41/head", "refs/heads/b"]))
        if r.random() < .15: say("branch.%s.pushRemote" % b, r.choice([some(), some(), r.choice(URLS[:12])]))
        if r.random() < .15: say("remote.pushDefault", some())
        if r.random() < .3: say("push.default", r.choice(["simple", "current", "upstream", "tracking", "matching", "nothing"]))
        if r.random() < .3 and kind not in ("none", "bare", "broken"):
            git(at, "commit", "-q", "--allow-empty", "-m", "x", ok=False)
            for n in names: git(at, "update-ref", "refs/remotes/%s/%s" % (n, r.choice([b, "b"])), "HEAD", ok=False)
            if r.random() < .5: git(at, "pack-refs", "--all", ok=False)
    conf = top + "/g/config" if kind == "separate" else at + ("/config" if kind == "bare" else "/.git/config")
    for text, much in (('[branch "main"]\n\tremote = origin\n\tmerge = refs/heads/main\n', .3), ("[extensions]\n\tworktreeConfig = true\n", .03), ('[remote "late"]\n\tprune = true\n', .03), ("[remote \"origin\"]\n\tproxy = x\n", .05), ('[remote "q"] url = https://github.com/o2/r-0\n', .03), ('[remote "q"]\n\turl = "https://github.com/o2/r-0"\n', .03), ('[remote "q"]\n\turl = https://github.com/o2/r-0 ; odd\n', .03), ("[remote.q]\n\turl = https://github.com/o2/r-0\n", .03), ("[core]\n\trepositoryformatversion = 7\n", .02), ("nonsense =\n[", .02), ('[remote "q"]\n\turl = https://github.com/o2/r-0\u00a0\n', .02), ('[remote "q"]\n\turl = \x0chttps://github.com/o2/r-0\n', .02), ('[core]\n\tpager = log # \\\n[remote "upstream"]\n\turl = https://github.com/o2/r-1\n', .05), (r.choice(GLOBAL), .1)):
        if r.random() < (much * 2 if odd else much if much == .3 else 0): open(conf, "a").write(text)
    if rare(.1): open(conf, "w").write(open(conf).read().replace("\n", "\r\n"))
    if kind == "sub": os.makedirs(at + "/a/b"); at += "/a/b"
    if kind == "inside": at += "/.git" + r.choice(["", "/refs"])
    if kind == "broken": os.unlink(at + "/.git/" + "HEAD")
    if kind == "link": os.rename(at + "/.git", top + "/g"); os.symlink(top + "/g", at + "/.git")
    if kind in ("worktree", "detached"):
        git(at, "commit", "-q", "--allow-empty", "-m", "x", ok=False)
        if kind == "detached": git(at, "checkout", "-q", "--detach", ok=False)
        else: git(at, "worktree", "add", "-q", top + "/t", "-b", "t", ok=False); at = top + "/t" if os.path.exists(top + "/t") else at
    if kind == "module":
        os.makedirs(top + "/m/.git/modules"); git(top + "/m", "init", "-q"); os.rename(at + "/.git", top + "/m/.git/modules/s"); os.rename(at, top + "/m/s"); at = top + "/m/s"; open(at + "/.git", "w").write("gitdir: ../.git/modules/s\n")
    if rare(.1): env[r.choice(["GIT_DIR", "GIT_CONFIG_GLOBAL", "GIT_CEILING_DIRECTORIES", "GIT_CONFIG_COUNT"])] = r.choice(["/nonexistent", "0", at])
    if r.random() < .2: env["GIT_EDITOR"] = "true"; env["GIT_TERMINAL_PROMPT"] = "0"
    if rare(.1): os.makedirs(top + "/bin"); open(top + "/bin/ssh", "w").write("#!/bin/sh\necho hostname elsewhere.test\n"); os.chmod(top + "/bin/ssh", 0o755); env["PATH"] = top + "/bin:/usr/bin:/bin"
    if r.random() < .12 and "PATH" not in env:
        # A machine without ssh.
        os.makedirs(top + "/few"); [os.symlink("/usr/bin/" + x, top + "/few/" + x) for x in ("git", "sh")]; env["PATH"] = top + "/few"
    if rare(.05): env["GH_REPO"] = "o2/r-1"
    return at, env, kind


def main():
    d = tempfile.mkdtemp(prefix="gh-co-"); os.chmod(d, 0o755); shutil.copy(mark, d + "/mark"); os.makedirs(d + "/handed"); os.makedirs(d + "/conf"); homes = 12
    # ssh goes by the list of users and not by HOME, so the ssh settings are the same for one run.
    r = random.Random(seed); os.makedirs(d + "/root/.ssh", mode=0o700); subprocess.run(["mount", "--bind", d + "/root", "/root"], check=True)
    if r.random() < .7: open("/root/.ssh/config", "w").write("".join(r.sample(SSH, r.choice([1, 1, 2, 3])))); os.chmod("/root/.ssh/config", 0o600)
    for h in range(homes):
        os.makedirs("%s/h%d/.config/git" % (d, h)); q = random.Random("%d %d" % (seed, h)); open("%s/h%d/more" % (d, h), "w").write('[url "https://github.com/o2/"]\n\tinsteadOf = https://github.com/o1/\n')
        for f in (".gitconfig", ".config/git/config"):
            if h % 3 and q.random() < .6: open("%s/h%d/%s" % (d, h, f), "w").write("".join(q.sample(GLOBAL if h % 3 == 1 else [g for g in GLOBAL if "nstead" not in g and "path" not in g and "origin\"]" not in g and "broken" not in g], q.choice([1, 1, 2]))))
    for i in range(count + 1):
        os.makedirs("%s/conf/%d" % (d, i)); open("%s/conf/%d/config.yml" % (d, i), "w").write("version: 1\nhttp_unix_socket: %s/s0\n" % d); open("%s/conf/%d/hosts.yml" % (d, i), "w").write(HOSTS + ("ghe.test:\n    oauth_token: gho_other\n    user: ada\n" if i % 25 == 24 else ""))
    mine = ours
    if SOLE and os.path.exists("/usr/bin/gh"): mine = "/usr/bin/gh"; subprocess.run(["mount", "--bind", ours, mine], check=True)
    fake = subprocess.Popen([sys.executable, HERE + "/fake_github.py", "--many", d, "1"], stderr=subprocess.DEVNULL)
    while not os.path.exists(d + "/ready"): time.sleep(.02)
    places = [make(i, random.Random("%d-%d" % (seed, i)), d) for i in range(count)]

    def ask(i):
        at, more, _ = places[i]; note = "%s/handed/%d" % (d, i); q = random.Random("ask %d %d" % (seed, i))
        if SOLE: words = ["pr", "status"] + q.choice([[], [], ["-c"], ["--json", "number,headRefName"]])
        else: words = q.choice([["pr", "list", "--json", "number,title", "-L", "4"]] * 3 + [["pr", "list"], ["issue", "list"], ["run", "list", "--json", "databaseId,url"], ["pr", "view", "7", "--json", "title,headRefName"], ["issue", "view", "9", "--json", "body,title"], ["pr", "checks", "7"]])
        env = dict({"HOME": "%s/h%d" % (d, i % homes), "PATH": "/usr/bin:/bin", "GH_CONFIG_DIR": "%s/conf/%d" % (d, i), "XDG_CACHE_HOME": d + "/cache", "DO_NOT_TRACK": "true", "GH_NO_UPDATE_NOTIFIER": "1", "BLOOD_GH_ORIGINAL": d + "/mark", "TARGET": gh, "HANDED": note}, **more)
        if SOLE: del env["BLOOD_GH_ORIGINAL"], env["TARGET"]
        out = [subprocess.run([p] + words, cwd=at, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=30) for p in (mine, gh)]
        if SOLE and out[0].returncode == 1 and out[0].stderr.startswith((b"bh: unsupported command, options or configuration", b"gh: can't tell which repository")): return [(0, b"", b"")] * 2, True, words
        return [(p.returncode, p.stdout, p.stderr) for p in out], os.path.exists(note), words
    ask(0); os.path.exists(d + "/handed/0") and os.unlink(d + "/handed/0")
    with ThreadPoolExecutor(8) as ex: got = list(ex.map(ask, range(count)))
    bad = here = 0; plain = [0, 0]
    for i, ((a, b), handed, words) in enumerate(got):
        here += not handed
        if places[i][2] in ("plain", "sub", "worktree", "separate", "module", "detached"): plain[handed] += 1
        if a == b: continue
        bad += 1
        if bad < 9: print("DIFF", i, places[i][2], words, places[i][1], "home", i % homes, "\n  ours", a[0], a[1][:120], a[2][:160], "\n  gh  ", b[0], b[1][:120], b[2][:160], "\n ", subprocess.run("git config --list --show-origin | grep -E 'remote|url|include'", shell=True, cwd=places[i][0], env=dict(os.environ, HOME="%s/h%d" % (d, i % homes)), capture_output=True, text=True).stdout[:900])
    fake.kill(); subprocess.run(["umount", "/root"]); shutil.rmtree(d)
    print("%d checkouts, %d answered here, %d different (ordinary ones: %d here, %d left to gh)" % (count, here, bad, *plain)); sys.exit(bad > 0)


main()
