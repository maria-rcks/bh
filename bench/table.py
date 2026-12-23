"""Results as a Markdown table: `table.py RESULT [OLDER RESULT]`. With an older one, bh's times then are a column too."""
import json, sys
new = json.load(open(sys.argv[1])); old = json.load(open(sys.argv[2]))["rows"] if len(sys.argv) > 2 else None
cell = lambda x: "%s ms, %.0f MB" % ("%.1f" % x["ms"] if x["ms"] < 100 else "%.0f" % x["ms"], x["mb"]) if x else ""
print("| | bh |%s gh | curl and jq |\n|---|---|%s---|---|" % (" bh before |" if old else "", "---|" if old else ""))
for name, r in new["rows"].items():
    best = min(r, key=lambda k: r[k]["ms"]); least = min(r, key=lambda k: r[k]["mb"])
    print("| %s | %s |%s %s | %s |" % (name, cell(r["bh"]), " %s |" % cell(old.get(name, {}).get("bh")) if old else "", cell(r["gh"]), cell(r.get("curl"))))
