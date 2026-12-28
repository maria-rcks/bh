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
            if pages is None:
                count = 0 if search and "author:app/empty " in search else 110
                end = min(count, start + limit)
                draft = bool(search and "draft:true " in search)
                nodes = [dict(number=i, title=f"Fix {i}", isDraft=draft) for i in range(start + 1, end + 1)]
                page = dict(pageInfo=dict(hasNextPage=end < count, endCursor=str(end)))
            else:
                # End the fixture after the scripted pages, even if the client follows a cycle.
                index = len(seen) - 1
                cursor, numbers = pages[index] if index < len(pages) else (None, [])
                nodes = [dict(title=f"Fix {n}") if fields == "title" else dict(number=n) for n in numbers]
                page = dict(pageInfo=dict(hasNextPage=index < len(pages), endCursor=cursor))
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
    args = [binary, "pr", "list", "-R", "o/r", "--json", fields, *flags.split()]
    if jq:
        args.extend(["--jq", jq])
    result = subprocess.run(args, env=env, capture_output=True, timeout=10)
    return result.returncode, result.stdout, result.stderr, seen.copy()


bh, gh = sys.argv[1:3]
seen = []
pages, fields = None, "number,title,isDraft"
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
        for flags in ["-L 2", "-L 2 -l bug"]:
            for fields in ["title", "number"]:
                for pages in [
                    [("1", [9]), ("1", [9])],
                    [("1", [9]), ("1", [])],
                    [("1", [9]), ("2", []), ("1", [])],
                    [(None, [9])],
                    [("", [9])],
                ]:
                    code, out, err, calls = call(bh, flags)
                    assert code == 1 and not out and b"cursor" in err, (flags, fields, pages, code, out, err, calls)
                    assert [c[1] for c in calls] == [0] + [int(c) for c, _ in pages[:-1]], calls
            # A new cursor may lead through a duplicate number and an empty page.
            fields = "number"
            pages = [("1", [9]), ("2", [9]), ("3", []), ("4", [7])]
            expected = call(gh, flags, ".[].number")
            got = call(bh, flags, ".[].number")
            assert expected[:3] == (0, b"9\n7\n", b"") and got == expected, (flags, expected, got)
        assert not Path(home, "handed").exists()
        server.shutdown()
