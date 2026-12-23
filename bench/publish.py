"""Writes the numbers into README.md and docs/numbers.md: `publish.py RESULT SECOND_RESULT`, both from
`run.sh --rivals`. Everything between the marks `<!-- numbers -->` and `<!-- /numbers -->` is replaced."""
import json, re, sys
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


def words(best, what="ms", up="faster", down="slower", name=""):
    v, k, q = verdict(best, what, name)
    return "level with %s" % k if v == "level" else "**%.1fx %s** than %s" % (q, up, k) if v == "won" else ("%.1fx" % (1 / q) if q < .95 else "%.0f%%" % max(1, 100 / q - 100)) + " %s than %s" % (down, k)


def lines(rows, names):
    yield "| | " + " | ".join(names) + " | against the best other |"; yield "|---" * (len(names) + 2) + "|"
    for name, best in rows: yield "| %s | " % name + " | ".join(ms(best[n]["ms"]) if n in best else "" for n in names) + " | %s |" % words(best, name=name)


def count(rows, what):
    c = [verdict(b, what, n)[0] for n, b in rows]; return c.count("won"), c.count("level"), c.count("lost"), len(c)


a, b = table(A), table(B); both = a + b; size = A["rows"]["size on disk, MB"]; view = next(r for n, r in a if n.startswith("pr view"))
t, m = count(both, "ms"), count(both, "mb")
near = [(n, r) for n, r in a if "away" not in n]; far = [(n, r) for n, r in a if "away" in n and n.startswith(("pr view", "pr diff"))]
tail = ["| Memory for `pr view`, MB | " + " | ".join("%.1f" % view[n]["mb"] if n in view else "" for n in NAMES) + " | %s |" % words(view, "mb", "less", "more"),
        "| Size on disk, MB | " + " | ".join("%.1f" % size[n]["size"] if n in size else "" for n in NAMES) + " | |"]
told = lambda c, w: "%s in %d of %d rows, level in %d, behind in %d" % (w, c[0], c[3], c[1], c[2])
less = lambda q: "%.1fx" % (1 / q) if q < .95 else "%.0f%%" % max(1, 100 / q - 100)
lost = lambda what: [(n + where, verdict(r, what, n)) for rows, where in ((a, ""), (b, " (second set)")) for n, r in rows if verdict(r, what, n)[0] == "lost"]
readme = "\n".join(["Milliseconds, the lowest wins:", ""] + list(lines(near + far, NAMES)) + tail + ["", told(t, "Fastest of all") + ". " + told(m, "Least memory") + "."])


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


said = "\n".join(["%s. %s." % (told(t, "Fastest of all"), told(m, "Least memory")), "", "Behind in time: " + ("; ".join("%s, %s behind %s" % (n, less(q), k) for n, (_, k, q) in lost("ms")) or "nowhere") + ".", "", "Behind in memory: " + ("; ".join("%s, %s behind %s" % (n, less(q), k) for n, (_, k, q) in lost("mb")) or "nowhere") + "."])
sizes = "\n".join(["| program | MB |", "|---|---|"] + ["| %s | %.2f |" % (k, x["size"]) for k, x in sorted(size.items(), key=lambda z: z[1]["size"])])
numbers = "\n\n".join([said, "## What a call asks GitHub for", "\n".join(requests(A)), "## Size on disk", sizes, "## Every row", "\n".join(full(A)), "## Other sizes, two processors", "The same with other contents and sizes, which weren't looked at while making bh faster.", "\n".join(full(B))])
for f, x in (("README.md", readme), ("docs/numbers.md", numbers)):
    s = open(f).read(); assert s.count("<!-- numbers -->") == 1 == s.count("<!-- /numbers -->"), f
    open(f, "w").write(re.sub(r"(?s)(<!-- numbers -->).*(<!-- /numbers -->)", lambda z: z[1] + "\n" + x + "\n" + z[2], s))
print(said)
