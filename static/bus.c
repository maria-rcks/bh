/* A socket to the user's session bus, for src/keyring.blood. Nothing here waits longer than it is told to. */
#define _GNU_SOURCE
#include <errno.h>
#include <poll.h>
#include <stddef.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>
#include <sys/resource.h>
#ifdef __linux__
#include <sys/prctl.h>
#endif

/* Makes this process one that leaves no core file and that no other program of the user can look into, until the
   original takes its place. Gives the user's number, or -1 where that can't be done or the keyring isn't this one. */
long bh_bus_quiet(void) {
#ifdef __linux__
    if (getuid() == geteuid() && getgid() == getegid() && !prctl(PR_SET_DUMPABLE, 0, 0, 0, 0)) return (long)getuid();
#elif defined __APPLE__
    /* Only the core file. gh itself takes no other care here. */
    struct rlimit none = {0, 0};
    if (getuid() == geteuid() && getgid() == getegid() && !setrlimit(RLIMIT_CORE, &none)) return (long)getuid();
#endif
    return -1;
}
/* `path` ends with a zero that `n` counts. -1 when nobody takes the connection at once. */
int bh_bus_open(const char *path, size_t n) {
#ifdef __linux__
    struct sockaddr_un a = {.sun_family = AF_UNIX}; int fd;
    if (n < 2 || n > sizeof a.sun_path) return -1;
    memcpy(a.sun_path, path, n);
    if ((fd = socket(AF_UNIX, SOCK_STREAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0)) < 0) return -1;
    if (!connect(fd, (struct sockaddr *)&a, (socklen_t)(offsetof(struct sockaddr_un, sun_path) + n))) {
        /* A bus of somebody else would only be one if the address was planted. */
        struct ucred who; socklen_t k = sizeof who;
        if (!getsockopt(fd, SOL_SOCKET, SO_PEERCRED, &who, &k) && (who.uid == geteuid() || who.uid == 0)) return fd;
    }
    close(fd);
#endif
    return -1;
}
/* All of `d` or nothing: what is said here is far smaller than what a socket holds. */
int bh_bus_put(int fd, const char *d, size_t n) {
#ifdef __linux__
    return send(fd, d, n, MSG_NOSIGNAL) == (ssize_t)n;
#else
    return 0;
#endif
}
/* What comes within `ms`. 0 when nothing does, or the other side is gone. */
size_t bh_bus_get(int fd, char *to, size_t n, int ms) {
    struct pollfd p = {fd, POLLIN, 0}; ssize_t k;
    if (poll(&p, 1, ms) != 1) return 0;
    k = read(fd, to, n); return k > 0 ? (size_t)k : 0;
}
void bh_bus_close(int fd) { close(fd); }
