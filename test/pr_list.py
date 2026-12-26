"""Compare bh and gh pr list on a private Unix socket, including the actual search filters."""
import json, socketserver, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        query = request["query"]
        if "__type(" in query:
            data = {"SearchType": {"enumValues": [{"name": "ISSUE_ADVANCED"}]}}
        else:
            args = request["variables"]
            search = args.get("q")
            start = int(args.get("after") or args.get("endCursor") or 0)
            limit = args["limit"]
            seen.append((search, start, limit))
            count = 0 if search and "author:app/empty " in search else 110
            end = min(count, start + limit)
            draft = bool(search and "draft:true " in search)
            nodes = [dict(number=i, title=f"Fix {i}", isDraft=draft) for i in range(start + 1, end + 1)]
            page = dict(pageInfo=dict(hasNextPage=end < count, endCursor=str(end)))
            if "edges" in query:
                page["edges"] = [dict(node=n) for n in nodes]
            else:
                page["nodes"] = nodes
            data = {"search": page} if search else {"repository": {"pullRequests": page}}
        body = json.dumps({"data": data}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def call(binary, flags, jq=""):
    seen.clear()
    args = [binary, "pr", "list", "-R", "o/r", "--json", "number,title,isDraft", *flags.split()]
    if jq:
        args.extend(["--jq", jq])
    result = subprocess.run(args, env=env, capture_output=True, timeout=10)
    return result.returncode, result.stdout, result.stderr, seen.copy()


bh, gh = sys.argv[1:3]
seen = []
with tempfile.TemporaryDirectory() as home:
    Path(home, "config.yml").write_text(f"version: 1\nhttp_unix_socket: {home}/s\n")
    marker = Path(home, "gh")
    marker.write_text('#!/bin/sh\necho invoked >> "$HOME/handed"\nexit 77\n')
    marker.chmod(0o700)
    env = dict(HOME=home, GH_CONFIG_DIR=home, GH_TOKEN="gho_madeup", PATH=home,
               BLOOD_GH_ORIGINAL=str(marker), DO_NOT_TRACK="true", GH_NO_UPDATE_NOTIFIER="1")
    with socketserver.UnixStreamServer(home + "/s", Handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        for flags, jq in [
            ("-L 101", "length"),
            ("--draft=false -A @me -B main -L 101", ".[].number"),
            ("-d=false --app dependabot -L 1", ""),
            ("--app empty", ""),
            ("--app empty --draft=false", "length"),
            ("-d --draft=false -L 2", ".[] | [.number, .title] | @tsv"),
            ("--draft=0 -d -s all -L 2", ".[].isDraft"),
            ("--app renovate --draft=false -s merged -L 100", "length"),
        ]:
            expected = call(gh, flags, jq)
            got = call(bh, flags, jq)
            assert expected[0] == 0 and expected[3] and got == expected, (flags, expected, got)
        for flags in ["--draft=no", "--app bot --author ada", "--limit 0", "--template x"]:
            code, out, err, calls = call(bh, flags)
            assert code == 1 and not out and err and not calls, (flags, code, out, err, calls)
        assert not Path(home, "handed").exists()
        server.shutdown()
