"""Compares our jq with the one gh uses: `jq_diff.py OURS ORACLE [seed] [count]`. Exit 1 on a difference."""
import json, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HAND = open(__file__.replace("jq_diff.py", "jq_cases.txt"), encoding="utf-8").read().split("\n")
STR = ["", "a", "b", "ab", "main", "feat: x", "a\tb\n\"q\" \\", "é☃", "😀x", "<b>&", "\u2028", "\x7f", "2024-01-02T03:04:05Z", "3", "-4", " pad ", "a,b,c", "OPEN", "null", "it's", "Kelvin \u212a ſs K_1", "tab\x0bv\u00a0é-ü", "x" * 40, "日本" * 9, "1.50", "+7", "1e3", ".5"]
KEYS = ["a", "b", "name", "id", "state", "user", "labels", "é", "a b", "n"]


def value(r, d=0):
    k = r.randrange(9 if d < 4 else 6)
    if k == 0: return None
    if k == 1: return r.random() < 0.5
    if k == 2: return r.choice([0, 1, -1, 2, 3, 10, 1234567890123, 0.5, -2.25, 1e-7, 1e21, 123456.789, 100])
    if k < 6: return r.choice(STR)
    if k == 6: return [value(r, d + 1) for _ in range(r.randrange(5))]
    if k == 7:
        shape = r.sample(KEYS, 3)
        return [{x: value(r, d + 2) for x in shape} for _ in range(r.randrange(4))]
    return {x: value(r, d + 1) for x in r.sample(KEYS, r.randrange(6))}


def lit(r): return json.dumps(r.choice(STR), ensure_ascii=r.random() < 0.3).replace("\\u2028", "x")


def path(r):
    s = r.choice([".", ".[]", ".[0]", ".[-1]", ".a", ".b", ".name", ".user", '."a b"', '.["id"]', ".[1:]", ".[:2]", ".[:-1]", ".[]?", ".[0.5:]", ".[:1.5]", ".[:-0.5]", ".[-1.5:]"])
    for _ in range(r.randrange(3)): s += r.choice([".a", ".id", "[]", "[0]", "?", ".user", "[]?", ".labels", "[-2:]"])
    return s.replace("..", ".")


ZERO = "abs length keys add any all type tostring tonumber tojson to_entries from_entries sort unique min max first last reverse flatten ascii_downcase ascii_upcase not values nulls strings numbers arrays objects scalars iterables booleans trim ltrim rtrim floor ceil recurse empty utf8bytelength error fromjson".split()
ONE_F = "map select sort_by group_by unique_by min_by max_by with_entries any all add first last isempty map_values".split()
ONE_V = "has contains inside startswith endswith ltrimstr rtrimstr split join index rindex indices nth flatten test scan splits match capture".split()
RE = ["a", "^a", "b$", "[a-c]+", "(a)(b)?", "\\\\d+", "(?<x>[a-z]+)", "x|ab|a", ".", "\\\\s", "^$", "(?<y>\\\\d+)-(?<m>\\\\d+)", "[^a]", "A", "\\\\bma", "a*", "\\\\w+", "[\\\\s\\\\S]", "[\\\\W_]+", "\\\\D", "s\\\\b", "[^\\\\w]", "\\\\Bk"]


def cond(r, d=0):
    """A condition built from the parts that gojq turns into jumps, where it gets a few filters wrong."""
    k = r.randrange(11 if d < 4 else 3); e = lambda: cond(r, d + 1)
    if k == 0: return path(r)
    if k == 1: return r.choice(["1", "{}", "[]", "null", "false", "true", "{a: 1}", '"x"', "[1]", "-1"])
    if k == 2: return r.choice([".", ".[]?", "empty", "not", ".id?"])
    if k < 8: return f"({e()} {['or', 'and', '|', ',', '//'][k - 3]} {e()})"
    if k == 8: return f"(if {e()} then {e()} else {e()} end)"
    if k == 9: return f"({e()} as $v | {e()})"
    return r.choice(["[%s]", "select(%s)", "any(.[]?; %s)", "(try %s)", "isempty(%s)", "first(%s)", "{a: (%s)}"]) % e()


def told(r):
    """A value written out behind something that isn't a plain step, where gojq is wrong in places."""
    fixed = lambda: r.choice(['"\\(1)"', '"a\\(true)b"', '"\\("x")"', '"\\(1)\\(null)"', '"\\([1])"', '"\\(-1)"', '"\\("\\(2)")"', '@text "\\(3)"', '@json "\\("q")"', '"plain"', "1", "[2]", "{b:1}"])
    ahead = r.choice(["if .a then 1 else 2 end", ".a or .b", ".a and true", "[1]", "(.a, 2)", ".a // 3", "(1 + .n?)", ".a", "-1", '"z"'])
    return r.choice(["{x: (%s | %s)}", "%s | %s", "[%s | %s]", "{(%s | %s): 1}?", "(%s | %s) as $v | $v", ".[]? | (%s | %s)"]) % (ahead, fixed())


def asked(r): return told(r) if r.random() < .3 else r.choice(["if %s then .id? else 5 end", "select(%s) | .id?", "%s and .a?", "%s or .b?", "[.[]? | select(%s)]", "if %s then . end"]) % cond(r)


def expr(r, d=0):
    k = r.randrange(24 if d < 4 else 5)
    e = lambda: expr(r, d + 1)
    if k < 4: return path(r)
    if k == 4: return r.choice(["1", "0", "2", "1.5", "null", "true", "false", lit(r), "[]", "{}", "$v"]) if d else path(r)
    if k < 8: return f"{e()} | {e()}" if d == 0 else f"({e()} | {e()})"
    if k == 8: return r.choice(ZERO)
    if k == 9: return f"{path(r)} | {r.choice(ZERO)}" if d == 0 else f"({path(r)} | {r.choice(ZERO)})"
    if k < 12: return f"{r.choice(ONE_F)}({e()})"
    if k == 12:
        f = r.choice(ONE_V)
        a = f'"{r.choice(RE)}"' if f in ("test", "scan", "splits", "match", "capture") else r.choice([lit(r), "0", "1", ".a", '","'])
        return f"{f}({a})"
    if k == 13: return "[" + e() + "]"
    if k == 14: return "{" + ", ".join(r.choice(["a", "id", f"x: {path(r)}", f'"k": ({e()})', f"n: ({e()})", f"({lit(r)}): {path(r)}"]) for _ in range(r.randrange(1, 4))) + "}"
    if k == 15: return f"({e()} {r.choice(['==', '!=', '<', '>', '<=', '>=', '+', '-', '*', '/', '%', 'and', 'or', '//'])} {e()})"
    if k == 16: return f"({e()}, {e()})"
    if k == 17: return f"if {e()} then {e()} " + (f"else {e()} " if r.random() < 0.7 else "") + "end"
    if k == 18: return '"' + r.choice(["", "x ", "#"]) + f"\\({e()})" + r.choice(["", " \\(.id)", "!"]) + '"'
    if k == 19: return f"[{e()}] | " + r.choice(["@tsv", "@csv", "@json", "@sh", "@text", "@html", "@uri", "@base64"]) if d == 0 else r.choice(["@json", "@text", "@html", "@base64"])
    if k == 20: return r.choice([f"({e()} as $v | {e()})", f"{e()} {r.choice(['+', ',', '|', '//', 'and', '*'])} {e()} as $v | {e()}"])
    if k == 21: return f"try {path(r)} catch {r.choice(['null', '0', 'empty', '.', '.', lit(r)])}" if d == 0 else f"(try {path(r)})"
    if k == 22: return f"reduce {path(r)} as $v (0; . + ({e()}))" if d == 0 else f"[limit({r.randrange(4)}; {e()})]"
    if r.random() < .1: return r.choice(["error", f"error({e()})", f"{path(r)} * {path(r)}", f"map_values({path(r)})", f"try error({e()}) catch .", f"range({path(r)} | length? | . % 9)", f"[range({path(r)} | tojson | length; {r.randrange(99)})]", f'test("{r.choice(RE)}"; "i")', f'[match("{r.choice(RE)}"; "gi").string]', f'split("{r.choice(RE)}"; "g")'])
    a, b = r.choice(RE), r.choice(["", "-", "<\\\\(.x)>".replace("\\\\", "\\")])
    return f'{r.choice(["sub", "gsub"])}("{a}"; "{b}")'


def ask(prog, cases):
    blob = b"".join(f.encode() + b"\0" + j.encode() + b"\0" for f, j in cases)
    p = subprocess.run([prog] + (["new"] if "new" in sys.argv else []), input=blob, capture_output=True)
    got = p.stdout.split(b"\0")[:-1]
    if len(got) != len(cases):
        if len(cases) == 1: return [b"CRASH " + p.stderr[:200]]
        m = len(cases) // 2
        return ask(prog, cases[:m]) + ask(prog, cases[m:])
    return got


def main():
    ours, oracle = sys.argv[1:3]
    r = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    count = int(sys.argv[4]) if len(sys.argv) > 4 else 20000
    doc = json.dumps({"a": [1, 2, None], "b": {"id": 7}, "name": "main", "id": 12, "state": "OPEN", "user": {"login": "ada", "id": 1e21}, "n": -2.5,
                      "labels": [{"name": "bug", "id": 2, "a": "x"}, {"name": "a11y", "id": 1, "a": None}], "body": "l1\r\nl2 <b> 😀", "statuses": ["SUCCESS", "FAILURE", "SUCCESS"]})
    hand = [(h, doc) for h in HAND if h and not h.startswith("##")]
    cases = hand + [(asked(r) if r.random() < .2 else expr(r), json.dumps(value(r), ensure_ascii=r.random() < 0.5)) for _ in range(count)]
    lots = [cases[i:i + 500] for i in range(0, len(cases), 500)]
    with ThreadPoolExecutor(12) as ex:
        mine = [x for l in ex.map(lambda c: ask(ours, c), lots) for x in l]
        want = [x for l in ex.map(lambda c: ask(oracle, c), lots) for x in l]
    bad = left = same = late = 0
    for i, ((f, j), m, w) in enumerate(zip(cases, mine, want)):
        if m == b"!": late += 1; print("LATE", f, "\n  on  ", j[:300]) if late < 9 else None; continue
        if m == b"?":
            left += 1
            if i < len(hand): print("left to the original:", f)
            continue
        if m == w: same += 1; continue
        bad += 1
        if bad <= 25: print("DIFF", f, "\n  on  ", j[:300], "\n  ours", m[:200], "\n  gh  ", w[:200])
    print(f"{same} equal, {bad} different, {left} left to the original, {late} given up on the way, of {len(cases)}")
    sys.exit(bad + late > 0)


main()
