"""Adds a certificate (DER, on standard input) to the list in the crate webpki-roots: `authority.py LIB.RS`."""
import sys


def part(b, at=0):
    n, head = b[at + 1], 2
    if n & 0x80: head += n & 0x7F; n = int.from_bytes(b[at + 2:at + head], "big")
    return at + head, at + head + n


b = sys.stdin.buffer.read(); at, end = part(b, part(b)[0]); seqs = []
while at < end:
    a, z = part(b, at)
    if b[at] == 0x30: seqs.append(b[a:z])
    at = z
# The sequences are algorithm, issuer, validity, subject, key.
text = lambda x: 'b"%s"' % "".join("\\x%02x" % c for c in x); f = open(sys.argv[1]); s = f.read(); head = "pub const TLS_SERVER_ROOTS: &[TrustAnchor<'static>] = &["
assert s.count(head) == 1
open(sys.argv[1], "w").write(s.replace(head, head + "\n  TrustAnchor { subject: Der::from_slice(%s), subject_public_key_info: Der::from_slice(%s), name_constraints: None }," % (text(seqs[3]), text(seqs[4]))))
