"""Results as a Markdown table: `table.py RESULT [NAME]`. NAME is another build measured in turn with `--more NAME=PROGRAM`.
Times from different runs aren't put side by side: the machine changes more between them than the builds do."""
import json, sys
new = json.load(open(sys.argv[1])); old = sys.argv[2] if len(sys.argv) > 2 else None
cell = lambda x: "%s ms, %.0f MB" % ("%.1f" % x["ms"] if x["ms"] < 100 else "%.0f" % x["ms"], x["mb"]) if x else ""
print("| | bh |%s gh | curl and jq |\n|---|---|%s---|---|" % (" %s |" % old if old else "", "---|" if old else ""))
for name, r in new["rows"].items():
    print("| %s | %s |%s %s | %s |" % (name, cell(r["bh"]), " %s |" % cell(r.get(old)) if old else "", cell(r["gh"]), cell(r.get("curl"))))
