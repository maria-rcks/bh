"""Compare pr checks output and exit codes on synthetic workflow runs. Run with bh gh."""
import json, re, socketserver, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path


def reply(request, states):
    query = request["query"]
    # gh discovers fields and fetches the pull request ID before querying its checks.
    if "__type(" in query:
        fields = {"WorkflowRun": ["event"], "PullRequest": ["isInMergeQueue", "isMergeQueueEnabled"],
                  "StatusCheckRollupContextConnection": ["checkRunCount", "statusContextCount"]}
        return {name: {"fields": [{"name": f} for f in fields[name]]}
                for name in re.findall(r"(\w+)\s*:\s*__type\(", query)}
    if "contexts(" not in query:
        return {"repository": {"pullRequest": {"id": "PR_7", "number": 7, "headRefName": "topic"}}}

    nodes = []
    for i, state in enumerate(states):
        pending = state == "IN_PROGRESS"
        node = dict(__typename="CheckRun", name=f"job-{i}", status=state if pending else "COMPLETED",
                    conclusion=None if pending else state, startedAt=f"2026-01-01T00:0{i}:00Z",
                    completedAt=None if pending else f"2026-01-01T00:0{i}:10Z", detailsUrl="https://example.test/ci",
                    checkSuite={"workflowRun": {"event": "push", "workflow": {"name": "ci"}}})
        if "isRequired" in query:
            node["isRequired"] = i == 0
        nodes.append(node)
    info = {"hasNextPage": False}
    if pages is not None:
        variables = request["variables"]
        index = len(seen)
        seen.append(variables.get("after", variables.get("endCursor")))
        # A final empty page bounds the fixture if the client follows a cycle.
        cursor, jobs, *override = pages[index] if index < len(pages) else (None, [])
        nodes = [nodes[i] for i in jobs] if jobs is not None else None
        info = override[0] if override else {"hasNextPage": index < len(pages) - 1, "endCursor": cursor}
    contexts = dict(nodes=nodes)
    if info is not None:
        contexts["pageInfo"] = info
    status = {"contexts": contexts} if nodes is not None else None
    rollup = {"nodes": [{"commit": {"statusCheckRollup": status}}]}
    if "node(id:" in query:
        return {"node": {"statusCheckRollup": rollup}}
    return {"repository": {"pullRequest": {"headRefName": "topic", "statusCheckRollup": rollup}}}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        body = json.dumps({"data": reply(request, states)}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def call(binary, flags):
    cmd = [binary, "pr", "checks", "7", "-R", "o/r", *flags.split()]
    r = subprocess.run(cmd, env=env, capture_output=True, timeout=10)
    return r.returncode, r.stdout, r.stderr


pages = None
with tempfile.TemporaryDirectory() as home:
    Path(home, "config.yml").write_text(f"version: 1\nhttp_unix_socket: {home}/s\n")
    marker = Path(home, "gh")
    marker.write_text('#!/bin/sh\necho invoked >> "$HOME/handed"\nexit 77\n')
    marker.chmod(0o700)
    env = dict(HOME=home, GH_CONFIG_DIR=home, GH_TOKEN="gho_madeup", PATH=home,
               BLOOD_GH_ORIGINAL=str(marker), DO_NOT_TRACK="true", GH_NO_UPDATE_NOTIFIER="1")
    with socketserver.UnixStreamServer(home + "/s", Handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        for states in [["CANCELLED"], ["FAILURE"], ["IN_PROGRESS"], ["IN_PROGRESS", "FAILURE", "CANCELLED"],
                       ["CANCELLED", "IN_PROGRESS"], ["SUCCESS", "FAILURE"]]:
            for flags in ["", "--required", "--json name,state,bucket", "--required --json bucket --jq .[].bucket",
                          "--required=false", "--required=true", "--required --required=false --json bucket --jq .[].bucket"]:
                expected = call(sys.argv[2], flags)
                got = call(sys.argv[1], flags)
                assert expected[1] and not expected[2] and got == expected, (states, flags, expected, got)
        code, out, err = call(sys.argv[1], "--required=maybe")
        assert code == 1 and not out and b"unsupported" in err
        states = ["SUCCESS", "FAILURE"]
        for flags in ["--json name,state", "--required --json name,state", "--required"]:
            # The required job follows an empty page. The optional job appears twice.
            pages = [("a", [1]), ("b", []), (None, [1, 0])]
            seen = []
            expected = call(sys.argv[2], flags)
            seen = []
            got = call(sys.argv[1], flags)
            assert got == expected and got[0] == 0 and b"job-0" in got[1], (flags, expected, got)
            assert got[1].count(b"job-1") == int("--required" not in flags), got
            assert seen == [None, "a", "b"], seen
            for bad_pages in [
                [("a", [0]), ("a", [0])],
                [("a", [0]), ("a", [])],
                [("a", [0]), ("b", []), ("a", [1])],
                [("", [0])],
                [(None, [0])],
            ]:
                seen = []
                # All scripted pages above advertise a continuation.
                pages = bad_pages + [(None, [])]
                code, out, err = call(sys.argv[1], flags)
                assert code == 1 and not out and b"cursor" in err, (flags, pages, code, out, err, seen)
                assert seen == [None] + [cursor for cursor, _ in bad_pages[:-1]], (pages, seen)
        for flags in ["", "--required", "--json name,state", "--required --json bucket --jq .[].bucket"]:
            # A null rollup is normal only before the server promises another page.
            pages = [(None, None)]
            seen = []
            got = call(sys.argv[1], flags)
            assert got == (1, b"", b"no checks reported on the 'topic' branch\n"), (flags, got)
            assert seen == [None], seen
            pages = [("a", [0]), (None, None)]
            seen = []
            code, out, err = call(sys.argv[1], flags)
            assert code == 1 and not out and b"missing" in err, (flags, code, out, err)
            assert seen == [None, "a"], seen
            # A passing job is conclusive only with an explicit final page.
            for prefix in [[], [("a", [0])]]:
                pages = prefix + [(None, [0], {"hasNextPage": False})]
                seen = []
                code, out, err = call(sys.argv[1], flags)
                assert code == 0 and out and not err, (flags, pages, code, out, err)
                assert seen == ([None, "a"] if prefix else [None]), seen
                for info in [None, {}, {"hasNextPage": None}, {"hasNextPage": "false"}, {"hasNextPage": 0}]:
                    pages = prefix + [(None, [0], info)]
                    seen = []
                    code, out, err = call(sys.argv[1], flags)
                    assert code == 1 and not out and err, (flags, pages, code, out, err)
                    if not info or info["hasNextPage"] is None:
                        assert b"hasNextPage" in err, err
                    assert seen == ([None, "a"] if prefix else [None]), seen
        assert not Path(home, "handed").exists()
        server.shutdown()
