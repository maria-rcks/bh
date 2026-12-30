"""Compare bh and gh pr, release and repository lists on a private Unix socket, including the actual search filters."""
import gzip, itertools, json, socketserver, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        seen.append(self.path)
        if replies:
            page = len(seen)
            self.protocol_version = "HTTP/1.1"
            self.close_connection = True
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            data = replies[page - 1]
            if chunked:
                self.send_header("Transfer-Encoding", "chunked")
                data = b"%x\r\n%s\r\n0\r\n\r\n" % (len(data), data)
            else:
                self.send_header("Content-Length", str(len(data)))
            if compressed:
                self.send_header("Content-Encoding", "gzip")
            if page < len(replies):
                self.send_header("Link", f'<https://api.github.com{paths[page]}>; rel="next"')
            self.end_headers()
            self.wfile.write(data[:-missing] if page == cut and missing else data)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(packed)))
        self.end_headers()
        self.wfile.write(packed)

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        query = request["query"]
        if 'name: "Release"' in query:
            data = {"Release": {"fields": [{"name": "immutable"}]}}
        elif "repositories(" in query or "RepositoryListSearch" in query:
            args = request["variables"]
            index = len(seen)
            seen.append((args.get("endCursor"), args["perPage"]))
            cursor, names = pages[index] if index < len(pages) else (None, [])
            nodes = []
            for name in names:
                language = "Rust" if name == "rust" else "Go"
                # gh uses search for language filtering. bh filters repository pages locally.
                if "language:Go" in args.get("query", "") and language != "Go":
                    continue
                node = dict(nameWithOwner="o/" + name)
                if "primaryLanguage" in query:
                    node["primaryLanguage"] = {"name": language}
                if "description" in query:
                    node.update(description="project", visibility="PUBLIC", isFork=False, isArchived=False,
                                pushedAt="2026-01-02T00:00:00Z")
                nodes.append(node)
            info = dict(hasNextPage=index < len(pages), endCursor=cursor)
            if cursor == "missing":
                del info["endCursor"]
            metadata = cursor if isinstance(cursor, dict) else {"pageInfo": info}
            conn = dict(nodes=nodes, **metadata)
            if "RepositoryListSearch" in query:
                data = {"search": conn}
            else:
                root = "repositoryOwner" if "repositoryOwner" in query else "viewer"
                data = {root: {"repositories": conn}}
                if "login" in query:
                    data[root]["login"] = "o"
        elif "releases(" in query:
            args = request["variables"]
            index = len(seen)
            seen.append((args.get("endCursor"), args["perPage"]))
            # Stop after the scripted pages even if the client follows a cycle.
            cursor, tags = pages[index] if index < len(pages) else (None, [])
            if isinstance(tags, dict):
                rows = tags  # Supply missing or null nodes verbatim.
            else:
                rows = {"nodes": [tag if isinstance(tag, dict) else dict(
                    tagName=tag, name=tag, isDraft=tag == "draft", isPrerelease=tag == "rc",
                    isLatest=False, immutable=False, createdAt="2026-01-01T00:00:00Z",
                    publishedAt="2026-01-02T00:00:00Z") for tag in tags]}
            info = dict(hasNextPage=index < len(pages), endCursor=cursor)
            metadata = cursor if isinstance(cursor, dict) else {"pageInfo": info}
            data = {"repository": {"releases": {**rows, **metadata}}}
        elif "__type(" in query:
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
                nodes = [n if isinstance(n, dict) else dict(title=f"Fix {n}") if fields == "title" else dict(number=n)
                         for n in numbers]
                # A dict supplies the exact pagination metadata, including omitted fields.
                if isinstance(cursor, dict):
                    page = cursor.copy()
                else:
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


def call(binary, flags, jq="", command="pr"):
    seen.clear()
    args = [binary, command, "list"]
    if command != "repo":
        args.extend(["-R", "o/r"])
    args.extend(flags.split())
    if command == "pr" and fields:
        args.extend(["--json", fields])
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
        # Stop at the cut page, even if it advertises another. Exercise both
        # buffered output and a completed page already flushed past PAGES_HELD.
        paths = ["/repos/o/r/pulls?per_page=2" + (f"&page={i}" if i > 1 else "") for i in range(1, 4)]
        for compressed, chunked in itertools.product([False, True], repeat=2):
            cases = [(1, 0, 13, None), (2, 0, 13, None), (3, 0, 5, None), (3, 4_194_320, 13, None), (2, 0, 7, None)]
            if compressed:
                # Damage the magic, CRC or size. An early HTTP close after the
                # gzip trailer must not conceal an error already in the member.
                short = 8 if chunked else 1
                cases += [(1, 0, 0, 0), (2, 0, short, 0), (2, 0, 0, -8), (3, 0, short, -8), (2, 0, 0, -4)]
            for cut, size, missing, damage in cases:
                replies = []
                for page in range(1, 4):
                    data = json.dumps([{"title": "x" * (size if page == 1 else 0) + str(page)}, {"title": "end"}]).encode()
                    if page == cut and missing == 5:
                        data = json.dumps(["hello\x01"]).encode()
                    if page == cut and (missing == 7 or damage == -8):
                        # Several output buffers, even when jq or --silent discards the page.
                        data = json.dumps([{"title": "abc", "body": "界" * 60000}] * 3, ensure_ascii=False).encode()
                    if compressed:
                        data = gzip.compress(data, 1)
                        if page == cut and damage is not None:
                            data = bytearray(data)
                            data[damage] ^= 1
                            data = bytes(data) + (b"x" if missing else b"")
                    replies.append(data)
                for flags in [[], ["--jq", ".[].title"], ["--slurp"], ["--silent"]]:
                    for binary in [gh, bh]:
                        seen.clear()
                        result = subprocess.run([binary, "api", paths[0][1:], "--paginate", *flags],
                                                env=env, capture_output=True, timeout=10)
                        assert seen == paths[:cut], seen
                        error = b"unexpected EOF\n"
                        if damage is not None:
                            error = b"gzip: invalid header\n" if damage == 0 else b"gzip: invalid checksum\n"
                        assert result.returncode == 1 and result.stderr == error, result.stderr
                        if binary == gh:
                            expected = result.stdout
                        else:
                            assert result.stdout == expected, (compressed, chunked, cut, size, flags, len(result.stdout), len(expected))
        replies = None
        # Large compressed arrays cross many decoder boundaries. A broken final
        # element must not let earlier results escape, even for an unused field.
        rows = [dict(number=i, title="fix 🚀", user=dict(login="ada"), body="界" * 4096) for i in range(100)]
        args = ["api", "repos/o/r/pulls", "--jq", ".[] | [.number, .title, .user.login] | @tsv"]
        # A single body can exceed a 128 KiB decode step. Read a field after
        # it too, including when the object begins just before a boundary.
        for index in [None, 0, 95, 99]:
            data = rows.copy()
            if index is not None:
                data[index] = dict(body="日本語한글界" * 10000, number=index, title="fix 🚀", user=dict(login="ada"))
            raw = json.dumps(data, ensure_ascii=False).encode()
            for payload in [raw, raw[:-1] + b',{"unused":}]']:
                packed = gzip.compress(payload, 1)
                for binary in [gh, bh]:
                    seen.clear()
                    result = subprocess.run([binary, *args], env=env, capture_output=True, timeout=10)
                    assert seen == ["/repos/o/r/pulls"], seen
                    if payload == raw:
                        expected = "".join(f"{i}\tfix 🚀\tada\n" for i in range(100)).encode()
                        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b""), result
                    else:
                        assert result.returncode == 1 and not result.stdout and result.stderr, result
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
            longer = flags.replace("-L 2", "-L 3")
            for prefix in [[], [("1", [9])]]:
                for metadata in [{}, {"pageInfo": None}, {"pageInfo": {}}, {"pageInfo": {"hasNextPage": None}},
                                 {"pageInfo": {"hasNextPage": "false"}}, {"pageInfo": {"hasNextPage": 0}}]:
                    pages = prefix + [(metadata, [7])]
                    code, out, err, calls = call(bh, longer)
                    assert code == 1 and not out and err, (flags, pages, code, out, err, calls)
                    assert [c[1:] for c in calls] == ([(0, 3), (1, 2)] if prefix else [(0, 3)]), calls
                    assert all(bool(c[0]) == ("-l bug" in flags) for c in calls), calls
                pages = prefix + [({"pageInfo": {"hasNextPage": False}}, [7])]
                code, out, err, calls = call(bh, longer, ".[].number")
                assert (code, out, err) == (0, b"9\n7\n" if prefix else b"7\n", b""), (flags, pages, code, out, err)
                assert len(calls) == len(pages), calls
            # No continuation is needed once the requested number of distinct PRs is available.
            pages = [("1", [9]), ({}, [7])]
            code, out, err, calls = call(bh, flags, ".[].number")
            assert (code, out, err) == (0, b"9\n7\n", b"") and len(calls) == 2, (flags, code, out, err, calls)
        final = {"pageInfo": {"hasNextPage": False}}
        fields = None
        local = dict(number=1, title="Local", headRefName="topic", state="OPEN", isDraft=False,
                     isCrossRepository=False, createdAt="2026-01-01T00:00:00Z")
        fork = dict(local, number=2, title="Fork", headRepositoryOwner={"login": "ada"},
                    isCrossRepository=True, isDraft=True)
        for flags in ["-L 2", "-L 2 -l bug"]:
            for key in ["isCrossRepository", "isDraft"]:
                for value in ["missing", None, "false", 0]:
                    node = fork.copy()
                    if value == "missing":
                        del node[key]
                    else:
                        node[key] = value
                    for pages in [[(final, [local, node])], [("1", [local]), (final, [node])]]:
                        code, out, err, calls = call(bh, flags)
                        assert code == 1 and not out and err and len(calls) == len(pages), (flags, pages, code, out, err)
                        if value in ["missing", None]:
                            assert key.encode() in err, err
            for state in ["OPEN", "CLOSED", "MERGED"]:
                node = dict(fork, state=state)
                if state != "OPEN":
                    del node["isDraft"]
                pages = [("1", [local]), (final, [node])]
                code, out, err, calls = call(bh, flags + " -s all")
                assert code == 0 and not err and len(calls) == 2, (flags, state, code, err, calls)
                rows = [line.split(b"\t")[2:4] for line in out.splitlines()]
                assert rows == [[b"topic", b"OPEN"], [b"ada:topic", b"DRAFT" if state == "OPEN" else state.encode()]], rows
        fields = "number"
        pages = [(final, [1, 2])]
        code, out, err, _ = call(bh, "-L 2")
        assert code == 0 and not err and json.loads(out) == [{"number": 1}, {"number": 2}], (out, err)
        for output in ["", " --json tagName"]:
            flags = "-L 2 --exclude-drafts --exclude-pre-releases" + output
            pages = [("a", ["v3"]), ("b", []), ("c", ["draft", "rc"]), ("d", ["v2", "v1"])]
            expected = call(gh, flags, command="release")
            got = call(bh, flags, command="release")
            assert got == expected and got[0] == 0 and not got[2], (flags, expected, got)
            assert b"v3" in got[1] and b"v2" in got[1] and b"v1" not in got[1], got
            assert got[3] == [(None, 2), ("a", 2), ("b", 2), ("c", 2)], got
            for pages in [
                [("a", ["v3"]), ("a", ["v3"])],
                [("a", ["v3"]), ("a", [])],
                [("a", ["draft"]), ("a", ["rc"])],
                [("a", ["v3"]), ("b", ["draft"]), ("a", ["rc"])],
                [(None, ["v3"])],
                [("", ["v3"])],
            ]:
                code, out, err, calls = call(bh, flags, command="release")
                assert code == 1 and not out and b"cursor" in err, (flags, pages, code, out, err, calls)
                assert [c[0] for c in calls] == [None] + [cursor for cursor, _ in pages[:-1]], (pages, calls)
            for prefix in [[], [("a", ["v3"])]]:
                for cursor, suffix in [(final, []), ("b", [(final, ["v2"])])]:
                    expected = [(None, 2)] + ([("a", 2)] if prefix else [])
                    for rows in [{}, {"nodes": None}]:
                        pages = prefix + [(cursor, rows)] + suffix
                        code, out, err, calls = call(bh, flags, command="release")
                        assert code == 1 and not out and b"nodes" in err, (flags, pages, code, out, err)
                        assert calls == expected, calls
                    pages = prefix + [(cursor, [])] + suffix
                    code, out, err, calls = call(bh, flags, command="release")
                    assert code == 0 and not err and calls == expected + ([("b", 2)] if suffix else []), calls
                    tags = [r["tagName"] for r in json.loads(out)] if output else [line.split()[0] for line in out.decode().splitlines()]
                    assert tags == (["v3"] if prefix else []) + (["v2"] if suffix else []), tags
        for tag in [{}, {"tagName": None}, {"tagName": ""}, {"tagName": 0}, {"tagName": False}]:
            pages = [("a", ["v3"]), (final, [dict(name="Title", **tag)])]
            for output in ["", " --json tagName"]:
                code, out, err, calls = call(bh, "-L 2" + output, command="release")
                assert code == 1 and not out and err, (output, tag, code, out, err)
                assert calls == [(None, 2), ("a", 2)], calls
            if tag.get("tagName") in (None, ""):
                code, out, err, calls = call(bh, "-L 2 --json name", command="release")
                assert code == 0 and not err and json.loads(out) == [{"name": "v3"}, {"name": "Title"}], (tag, out, err)
        # Neither excluded nor over-limit releases need a tag.
        pages = [("a", [{"isDraft": True}, "v3"]), (final, ["v2", {"isDraft": False}])]
        code, out, err, calls = call(bh, "-L 2 --exclude-drafts --json tagName", command="release")
        assert code == 0 and not err and json.loads(out) == [{"tagName": "v3"}, {"tagName": "v2"}], (out, err)
        both = "--exclude-drafts --exclude-pre-releases"
        for output in ["", " --json tagName,name,publishedAt"]:
            for exclusion in ["", both]:
                flags = "-L 2 " + exclusion + output
                for entry in [None, False, 0, "bad", []]:
                    pages = [("a", ["v3"]), (final, {"nodes": [entry]})]
                    code, out, err, calls = call(bh, flags, command="release")
                    assert code == 1 and not out and err, (flags, entry, code, out, err)
                    assert calls == [(None, 2), ("a", 2)], calls
                # Nullable fields are valid, and the trailing null is beyond the requested limit.
                release = dict(tagName="v2", name=None, publishedAt=None, createdAt="2026-01-01T00:00:00Z",
                               isLatest=False, isDraft=False, isPrerelease=False)
                pages = [("a", ["v3"]), (final, {"nodes": [release, None]})]
                code, out, err, calls = call(bh, flags, command="release")
                assert code == 0 and not err and calls == [(None, 2), ("a", 2)], (flags, code, err, calls)
                if output:
                    assert json.loads(out)[1] == dict(tagName="v2", name="", publishedAt="0001-01-01T00:00:00Z"), out
                else:
                    assert out.splitlines()[1] == b"v2\t\tv2\t2026-01-01T00:00:00Z", out
        for key in ["isLatest", "isDraft", "isPrerelease"]:
            for value in ["missing", None, "false", 0]:
                node = dict(tagName="v2", isLatest=False, isDraft=False, isPrerelease=False)
                if value == "missing":
                    del node[key]
                else:
                    node[key] = value
                pages = [("a", ["v3"]), (final, [node])]
                code, out, err, calls = call(bh, "-L 2", command="release")
                assert code == 1 and not out and err and calls == [(None, 2), ("a", 2)], (node, code, out, err, calls)
                if value in ["missing", None]:
                    assert key.encode() in err, err
                    code, out, err, _ = call(bh, "-L 2 --json tagName", command="release")
                    assert code == 0 and not err and json.loads(out) == [{"tagName": "v3"}, {"tagName": "v2"}], out
        # Lower priority flags are unnecessary after a match, as are badges on skipped rows.
        for badges, label in [
            (dict(isLatest=True), b"Latest"),
            (dict(isLatest=False, isDraft=True), b"Draft"),
            (dict(isLatest=False, isDraft=False, isPrerelease=True), b"Pre-release"),
            (dict(isLatest=False, isDraft=False, isPrerelease=False), b""),
        ]:
            pages = [("a", ["v3"]), (final, [dict(tagName="v2", **badges), {"tagName": "extra"}])]
            code, out, err, _ = call(bh, "-L 2", command="release")
            assert code == 0 and not err and out.splitlines()[1].split(b"\t")[1] == label, (badges, out, err)
        pages = [(final, [{"isDraft": True}, "v2"])]
        code, out, err, _ = call(bh, "--exclude-drafts", command="release")
        assert code == 0 and not err and out.startswith(b"v2\t"), (out, err)
        for option, key, other in [("--exclude-drafts", "isDraft", "isPrerelease"),
                                   ("--exclude-pre-releases", "isPrerelease", "isDraft")]:
            for prefix in [[], [("a", ["v3"])]]:
                for value in ["missing", None, "false", 0]:
                    node = {"tagName": "unknown", other: False}
                    if value != "missing":
                        node[key] = value
                    pages = prefix + [(final, [node, "v2"])]
                    for flags in [option, both]:
                        code, out, err, calls = call(bh, flags + " -L 2 --json tagName", command="release")
                        assert code == 1 and not out and err, (flags, pages, code, out, err)
                        assert calls == ([(None, 2), ("a", 2)] if prefix else [(None, 2)]), calls
                        if value in ["missing", None]:
                            assert key.encode() in err, err
            # Inactive flags, already excluded rows and rows past the limit need no extra metadata.
            for flags, node, expected in [
                ("", {"tagName": "v2"}, ["v2", "v1"]),
                (option, {"tagName": "v2", key: False}, ["v2", "v1"]),
                (both, {"tagName": "excluded", other: True}, ["v1"]),
            ]:
                pages = [(final, [node, "v1"])]
                code, out, err, calls = call(bh, flags + " -L 2 --json tagName", command="release")
                assert code == 0 and not err and [r["tagName"] for r in json.loads(out)] == expected, (flags, out, err)
            pages = [("a", ["v3"]), (final, ["v2", {"tagName": "unknown"}])]
            code, out, err, calls = call(bh, option + " -L 2 --json tagName", command="release")
            assert code == 0 and not err and [r["tagName"] for r in json.loads(out)] == ["v3", "v2"], (out, err)
        for flags in ["-L 2 --json nameWithOwner", "o -L 2", "o --language Go -L 2", "o --language Go -L 2 --json nameWithOwner"]:
            filtered = "--language" in flags
            pages = [("a", ["first"]), ("b", []), ("c", ["rust"]), ("d", ["second", "extra"])]
            expected = call(gh, flags, command="repo")
            got = call(bh, flags, command="repo")
            assert got[:3] == expected[:3] and got[0] == 0 and not got[2], (flags, expected, got)
            second = b"o/second" if filtered else b"o/rust"
            assert b"o/first" in got[1] and second in got[1] and b"o/extra" not in got[1], got
            calls = [(None, 100), ("a", 100), ("b", 100), ("c", 100)] if filtered else [(None, 2), ("a", 1), ("b", 1)]
            assert got[3] == calls, got
            for pages in [
                [("a", ["first"]), ("a", ["first"])],
                [("a", ["first"]), ("a", [])],
                [("a", ["rust"]), ("a", ["rust"])],
                [("a", ["first"]), ("b", []), ("a", ["rust"])],
                [("missing", ["first"])],
                [(None, ["first"])],
                [("", ["first"])],
            ]:
                code, out, err, calls = call(bh, flags, command="repo")
                assert code == 1 and not out and b"cursor" in err, (flags, pages, code, out, err, calls)
                assert [c[0] for c in calls] == [None] + [cursor for cursor, _ in pages[:-1]], (pages, calls)
        # Count only visible rows when deciding whether a missing continuation can truncate the list.
        for command, flags, hidden, size in [
            ("release", "--exclude-drafts --exclude-pre-releases --json tagName", ["draft", "rc"], 3),
            ("repo", "o --language Go --json nameWithOwner", ["rust"], 100),
        ]:
            for prefix in [[], [("a", ["first"])]]:
                expected = [(None, size)] + ([("a", size)] if prefix else [])
                for names in [["second"], hidden]:
                    for metadata in [{}, {"pageInfo": None}, {"pageInfo": {}}, {"pageInfo": {"hasNextPage": None}},
                                     {"pageInfo": {"hasNextPage": "false"}}, {"pageInfo": {"hasNextPage": 0}}]:
                        pages = prefix + [(metadata, names)]
                        code, out, err, calls = call(bh, flags + " -L 3", command=command)
                        assert code == 1 and not out and err, (command, pages, code, out, err)
                        assert calls == expected, calls
                    pages = prefix + [({"pageInfo": {"hasNextPage": False}}, names)]
                    code, out, err, calls = call(bh, flags + " -L 3", command=command)
                    assert code == 0 and not err and calls == expected, (command, pages, code, err, calls)
                    assert len(json.loads(out)) == len(prefix) + int(names != hidden), out
            pages = [("a", ["first"]), ({}, ["second"])]
            code, out, err, calls = call(bh, flags + " -L 2", command=command)
            assert code == 0 and not err and len(calls) == 2 and len(json.loads(out)) == 2, (command, out, err, calls)
        assert not Path(home, "handed").exists()
        server.shutdown()
