"""Check issue list filters and issue and PR view pagination over a Unix socket. Run with bh [gh]."""
import json, re, socketserver, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        query = request["query"]
        if field_pages is not None:
            index = len(seen)
            requested = {}
            item = {"id": "item", "__typename": "Issue" if command == "issue" else "PullRequest"}
            for field, cursors in field_pages.items():
                name = "contexts" if field == "statusCheckRollup" else field
                match = re.search(r"\b" + name + r'\(first:100(?:,after:"([^"]*)")?\)', query)
                if not match:
                    continue
                requested[field] = match[1]
                # The page after the scripted cursors is terminal, even for a broken client.
                info = {"hasNextPage": index < len(cursors)}
                cursor = cursors[index] if index < len(cursors) else "missing"
                if cursor != "missing":
                    info["endCursor"] = cursor
                metadata = cursor if isinstance(cursor, dict) else {"pageInfo": info}
                conn = {"nodes": [{"id": f"{field}-{index}"}], **metadata}
                if field == "statusCheckRollup":
                    commit = {"statusCheckRollup": {"contexts": conn}}
                    if cursor == "null-rollup":
                        commit["statusCheckRollup"] = None
                    elif cursor == "absent-rollup":
                        del commit["statusCheckRollup"]
                    conn = {"nodes": [{"commit": commit}]}
                item[field] = conn
            seen.append(requested)
            if index:
                data = {"node": item}
            else:
                key = "issue" if command == "issue" else "pullRequest"
                data = {"repository": {"hasIssuesEnabled": True, key: item}}
        elif "projectItems(" in query:
            key = "pullRequest" if "pullRequest(" in query else "issue"
            seen.append((key, request["variables"].get("endCursor")))
            index = len(seen) - 1
            # Stop after the scripted pages even if the client follows a cycle.
            cursor, titles = pages[index] if index < len(pages) else (None, [])
            info = {"hasNextPage": index < len(pages), "endCursor": cursor}
            if cursor == "missing":
                del info["endCursor"]
            nodes = [{"project": {"title": t}, "status": {"name": "Open"} if t == "Zulu" else None} for t in titles]
            data = {"repository": {key: {"projectItems": {"nodes": nodes, "pageInfo": info}}}}
        elif "issueOrPullRequest(" in query or "pullRequest(" in query:
            pull = "pullRequest(" in query
            empty = {"nodes": [], "totalCount": 0}
            item = dict(__typename="PullRequest" if pull else "Issue", id="item", number=7, title="Example",
                        state="OPEN", body="Body", author={"login": "ada"}, labels=empty, assignees=empty)
            if pull:
                item.update(reviews=dict(empty, pageInfo={"hasNextPage": False}), reviewRequests=empty, additions=1, deletions=0)
            else:
                item.update(comments=empty, subIssues=empty, blockedBy=empty, blocking=empty)
            data = {"repository": {"hasIssuesEnabled": True, "pullRequest" if pull else "issue": item}}
        elif pages is not None:
            seen.append(request["variables"].get("after"))
            # A final empty page caps the fixture even if the client follows a cycle.
            index = len(seen) - 1
            cursor, numbers = pages[index] if index < len(pages) else (None, [])
            # A dict supplies the exact pagination metadata, including omitted fields.
            if isinstance(cursor, dict):
                metadata = cursor
            else:
                metadata = {"pageInfo": {"hasNextPage": index < len(pages), "endCursor": cursor}}
            connection = {"nodes": [{"number": n} for n in numbers], **metadata}
            data = {"repository": {"hasIssuesEnabled": True}}
            if "search(" in query:
                data["search"] = connection
            else:
                data["repository"]["issues"] = connection
        elif "milestone(" in query:
            variables = request["variables"]
            number = variables["number"]
            seen.append((variables.get("owner") or variables.get("o"), variables.get("name") or variables.get("r"), number))
            milestone = {"title": milestones[number]} if number in milestones else None
            data = {"repository": {"milestone": milestone}}
        elif "__type(" in query:
            data = {"SearchType": {"enumValues": [{"name": "ISSUE_ADVANCED"}]}}
        elif "search(" in query:
            variables = request["variables"]
            cursor = variables.get("after") or variables.get("endCursor")
            start = int(cursor or 0)
            limit = variables["limit"]
            seen.append((variables.get("query") or variables.get("q"), start, limit))
            end = min(count, start + limit)
            page = {"hasNextPage": end < count, "endCursor": str(end)}
            search = {"nodes": [{"number": i + 1} for i in range(start, end)], "pageInfo": page, "issueCount": count}
            data = {"repository": {"hasIssuesEnabled": enabled}, "search": search}
        elif "viewer" in query:
            seen.append("viewer")
            data = {"viewer": {"login": login}}
        else:
            variables = request["variables"]
            filters = re.findall(r"(assignee|createdBy|mentioned):\s*\$(\w+)", query)
            cursor = variables.get("after") or variables.get("endCursor")
            seen.append((cursor, {key: variables[var] for key, var in filters if variables.get(var)}))
            page = {"hasNextPage": not cursor, "endCursor": "next"}
            issues = {"nodes": [{"number": 7 if cursor else 9}], "pageInfo": page}
            data = {"repository": {"hasIssuesEnabled": True, "issues": issues}}
        response = {"data": data}
        if "projectItems(" in query and scope_error:
            response = {"errors": [{"type": "INSUFFICIENT_SCOPES",
                                    "message": "The 'title' field requires one of the following scopes: ['read:project']"}]}
        if seen == [("o", "r", 3)]:
            response["errors"] = [{"type": "NOT_FOUND", "message": "missing milestone", "path": ["repository", "milestone"]}]
        body = json.dumps(response).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


milestones = {4: "Sprint 1", 5: "🚀 deploy", 6: "cafe\u0301 bug", 7: '🚀\t"QA" \\ run', 8: "🚀 deploy\u200d", 9: "🚀\nfix\r"}
pages = field_pages = None
with tempfile.TemporaryDirectory() as home:
    Path(home, "config.yml").write_text(f"version: 1\nhttp_unix_socket: {home}/s\n")
    env = dict(HOME=home, GH_CONFIG_DIR=home, GH_TOKEN="gho_madeup", PATH="/nonexistent",
               DO_NOT_TRACK="true", GH_NO_UPDATE_NOTIFIER="1")
    with socketserver.UnixStreamServer(home + "/s", Handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        for binary in sys.argv[1:]:
            for flags, filters in [
                ("-a @me", {"assignee": "octo"}),
                ("--author @me", {"createdBy": "octo"}),
                ("--mention @me", {"mentioned": "octo"}),
                ("-a @me -A ada --mention @me", {"assignee": "octo", "createdBy": "ada", "mentioned": "octo"}),
                ("-a ada", {"assignee": "ada"}),
                ("--app dependabot", {"createdBy": "app/dependabot"}),
                ("--app=bot -a @me", {"assignee": "octo", "createdBy": "app/bot"}),
                ("--app=", {"createdBy": "app/"}),
                ("--app foo --app bar", {"createdBy": "app/bar"}),
            ]:
                seen, login = [], "octo"
                args = [binary, "issue", "list", "-R", "o/r", "--json", "number", "--jq", ".[].number", *flags.split()]
                result = subprocess.run(args, env=env, capture_output=True, timeout=10)
                assert (result.returncode, result.stdout, result.stderr) == (0, b"9\n7\n", b""), result
                expected = ["viewer"] if "@me" in flags else []
                assert seen == expected + [(None, filters), ("next", filters)], (flags, seen)
            for flags in [["--app", "bot", "-A", "ada"], ["--author", "@me", "--app="], ["--app", "bot", "--author="]]:
                seen = []
                args = [binary, "issue", "list", "-R", "o/r", "--json", "number", *flags]
                result = subprocess.run(args, env=env, capture_output=True, timeout=10)
                assert result.returncode == 1 and not result.stdout and not seen, (result, seen)
                assert result.stderr.splitlines()[0] == b"specify only `--author` or `--app`", result
            # Only whole search words override the implicit open state. Send the original text on every page.
            count, enabled = 110, True
            expected = json.dumps([{"number": n} for n in range(1, 102)], separators=(",", ":")).encode() + b"\n"
            for command, last_limit in [("issue", 100), ("pr", 1)]:
                cases = [(["-S", term], f"( {term} )", state) for term, state in [
                    ('is:merged label:"good first issue"', ""),
                    ('is:"closed"', ""),
                    ("'state:closed'", ""),
                    (r'is\:closed', ""),
                    ("café closed:>2026-01-01", ""),
                    ("is:closed #123", ""),
                    ("foo #123 is:closed", " state:open"),
                    ('label:"is:merged"', " state:open"),
                    ('"fix is:closed crash"', " state:open"),
                    (r'"fix \"is:closed\" crash"', " state:open"),
                    ('is:closed "unfinished', " state:open"),
                    ("is:merged\\", " state:open"),
                ]]
                cases.extend([
                    (["--label", "café bug"], 'label:"café bug"', " state:open"),
                    (["-l", "café"], "label:café", " state:open"),
                    (["-l", "foo bar"], 'label:"foo bar"', " state:open"),
                    (["-l", "café\u00a0bug"], "label:café\u00a0bug", " state:open"),
                    (["-l", "修正 待ち", "-l", "café bug,bug"], 'label:"café bug" label:"修正 待ち" label:bug', " state:open"),
                    (["-l", "café bug", "-l", "café bug"], 'label:"café bug" label:"café bug"', " state:open"),
                    (["-l", r"café \ bug"], r'label:"café \\ bug"', " state:open"),
                    (["-l", "café\tbug"], r'label:"café\tbug"', " state:open"),
                    (["-l", "cafe\u0301 bug"], 'label:"cafe\u0301 bug"', " state:open"),
                    (["-l", "🐛 bug"], 'label:"🐛 bug"', " state:open"),
                    (["-l", "cafe\u0301 \\ bug"], 'label:"cafe\u0301 \\\\ bug"', " state:open"),
                    (["-l", "🚀\tdeploy"], r'label:"🚀\tdeploy"', " state:open"),
                    (["-l", "🚀 deploy", "-l", "cafe\u0301 bug", "-l", "🚀 deploy"],
                     'label:"cafe\u0301 bug" label:"🚀 deploy" label:"🚀 deploy"', " state:open"),
                    (["-l", "🚀 deploy"], 'label:"🚀 deploy"', " state:open"),
                    (["-l", "fix 🛠️"], 'label:"fix 🛠️"', " state:open"),
                    (["-l", "café bug", "-S", 'is:"closed"'], '( is:"closed" ) label:"café bug"', ""),
                    (["-l", "café bug", "-S", 'label:"is:closed"'], '( label:"is:closed" ) label:"café bug"', " state:open"),
                ])
                for flags, query, state in cases:
                    seen = []
                    args = [binary, command, "list", "-R", "o/r", *flags, "-L", "101", "--json", "number"]
                    result = subprocess.run(args, env=env, capture_output=True, timeout=10)
                    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b""), result
                    q = f"{query} repo:o/r{state} type:{command}"
                    assert seen == [(q, 0, 100), (q, 100, last_limit)], (command, flags, seen)
            for number, quoted in [(5, "🚀 deploy"), (6, "cafe\u0301 bug"), (7, r'🚀\t\"QA\" \\ run'), (9, r"🚀\nfix\r")]:
                for value in [milestones[number], str(number)]:
                    for flags, prefix in [([], ""), (["-l", milestones[5], "-l", milestones[6], "-l", milestones[5], "--mention", "ada"],
                                                    'label:"cafe\u0301 bug" label:"🚀 deploy" label:"🚀 deploy" mentions:ada ')]:
                        seen = []
                        args = [binary, "issue", "list", "-R", "o/r", "-m", value, *flags, "-L", "101", "--json", "number"]
                        result = subprocess.run(args, env=env, capture_output=True, timeout=10)
                        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b""), result
                        q = f'{prefix}milestone:"{quoted}" repo:o/r state:open type:issue'
                        lookup = [("o", "r", number)] if value == str(number) else []
                        assert seen == lookup + [(q, 0, 100), (q, 100, 100)], (args, seen)
            # gh checks word boundaries even in quoted search text.
            count, enabled = 1, True
            for term in ["type:proposal", "this:project", "is:issue is:private", 'text "this:pr"', 'is:"pr"',
                         "type:pr_1", "is:prune", "type:pull-requested"]:
                seen = []
                args = [binary, "issue", "list", "-R", "o/r", "-S", term, "-l", "bug", "--json", "number"]
                result = subprocess.run(args, env=env, capture_output=True, timeout=10)
                assert (result.returncode, result.stdout, result.stderr) == (0, b'[{"number":1}]\n', b""), result
                assert seen == [(f"( {term} ) label:bug repo:o/r state:open type:issue", 0, 30)], (term, seen)
            for term in ["is:pr", "TYPE:PR", "is:pull-request", "type:PullRequest", '"is:pr"', "(type:pull-request)",
                         "this:pr is:pr", "-is:pullrequest"]:
                seen = []
                args = [binary, "issue", "list", "-R", "o/r", "-S", term, "--json", "number"]
                result = subprocess.run(args, env=env, capture_output=True, timeout=10)
                error = b"cannot use pull request search qualifiers with `gh issue list`; use `gh pr list` instead\n"
                assert (result.returncode, result.stdout, result.stderr, seen) == (1, b"", error, []), (result, seen)
            app = "author:app/bot label:bug repo:o/r state:open type:issue"
            bug = "repo:o/r state:open type:Bug type:issue"
            feature = '( fix ) author:alice label:bug mentions:ada repo:o/r state:open type:"Feature request" type:issue'
            sprint = 'milestone:"Sprint 1" repo:o/r state:open type:issue'
            combined = '( fix ) assignee:@me label:bug mentions:ada milestone:"Sprint 1" repo:o/r state:open type:Bug type:issue'
            for flags, count, enabled, calls, expected in [
                (["--app", "bot", "-l", "bug", "-L", "101"], 105, True,
                 [(app, 0, 100), (app, 100, 100)], (0, b"101\n", b"")),
                (["--app", "bot", "-S", "fix", "-l", "bug", "-a", "@me"], 0, True,
                 [("( fix ) assignee:@me " + app, 0, 30)], (0, b"0\n", b"")),
                (["-m", "4", "-L", "101"], 105, True,
                 [("o", "r", 4), (sprint, 0, 100), (sprint, 100, 100)], (0, b"101\n", b"")),
                (["--milestone", "Sprint 1", "--mention", "ada", "-a", "@me", "-l", "bug", "--type", "Bug", "-S", "fix"],
                 2, True, [(combined, 0, 30)], (0, b"2\n", b"")),
                (["--milestone=+04"], 0, True, [("o", "r", 4), (sprint, 0, 30)], (0, b"0\n", b"")),
                (["-m", "2147483648"], 0, True, [("milestone:2147483648 repo:o/r state:open type:issue", 0, 30)], (0, b"0\n", b"")),
                (["-m", "-1"], 0, True, [("o", "r", -1)], (1, b"", b"no milestone found with number '-1'\n")),
                (["-m", "3"], 0, True, [("o", "r", 3)], (1, b"", b"GraphQL: missing milestone (repository.milestone)\n")),
                (["-m", 'QA "test"'], 1, True,
                 [(r'milestone:"QA \"test\"" repo:o/r state:open type:issue', 0, 30)], (0, b"1\n", b"")),
                (["-m", "404"], 0, True, [("o", "r", 404)], (1, b"", b"no milestone found with number '404'\n")),
                (["--type", "Bug", "-L", "101"], 105, True, [(bug, 0, 100), (bug, 100, 100)], (0, b"101\n", b"")),
                (["--type", "Feature request", "-l", "bug", "--mention", "ada", "-A", "alice", "-S", "fix"],
                 2, True, [(feature, 0, 30)], (0, b"2\n", b"")),
                (["--type=task", "--state", "all"], 0, True, [("repo:o/r type:issue type:task", 0, 30)], (0, b"0\n", b"")),
                (["--type", "Bug"], 0, False, [(bug, 0, 30)], (1, b"", b"the 'o/r' repository has disabled issues\n")),
            ]:
                seen = []
                args = [binary, "issue", "list", "-R", "o/r", "--json", "number", "--jq", "length", *flags]
                result = subprocess.run(args, env=env, capture_output=True, timeout=10)
                assert (result.returncode, result.stdout, result.stderr) == expected, result
                assert seen == calls, (flags, seen)
        # bh cannot yet quote format characters like Go. Never send a partial search.
        for flags, calls in [(["-m", milestones[8]], []), (["-m", "8"], [("o", "r", 8)]),
                             (["-m", milestones[5], "-l", milestones[8]], []), (["-l", 'bad"label'], [])]:
            seen = []
            result = subprocess.run([sys.argv[1], "issue", "list", "-R", "o/r", *flags, "--json", "number"],
                                    env=env, capture_output=True, timeout=10)
            error = b"bh: unsupported command, options or configuration. See bh --help.\n"
            assert (result.returncode, result.stdout, result.stderr, seen) == (1, b"", error, calls), (result, seen)
        # An empty viewer must never turn into an unfiltered list.
        seen, login = [], ""
        result = subprocess.run([sys.argv[1], "issue", "list", "-R", "o/r", "-a", "@me"],
                                env=env, capture_output=True, timeout=10)
        assert result.returncode == 1 and b"could not determine current user" in result.stderr, result
        assert seen == ["viewer"], seen
        # Only bh receives malformed pages. A duplicate must fail even if it fills the limit.
        for flags in [[], ["--label", "bug"]]:
            base = [sys.argv[1], "issue", "list", "-R", "o/r", "--json", "number", *flags]
            args = [*base, "-L", "2"]
            for pages in [
                [("a", [9]), ("a", [9])],
                [("a", [9]), ("a", [])],
                [("a", [9]), ("b", []), ("a", [])],
                [(None, [9])],
                [("", [9])],
            ]:
                seen = []
                result = subprocess.run(args, env=env, capture_output=True, timeout=5)
                assert result.returncode == 1 and not result.stdout and b"cursor" in result.stderr, (result, pages, seen)
                assert seen == [None] + [cursor for cursor, _ in pages[:-1]], (pages, seen)
            # An empty page can still advance to a page containing results.
            pages, seen = [("a", [9]), ("b", []), ("c", [7])], []
            result = subprocess.run(args, env=env, capture_output=True, timeout=5)
            assert (result.returncode, result.stdout, result.stderr) == (0, b'[{"number":9},{"number":7}]\n', b""), result
            assert seen == [None, "a", "b"], seen
            # A full result needs no continuation, but a short one needs an explicit final page.
            pages, seen = [("a", [9]), ({}, [7])], []
            result = subprocess.run(args, env=env, capture_output=True, timeout=5)
            assert result.returncode == 0 and json.loads(result.stdout) == [{"number": 9}, {"number": 7}], result
            assert seen == [None, "a"], seen
            args = [*base, "-L", "3"]
            for prefix in [[], [("a", [9])]]:
                expected = [None, "a"] if prefix else [None]
                for metadata in [{}, {"pageInfo": None}, {"pageInfo": {}}, {"pageInfo": {"hasNextPage": None}},
                                 {"pageInfo": {"hasNextPage": "false"}}, {"pageInfo": {"hasNextPage": 0}}]:
                    pages, seen = prefix + [(metadata, [7])], []
                    result = subprocess.run(args, env=env, capture_output=True, timeout=5)
                    assert result.returncode == 1 and not result.stdout and result.stderr, (result, pages, seen)
                    assert seen == expected, seen
                pages, seen = prefix + [({"pageInfo": {"hasNextPage": False}}, [7])], []
                result = subprocess.run(args, env=env, capture_output=True, timeout=5)
                assert result.returncode == 0 and not result.stderr, result
                assert [n["number"] for n in json.loads(result.stdout)] == ([9, 7] if prefix else [7]), result
                assert seen == expected, seen
        for command, key in [("issue", "issue"), ("pr", "pullRequest")]:
            args = [sys.argv[1], command, "view", "7", "-R", "o/r"]
            pages = [("a", ["Zulu"]), ("b", []), ("c", ["Alpha"])]
            seen, scope_error = [], False
            result = subprocess.run(args, env=env, capture_output=True, timeout=5)
            assert result.returncode == 0 and not result.stderr, result
            assert b"projects:\tZulu (Open), Alpha (No Status)\n" in result.stdout, result
            assert seen == [(key, c) for c in [None, "a", "b", "c"]], seen
            seen, scope_error = [], True
            denied = subprocess.run(args, env=env, capture_output=True, timeout=5)
            assert denied.returncode == 0 and not denied.stderr and seen == [(key, None)], (denied, seen)
            assert denied.stdout == result.stdout.replace(b"Zulu (Open), Alpha (No Status)", b""), denied
            scope_error = False
            for pages in [
                [("a", ["Zulu"]), ("a", ["Zulu"])],
                [("a", ["Zulu"]), ("a", [])],
                [("a", ["Zulu"]), ("b", []), ("a", ["Alpha"])],
                [("missing", ["Zulu"])],
                [(None, ["Zulu"])],
                [("", ["Zulu"])],
            ]:
                seen = []
                result = subprocess.run(args, env=env, capture_output=True, timeout=5)
                assert result.returncode == 1 and not result.stdout and b"cursor" in result.stderr, (result, pages, seen)
                assert seen == [(key, None)] + [(key, c) for c, _ in pages[:-1]], (pages, seen)
        for command, other in [("issue", "closedByPullRequestsReferences"), ("pr", "reviews")]:
            args = [sys.argv[1], command, "view", "7", "-R", "o/r", "--json"]
            # Both fields start at a, then advance independently and finish in different rounds.
            field_pages = {"comments": ["a", "b"], other: ["a", "c", "b"]}
            seen = []
            result = subprocess.run([*args, ",".join(field_pages)], env=env, capture_output=True, timeout=5)
            assert result.returncode == 0 and not result.stderr, result
            assert seen == [{"comments": None, other: None}, {"comments": "a", other: "a"},
                            {"comments": "b", other: "c"}, {other: "b"}], seen
            for field, cursors in field_pages.items():
                ids = [node["id"] for node in json.loads(result.stdout)[field]]
                assert ids == [f"{field}-{i}" for i in range(len(cursors) + 1)], ids
            # A stalled field must stop the batch even when comments keep advancing.
            field_pages = {"comments": ["a", "b"], other: ["a", "a"]}
            seen = []
            result = subprocess.run([*args, ",".join(field_pages)], env=env, capture_output=True, timeout=5)
            assert result.returncode == 1 and not result.stdout and other.encode() in result.stderr, result
            assert seen == [{"comments": None, other: None}, {"comments": "a", other: "a"}], seen
            fields = ["comments", other]
            if command == "pr":
                fields.extend(["closingIssuesReferences", "statusCheckRollup"])
            for field in fields:
                for cursors in [["missing"], [None], [""], ["a", ""], ["a", "a"], ["a", "b", "a"]]:
                    seen = []
                    field_pages = {field: cursors}
                    result = subprocess.run([*args, field], env=env, capture_output=True, timeout=5)
                    assert result.returncode == 1 and not result.stdout and b"cursor" in result.stderr, (result, seen)
                    assert seen == [{field: c} for c in [None, *cursors[:-1]]], (field, cursors, seen)
                for prefix in [[], ["a"]]:
                    for info in [{}, {"pageInfo": None}, {"pageInfo": {}}, {"pageInfo": {"hasNextPage": None}}]:
                        seen = []
                        field_pages = {field: [*prefix, info]}
                        result = subprocess.run([*args, field], env=env, capture_output=True, timeout=5)
                        assert result.returncode == 1 and not result.stdout and b"hasNextPage" in result.stderr, (result, field_pages)
                        assert seen == [{field: c} for c in [None, *prefix]], seen
            if command == "pr":
                for missing in ["null-rollup", "absent-rollup"]:
                    seen = []
                    field_pages = {"statusCheckRollup": [missing]}
                    result = subprocess.run([*args, "statusCheckRollup"], env=env, capture_output=True, timeout=5)
                    assert result.returncode == 0 and json.loads(result.stdout) == {"statusCheckRollup": []}, result
                    assert seen == [{"statusCheckRollup": None}], seen
        server.shutdown()
