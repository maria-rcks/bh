"""Our GraphQL reader against graphql-core, on random and broken documents: `doc_diff.py OURS SEED COUNT`.
Saying yes to anything but a valid query-only document is a failure; saying no to one is only counted."""
import random, subprocess, sys
from graphql import parse, OperationDefinitionNode, FragmentDefinitionNode, OperationType, GraphQLError
r = random.Random(int(sys.argv[2])); N = ["a", "query", "mutation", "subscription", "fragment", "on", "true", "null", "x1", "_", "type"]
ws = lambda: r.choice(["", " ", "\n", ",", " # mutation {x}\n", "\t", "\r\n"]) if r.random() < .3 else ""
n = lambda: r.choice(N); sp = lambda: r.choice([" ", "\n", " #c\n"])
def st(): return r.choice(['""', '"a"', '"\\\\"', '"\\n\\u00e9"', '"}mutation{"', '"""b"""', '"""a "q" \\""" } mutation{x}"""', '"é"', '"\\""', '""""""', '"#"'])
def val(d, v): return r.choice([lambda: "$" + n() if v else "1", lambda: r.choice(["0", "-1", "1.5", "2e10", "1E-3", "-0.0"]), st, n, lambda: "[" + " ".join(val(d + 1, v) for _ in range(r.randrange(3))) + "]" if d < 3 else "1", lambda: "{" + " ".join(n() + ws() + ":" + val(d + 1, v) for _ in range(r.randrange(3))) + "}" if d < 3 else "1"])()
def args(v=True): return "(" + ws() + (" " if r.random() < .5 else ",").join(n() + ":" + ws() + val(0, v) for _ in range(r.randrange(1, 3))) + ")"
def dirs(v=True): return "".join("@" + n() + (args(v) if r.random() < .5 else "") + ws() for _ in range(r.choice([0, 0, 0, 1, 2])))
def field(d): return (n() + ws() + ":" + ws() if r.random() < .3 else "") + n() + ws() + (args() if r.random() < .3 else "") + dirs() + (sel(d + 1) if r.random() < .4 and d < 4 else "")
def sel(d=0): return "{" + ws() + sp().join(r.choice([lambda: field(d)] * 5 + [lambda: "..." + ws() + r.choice([x for x in N if x != "on"]) + " " + dirs(), lambda: "...on " + n() + " " + dirs() + sel(d + 1), lambda: "..." + dirs() + sel(d + 1)] if d < 4 else [n])() for _ in range(r.randrange(1, 4))) + ws() + "}"
def ty(): return r.choice([n, n, lambda: "[" + ty() + "]"])() + r.choice(["", "!"])
def op():
    k = r.choice(["query"] * 9 + ["{"] * 5 + ["fragment"] * 4 + ["mutation", "subscription"])
    if k == "{": return sel()
    if k == "fragment": return "fragment " + r.choice([x for x in N if x != "on"]) + " on " + n() + " " + dirs(False) + sel()
    return k + " " + r.choice(["", n() + " "]) + ("(" + " ".join("$" + n() + ":" + ty() + (" = " + val(0, False) if r.random() < .4 else "") + " " + dirs(False) for _ in range(r.randrange(1, 3))) + ")" if r.random() < .3 else "") + ws() + dirs() + sel()
BAD = ["{", "}", "(", ")", '"', '"""', "\\", "#", "\n", "\r", "...", ".", "$", "@", ":", "!", "=", "|", "&", "mutation", "query", "on", "0", "1a", "\ufeff", "é", "\x01", ",", "[", "-", "\u2028", "extend type A{b:c}"]
def bend(s):
    for _ in range(r.randrange(1, 4)):
        i = r.randrange(len(s) + 1); s = r.choice([lambda: s[:i] + r.choice(BAD) + s[i:], lambda: s[:i] + s[i + r.randrange(1, 6):], lambda: s[:i]])()
    return s
docs = []
for _ in range(int(sys.argv[3])):
    s = (ws() + sp()).join(op() for _ in range(r.choice([1, 1, 1, 2, 3])))
    docs.append(bend(s) if r.random() < .5 else s)
got = subprocess.run([sys.argv[1]], input=b"".join(d.encode() + b"\0" for d in docs), capture_output=True).stdout.decode()
assert len(got) == len(docs), len(got)
both = missed = wrong = no = 0
for d, g in zip(docs, got):
    try:
        ds = parse(d).definitions; ok = all(isinstance(x, FragmentDefinitionNode) or isinstance(x, OperationDefinitionNode) and x.operation == OperationType.QUERY for x in ds) and any(isinstance(x, OperationDefinitionNode) for x in ds)
    except (GraphQLError, RecursionError): ok = False
    if g == "y" and ok: both += 1
    elif g == "y": wrong += 1; print("WRONG YES", repr(d)[:300])
    elif ok:
        missed += 1
        if missed < 4: print("missed", repr(d)[:200])
    else: no += 1
print(both, "queries taken,", no, "refused rightly,", missed, "valid ones left,", wrong, "wrongly taken"); sys.exit(wrong > 0)
