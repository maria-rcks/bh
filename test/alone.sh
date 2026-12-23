#!/bin/bash
# alone.sh COMMAND...: runs it with a network of its own and private copies of the hosts file and the
# trusted roots, so it can be api.github.com without touching the machine. Needs no root where users
# may make namespaces; elsewhere it asks sudo for them.
d=$(mktemp -d); trap 'rm -rf "$d"' EXIT; cp /etc/hosts "$d/hosts"; cp -rL /etc/ssl/certs "$d/certs" 2> /dev/null; chmod -R u+w "$d"
export ALONE=1
in='ip link set lo up && mount --bind "$1/hosts" /etc/hosts && mount --bind "$1/certs" /etc/ssl/certs && shift && exec "$@"'
if unshare -Urnm true 2> /dev/null; then unshare -Urnm bash -c "$in" alone "$d" "$@"
else sudo --preserve-env unshare -nm --propagation private env PATH="$PATH" bash -c "$in" alone "$d" "$@"; r=$?; sudo chown -R "$(id -u)" "$d"; exit $r; fi
