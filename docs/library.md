# The TLS library inside

`gh` is one static file with AWS-LC in it, a TLS library by Amazon that descends from Google's BoringSSL and OpenSSL. `tls/build.sh` names the version and the checksum of its source, fetches it from Amazon's releases and compiles it with your clang. `gh --version --built-with` prints the version that is really in the file. For whoever wants to know without running it, the file has a line with the versions of AWS-LC and musl: `grep -ao 'built with AWS-LC[^[:cntrl:]]*' gh`.

## Why this one

A client in C did the same request with each, in one process per request, on the machine of [numbers.md](numbers.md):

| | whole process | memory | file | security notices |
|---|---|---|---|---|
| **AWS-LC 5.19.0, with musl** | 1.76 ms | 2.6 MB | 3.2 MB | yes, with releases |
| BoringSSL | 1.89 ms | 2.3 MB | 2.7 MB | none, and no releases |
| AWS-LC 5.19.0, with glibc | 1.99 ms | 3.3 MB | 3.9 MB | |
| LibreSSL 4.4.1 | 2.63 ms | 2.1 MB | 2.2 MB | yes |
| OpenSSL 3.5.10, trimmed | 3.37 ms | 4.7 MB | 4.8 MB | yes |

## The same file for everybody

Both libraries are fixed by version and checksum, and nothing of the machine that builds gets into the file, neither its folders nor its C library. Two builds in different folders are the same byte for byte. Another version of clang or Blood gives another file.

## What is checked

TLS 1.2 or 1.3, a fresh key for each connection, sealed ciphers only. The certificate has to lead to a root that the system trusts, be valid now, and name the host as an alternative name; a common name doesn't count. The limits that a root or an authority in between carries count: how many authorities may follow it, which names, for what use, until when, and any rule marked critical that nobody knows. No SHA-1 signature below the root, no RSA key under 2,048 bits and no curve but P-224 to P-521 and Ed25519 anywhere in the chain. The token is sent after all of that. `test/tls.py` tries 73 cases, most of them bad ones.

The system's folder of trusted roots is used where its files are named by hash, else its bundle. A certificate that a company adds there works.

AWS-LC is built without its second source of random numbers, which measures the processor for 20 ms at every start and is there for FIPS. The kernel's random numbers are used, as in OpenSSL.

## Security fixes

An update of the system doesn't reach a library inside a program, so somebody has to notice.

1. `tls/check.sh` asks [OSV](https://osv.dev), the public list of vulnerabilities, about the exact commit that is inside, and names newer releases. It fails when a vulnerability is known. GitHub runs it every day and tells the owner of the repository when it fails.
2. Put the new version, commit and checksum into `tls/build.sh` and run `test/all.sh`.
3. Commit, and build again wherever bh is installed.

The C library in the file is musl 1.2.6, built from its release with the checksum in `static/musl.sh`. bh uses it for memory, files, sockets and names. It looks a name up in `/etc/hosts` and then asks the servers of `/etc/resolv.conf`, as gh's own releases do, and doesn't read `/etc/nsswitch.conf`.
