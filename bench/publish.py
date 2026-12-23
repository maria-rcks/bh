"""Writes the numbers: `publish.py RESULT SECOND_RESULT`, both from `run.sh --rivals`.

The README gets the picture (docs/numbers-dark.svg and -light.svg), the same in words and the count,
docs/numbers.md everything between its two marks. All of it comes from the same results."""
import json, re, sys
from html import escape
from races import races, words as in_words
A, B = [json.load(open(f)) for f in sys.argv[1:3]]
# Not the same work: gitar's cache answers without asking GitHub, and the last two rows have their own words.
APART = {"gitar, its cache"}
NAMES = ["bh", "gh", "gh-rs", "gitar", "cha", "gcli", "hub", "octo", "curl", "xh", "restish"]
group = lambda k: k.split("|")[0]
ms = lambda x: "%.1f" % x if x < 100 else "%.0f" % x


def table(d):
    """Rows as name, {program: its best result}."""
    out = []
    for name, r in d["rows"].items():
        if name.startswith(("mcp", "size")): continue
        best = {}
        for k, x in r.items():
            if k in APART or k == "github-mcp-server": continue
            g = group(k)
            if g not in best or x["ms"] < best[g]["ms"]: best[g] = dict(x, by=k)
        out.append((name, best))
    return out


def verdict(best, what="ms", name=""):
    rest = {k: x for k, x in best.items() if k != "bh" and x.get(what)}; k = min(rest, key=lambda k: rest[k][what]); q = rest[k][what] / best["bh"][what]
    # Two runs of the same build differ by this much.
    # A call that is handed over can only cost more than gh alone, so that is never called level.
    if name.startswith("handed"): return "won" if q > 1.1 else "lost", k, q
    return ("level" if .91 < q < 1.1 else "won" if q > 1 else "lost"), k, q


# The tests in the picture, with everyday words. One that is lost belongs in it.
PICTURE = [("View a pull request", "pr view, title, state and text"), ("Read one repository", "api, one repository"), ("Filter 1,000 pull requests", "api, 1000 pull requests, --jq"), ("Read a diff", "pr diff, 300 KB"), ("Pass a call on to gh", "handed over to gh")]


def count(rows, what):
    c = [verdict(b, what, n)[0] for n, b in rows]; return c.count("won"), c.count("level"), c.count("lost"), len(c)


a, b = table(A), table(B); both = a + b; size = A["rows"]["size on disk, MB"]
t, m = count(both, "ms"), count(both, "mb")
told = lambda c, w: "%s in %d of %d tests, tied in %d, behind in %d" % (w, c[0], c[3], c[1], c[2])
less = lambda q: "%.1fx" % (1 / q) if q < .95 else "%.0f%%" % max(1, 100 / q - 100)
lost = lambda what: [(n + where, verdict(r, what, n)) for rows, where in ((a, ""), (b, " (second set)")) for n, r in rows if verdict(r, what, n)[0] == "lost"]
tests = [(title, "ms", {k: x["ms"] for k, x in dict(a)[name].items()}) for title, name in PICTURE]


def requests(d):
    yield "| | " + " | ".join(n for n in NAMES) + " |"; yield "|---" * (len(NAMES) + 1) + "|"
    for name, best in table(d):
        if "away" in name or name == "--version" or not best["bh"].get("asks"): continue
        yield "| %s | " % name + " | ".join("" if n not in best or not best[n].get("asks") else " + ".join(x for x in ("%d REST" % best[n]["asks"][0] if best[n]["asks"][0] else "", "%d GraphQL" % best[n]["asks"][1] if best[n]["asks"][1] else "") if x) for n in NAMES) + " |"


def full(d):
    yield "| | program | ms | processor, ms | memory, MB |"; yield "|---|---|---|---|---|"
    for name, r in d["rows"].items():
        if name.startswith("size"): continue
        for i, (k, x) in enumerate(sorted(r.items(), key=lambda z: z[1]["ms"])): yield "| %s | %s | %s | %s | %s |" % (name if i == 0 else "", k.replace("|", " and "), ms(x["ms"]), ms(x["cpu"]) if "cpu" in x else "", x["mb"])


said = "\n".join(["%s. %s." % (told(t, "Fastest"), told(m, "Least memory")), "", "Behind in time: " + ("; ".join("%s, %s behind %s" % (n, less(q), k) for n, (_, k, q) in lost("ms")) or "nowhere") + ".", "", "Behind in memory: " + ("; ".join("%s, %s behind %s" % (n, less(q), k) for n, (_, k, q) in lost("mb")) or "nowhere") + "."])
sizes = "\n".join(["| program | MB |", "|---|---|"] + ["| %s | %.2f |" % (k, x["size"]) for k, x in sorted(size.items(), key=lambda z: z[1]["size"])])
numbers = "\n\n".join([said, "## What a call asks GitHub for", "\n".join(requests(A)), "## Size on disk", sizes, "## Every row", "\n".join(full(A)), "## Other sizes, two processors", "The same with other contents and sizes, which weren't looked at while making bh faster.", "\n".join(full(B))])
def put(f, what, new):
    s = open(f).read(); s, n = re.subn(what, lambda z: z[1] + new + z[2], s); assert n == 1, (f, what)
    open(f, "w").write(s)


for mode, svg in races("bh", tests).items(): open("docs/numbers-%s.svg" % mode, "w").write(svg)
put("README.md", r'(<img src="docs/numbers-light.svg" alt=")[^"]*(")', escape(in_words(tests)))
put("README.md", r"(?m)(^)Fastest in [^.]*(\.)", told(t, "Fastest"))
put("docs/numbers.md", r"(?s)(<!-- numbers -->).*(<!-- /numbers -->)", "\n" + numbers + "\n")
print(said)
