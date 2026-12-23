"""Certificates, broken connections and where the trusted roots lie: `alone.sh python3 tls.py OURS GH MARK`.

Points api.github.com at itself and trusts a test authority, in the private copies that alone.sh made.
Each case says whether we may answer. When we may not, the original has to get the call and the token
must not have been sent, except where the connection breaks after a good handshake.
"""
import warnings; warnings.simplefilter("ignore")
import os, shutil, socket, ssl, subprocess, sys, tempfile, threading, time

assert os.environ.get("ALONE"), "run it under alone.sh"
ours, gh, mark = map(os.path.abspath, sys.argv[1:4]); d = tempfile.mkdtemp(prefix="gh-tls-"); os.chdir(d); os.chmod(d, 0o755)
HOST = "api.github.com"; CERTS = "/etc/ssl/certs"; BUNDLE = CERTS + "/ca-certificates.crt"


A = "answered"; H = "handed over"


def ssl_tool(*a): p = subprocess.run(["openssl"] + list(a), capture_output=True, text=True); assert p.returncode == 0, (a, p.stderr); return p.stdout


def authority(name, *extra, ca="CA:TRUE", key="rsa:2048", usage="keyCertSign", days=None, bare=False):
    ext = [] if bare else ["-addext", "basicConstraints=critical," + ca, "-addext", "keyUsage=critical," + usage]
    if not days and not bare: return ssl_tool("req", "-x509", "-newkey", key, "-nodes", "-keyout", name + ".key", "-out", name + ".pem", "-days", "30", "-subj", "/CN=" + name, *ext, *extra)
    ssl_tool("req", "-newkey", key, "-nodes", "-keyout", name + ".key", "-out", name + ".csr", "-subj", "/CN=" + name)
    if bare: return ssl_tool("x509", "-req", "-in", name + ".csr", "-signkey", name + ".key", "-out", name + ".pem", "-days", "30")
    open(name + ".ext", "w").write("basicConstraints=critical,%s\nkeyUsage=critical,%s\n" % (ca, usage)); signing_folder()
    ssl_tool("ca", "-batch", "-selfsign", "-config", "ca.cnf", "-keyfile", name + ".key", "-in", name + ".csr", "-out", name + ".pem", "-extfile", name + ".ext", "-notext", "-startdate", days[0], "-enddate", days[1])


def signing_folder():
    # `openssl x509` can't set a start date everywhere, `openssl ca` can.
    open("ca.cnf", "w").write("[ca]\ndefault_ca=x\n[x]\nnew_certs_dir=.\ndatabase=index\nserial=ser\ndefault_md=sha256\npolicy=p\nunique_subject=no\n[p]\nCN=supplied\n"); open("index", "w"); open("ser", "w").write("77\n")


def leaf(name, san="DNS:" + HOST, cn=HOST, by="ca", when=("-days", "20"), usage="serverAuth", key=("ec", "-pkeyopt", "ec_paramgen_curve:P-256"), hash="-sha256", is_ca="CA:FALSE", more="", chain=(), sign=(), signs=None):
    ssl_tool("req", "-newkey", *key, "-nodes", "-keyout", name + ".key", "-out", name + ".csr", "-subj", "/CN=" + cn)
    open(name + ".ext", "w").write(("subjectAltName=%s\n" % san if san else "") + "keyUsage=critical,digitalSignature%s\n%s%s%s" % (",keyCertSign" if (is_ca != "CA:FALSE" if signs is None else signs) else "", "extendedKeyUsage=%s\n" % usage if usage else "", "basicConstraints=critical,%s\n" % is_ca if is_ca else "", more))
    if when[0] == "-days": ssl_tool("x509", "-req", "-in", name + ".csr", "-CA", by + ".pem", "-CAkey", by + ".key", "-CAcreateserial", "-out", name + ".pem", "-extfile", name + ".ext", hash, *sign, *when)
    else:
        signing_folder()
        ssl_tool("ca", "-batch", "-config", "ca.cnf", "-cert", by + ".pem", "-keyfile", by + ".key", "-in", name + ".csr", "-out", name + ".pem", "-extfile", name + ".ext", "-notext", "-startdate", when[0], "-enddate", when[1])
    for c in chain: open(name + ".pem", "a").write(open(c + ".pem").read())


authority("ca"); authority("other"); authority("tight", "-addext", "nameConstraints=critical,permitted;DNS:example.com")
authority("flat", ca="CA:TRUE,pathlen:0"); authority("one", ca="CA:TRUE,pathlen:1"); authority("clients", "-addext", "extendedKeyUsage=clientAuth"); authority("odd", "-addext", "1.2.3.4=critical,ASN1:UTF8String:x")
authority("notca", ca="CA:FALSE"); authority("nosign", usage="digitalSignature"); authority("old", days=("20200101000000Z", "20210101000000Z")); authority("young", days=("20400101000000Z", "20410101000000Z")); authority("weakroot", key="rsa:1024"); authority("sha1root", "-sha1"); authority("plain", bare=True)
ROOTED = ("ca", "tight", "flat", "one", "clients", "odd", "notca", "nosign", "old", "young", "weakroot", "sha1root", "plain")
leaf("good"); leaf("goodrsa", key=("rsa:2048",)); leaf("wild", san="DNS:*.github.com"); leaf("name", san="DNS:example.com", cn="example.com"); leaf("cnonly", san=None); leaf("toowide", san="DNS:*.com"); leaf("ip", san="IP:127.0.0.1")
leaf("expired", when=("20200101000000Z", "20210101000000Z")); leaf("early", when=("20400101000000Z", "20410101000000Z")); leaf("client", usage="clientAuth"); leaf("unknown", by="other"); leaf("outside", by="tight")
PSS = ("-sigopt", "rsa_padding_mode:pss", "-sigopt", "rsa_pss_saltlen:-1"); leaf("sha1", hash="-sha1"); leaf("small", key=("rsa:1024",)); leaf("pss", sign=PSS); leaf("psssha1", hash="-sha1", sign=PSS); leaf("p384", key=("ec", "-pkeyopt", "ec_paramgen_curve:P-384"), hash="-sha384"); leaf("part", san="DNS:ap*.github.com"); leaf("early1", san="DNS:api.github.com.example.com")
leaf("weakmid", is_ca="CA:TRUE", san=None, cn="weakmid", hash="-sha1"); leaf("viaweak", by="weakmid", chain=("weakmid",)); leaf("smallmid", is_ca="CA:TRUE", san=None, cn="smallmid", key=("rsa:1024",)); leaf("viasmall", by="smallmid", chain=("smallmid",))
leaf("mid", is_ca="CA:TRUE", san=None, cn="mid"); leaf("viamid", by="mid", chain=("mid",)); leaf("nomid", by="mid"); leaf("underleaf", by="good", chain=("good",))
# Limits that the trusted root itself carries.
leaf("flat0", by="flat"); leaf("flatmid", is_ca="CA:TRUE", san=None, cn="flatmid", by="flat"); leaf("flat1", by="flatmid", chain=("flatmid",))
leaf("onemid", is_ca="CA:TRUE", san=None, cn="onemid", by="one"); leaf("one1", by="onemid", chain=("onemid",)); leaf("onemid2", is_ca="CA:TRUE", san=None, cn="onemid2", by="onemid"); leaf("one2", by="onemid2", chain=("onemid2", "onemid"))
for n in ("notca", "nosign", "old", "young", "weakroot", "sha1root", "plain"): leaf("by" + n, by=n)
leaf("byclients", by="clients"); leaf("byodd", by="odd"); leaf("flatca", is_ca="CA:TRUE,pathlen:0", san=None, cn="flatca"); leaf("flatca2", is_ca="CA:TRUE", san=None, cn="flatca2", by="flatca"); leaf("deep", by="flatca2", chain=("flatca2", "flatca"))
# The same limits, and others, on an authority in between.
BETWEEN = [("no authority", dict(is_ca="CA:FALSE", signs=True), H), ("nothing said about that", dict(is_ca=None, signs=True), H), ("may not sign", dict(is_ca="CA:TRUE", signs=False), H), ("for clients only", dict(is_ca="CA:TRUE", usage="clientAuth"), H), ("for no named use", dict(is_ca="CA:TRUE", usage=None), A), ("an unknown rule", dict(is_ca="CA:TRUE", more="1.2.3.4=critical,ASN1:UTF8String:x\n"), H), ("an unknown remark", dict(is_ca="CA:TRUE", more="1.2.3.4=ASN1:UTF8String:x\n"), A), ("other names only", dict(is_ca="CA:TRUE", more="nameConstraints=critical,permitted;DNS:example.com\n"), H), ("not our name", dict(is_ca="CA:TRUE", more="nameConstraints=critical,excluded;DNS:github.com\n"), H), ("our name", dict(is_ca="CA:TRUE", more="nameConstraints=critical,permitted;DNS:github.com\n"), A), ("on an odd curve", dict(is_ca="CA:TRUE", key=("ec", "-pkeyopt", "ec_paramgen_curve:secp256k1")), H), ("on P-521", dict(is_ca="CA:TRUE", key=("ec", "-pkeyopt", "ec_paramgen_curve:P-521")), A), ("expired", dict(is_ca="CA:TRUE", when=("20200101000000Z", "20210101000000Z")), H), ("not valid yet", dict(is_ca="CA:TRUE", when=("20400101000000Z", "20410101000000Z")), H)]
for i, (_, how, _) in enumerate(BETWEEN): leaf("b%d" % i, san=None, cn="b%d" % i, **how); leaf("under%d" % i, by="b%d" % i, chain=("b%d" % i,))
ssl_tool("req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-keyout", "self.key", "-out", "self.pem", "-days", "20", "-subj", "/CN=" + HOST, "-addext", "subjectAltName=DNS:" + HOST)
OK = b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 8\r\n\r\n{"ok":1}'; OPEN = b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n{"ok":1}'
# name, certificate, what we should do, server settings
CASES = [("good", "good", A, {}), ("good, RSA key", "goodrsa", A, {}), ("wildcard for the name", "wild", A, {}), ("through an intermediate", "viamid", A, {}), ("signed by PSS", "pss", A, {}), ("P-384 and SHA-384", "p384", A, {}), ("TLS 1.2", "good", A, {"max": ssl.TLSVersion.TLSv1_2}), ("TLS 1.2, RSA key", "goodrsa", A, {"max": ssl.TLSVersion.TLSv1_2}),
         ("TLS 1.2 without a fresh key", "goodrsa", H, {"max": ssl.TLSVersion.TLSv1_2, "ciphers": "AES128-GCM-SHA256"}), ("TLS 1.2 with an old CBC cipher", "goodrsa", H, {"max": ssl.TLSVersion.TLSv1_2, "ciphers": "ECDHE-RSA-AES128-SHA"}), ("the same with SHA-256", "goodrsa", H, {"max": ssl.TLSVersion.TLSv1_2, "ciphers": "ECDHE-RSA-AES128-SHA256"}), ("the same with an elliptic key", "good", H, {"max": ssl.TLSVersion.TLSv1_2, "ciphers": "ECDHE-ECDSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA:ECDHE-ECDSA-AES128-SHA256"}), ("TLS 1.1", "goodrsa", H, {"min": ssl.TLSVersion.TLSv1, "max": ssl.TLSVersion.TLSv1_1}),
         ("another name", "name", H, {}), ("name only in CN", "cnonly", H, {}), ("wildcard too wide", "toowide", H, {}), ("only an address", "ip", H, {}), ("expired", "expired", H, {}), ("not valid yet", "early", H, {}), ("for clients only", "client", H, {}), ("unknown authority", "unknown", H, {}), ("outside name limits", "outside", H, {}),
         ("signed with SHA-1", "sha1", H, {}), ("RSA 1024", "small", H, {}), ("signed with SHA-1 by PSS", "psssha1", H, {}), ("intermediate by SHA-1", "viaweak", H, {}), ("intermediate of RSA 1024", "viasmall", H, {}), ("wildcard for part of a name", "part", H, {}), ("our name inside a longer one", "early1", H, {}), ("root allows none between", "flat0", A, {}), ("root allows none, has one", "flat1", H, {}), ("root allows one between", "one1", A, {}), ("root allows one, has two", "one2", H, {}), ("intermediate allows none", "deep", H, {}), ("root for clients only", "byclients", H, {}), ("root with an unknown rule", "byodd", H, {}), ("root that is no authority", "bynotca", H, {}), ("root that may not sign", "bynosign", H, {}), ("root expired", "byold", H, {}), ("root not valid yet", "byyoung", H, {}), ("root of RSA 1024", "byweakroot", H, {}), ("root by SHA-1", "bysha1root", A, {}), ("root of version 1", "byplain", A, {}), ("intermediate missing", "nomid", H, {}), ("signed by a leaf", "underleaf", H, {}), ("self-signed", "self", H, {}),
         ("reply in small pieces", "good", A, {"drip": 1}), ("no length, proper close", "good", A, {"send": OPEN, "bye": 1}), ("no length, cut", "good", H, {"send": OPEN, "sent": 1}), ("cut inside the reply", "good", H, {"send": OK[:-3], "sent": 1}), ("no reply", "good", H, {"send": b"", "sent": 1}), ("cut in the handshake", "good", H, {"dead": 1}), ("not TLS at all", "good", H, {"plain": 1})]
CASES[19:19] = [("between: " + name, "under%d" % i, want, {}) for i, (name, _, want) in enumerate(BETWEEN)]
ROOTS = [("roots only in a bundle", "bundle", A), ("a bundle without ours", "without", H), ("no roots at all", "none", H), ("a broken bundle", "junk", H)]
got = {}


def serve(l, cert, o):
    c, _ = l.accept(); c.settimeout(3)
    try:
        if o.get("dead"): c.recv(100); return
        if o.get("mute"): c.settimeout(30); [None for _ in iter(lambda: c.recv(9999), b"")]; return
        if o.get("plain"): got["raw"] = c.recv(9999); c.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n"); return
        x = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); x.set_ciphers(o.get("ciphers", "ALL") + ":@SECLEVEL=0"); x.load_cert_chain(cert + ".pem", cert + ".key"); x.minimum_version = o.get("min", ssl.TLSVersion.TLSv1_2)
        if "max" in o: x.maximum_version = o["max"]
        x.set_alpn_protocols(["h2", "http/1.1"] if o.get("both") else ["http/1.1"]); s = x.wrap_socket(c, server_side=True, suppress_ragged_eofs=True); got["shake"] = (s.version(), s.selected_alpn_protocol()); got["raw"] = s.recv(65536); b = o.get("send", OK)
        if o.get("drip"):
            for i in range(len(b)): s.sendall(b[i:i + 1]); time.sleep(.001)
        elif b: s.sendall(b)
        if "send" not in o: time.sleep(.15)
        if o.get("bye"): s.unwrap()
        c = s
    except (OSError, ssl.SSLError) as e: got["why"] = str(e)[:80]
    finally: c.close()


def call(prog, cert, o, **more):
    got.clear(); l = socket.socket(); l.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); l.bind(("127.0.0.1", 443)); l.listen(8); t = threading.Thread(target=serve, args=(l, cert, o), daemon=True); t.start()
    env = {"HOME": d, "PATH": "/usr/bin:/bin", "GH_CONFIG_DIR": d + "/conf", "BLOOD_GH_ORIGINAL": d + "/mark"}; env.update(more.get("env", {}))
    p = subprocess.run(more.get("before", []) + [prog, "api", "x"], env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=20)
    l.close(); time.sleep(.02); return p, b"gho_madeup" in got.get("raw", b""), dict(got)


def judge(p): return H if p.returncode == 77 else A if (p.returncode, p.stdout, p.stderr) == (0, b'{"ok":1}', b"") else "WRONG exit %d %r %r" % (p.returncode, p.stdout[:80], p.stderr[:120])


os.makedirs("conf"); open("conf/config.yml", "w").write("version: 1\n"); open("conf/hosts.yml", "w").write("github.com:\n    oauth_token: gho_madeup\n    user: ada\n"); shutil.copy(mark, "mark")


def roots(name): return {"before": ["unshare", "-m", "sh", "-c", 'mount --bind %s/%s %s && exec "$@"' % (d, name, CERTS), "sh"]}


hosts, bundle = open("/etc/hosts").read(), open(BUNDLE).read(); links = []; bad = 0
try:
    open("/etc/hosts", "a").write("127.0.0.1 %s\n" % HOST); open(BUNDLE, "a").write("".join(open(c + ".pem").read() for c in ROOTED))
    for c in ROOTED:
        l = "%s/%s.0" % (CERTS, ssl_tool("x509", "-hash", "-noout", "-in", c + ".pem").strip()); assert not os.path.exists(l); shutil.copy(c + ".pem", l); os.chmod(l, 0o644); links.append(l)
    for name, cert, want, o in CASES:
        p, leak, info = call(ours, cert, dict(o, both=1)); q, _, _ = call(gh, cert, o); mine = judge(p); theirs = "accepts" if q.returncode == 0 else "refuses"
        ok = mine == want and (want == A or not leak or o.get("sent")) and not (want == A and theirs == "refuses") and not (want == A and info.get("shake", (0, 0))[1] != "http/1.1"); bad += not ok
        print("%-28s %-12s token sent: %-3s gh %-8s %-9s %s" % (name, mine, "yes" if leak else "no", theirs, info.get("shake", ("",))[0] or "", "ok" if ok else "WRONG " + info.get("why", "")))
    t = time.time(); p, leak, _ = call(ours, "good", {"mute": 1}); t = time.time() - t; ok = judge(p) == H and not leak and 9 < t < 11.5; bad += not ok; print("%-28s %-12s token sent: %-3s after %.1f s %s" % ("a server that says nothing", judge(p), "yes" if leak else "no", t, "ok" if ok else "WRONG"))
    # The server's answer may come at once, late or in between. With traffic on all processors every order happens.
    busy = [subprocess.Popen(["timeout", "20", "sh", "-c", "while :; do :; done"]) for _ in range(2 * os.cpu_count())]
    odd = [x for x in (judge(call(ours, "good", {"drip": 1} if i % 8 == 0 else {})[0]) for i in range(120)) if x != A]; [b.terminate() for b in busy]; bad += bool(odd); print("%-28s %s" % ("120 calls, busy machine", odd[:3] or "ok"))
    for n in ("bundle", "without", "none", "junk"): os.makedirs(n)
    shutil.copy(BUNDLE, "bundle"); open("without/ca-certificates.crt", "w").write(bundle); open("junk/ca-certificates.crt", "w").write("-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n")
    for name, dir, want in ROOTS:
        p, leak, _ = call(ours, "good", {}, **roots(dir)); ok = judge(p) == want and leak == (want == A); bad += not ok; print("%-28s %-12s token sent: %-3s %s" % (name, judge(p), "yes" if leak else "no", "ok" if ok else "WRONG"))
finally:
    open("/etc/hosts", "w").write(hosts); open(BUNDLE, "w").write(bundle)
    for l in links: os.unlink(l)
    os.chdir("/"); shutil.rmtree(d)
print("%d cases, %d wrong" % (len(CASES) + 2 + len(ROOTS), bad)); sys.exit(bad > 0)
