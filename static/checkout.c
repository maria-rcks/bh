/* Where this program stands and whose files those are, for src/checkout.blood, and keeping a file, for
   src/logs.blood. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <pwd.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/file.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

/* The folder this was started in, 0 when it has no name. */
size_t bh_here(char *to, size_t n) { return getcwd(to, n) && *to == '/' ? strlen(to) : 0; }
/* Whether `path`, which ends with a zero that `n` counts, is the user's own. A link is looked at itself. */
int bh_mine(const char *path, size_t n) { struct stat s; return n > 1 && !lstat(path, &s) && !S_ISLNK(s.st_mode) && s.st_uid == geteuid(); }
/* The home folder by the list of users, which is the one that ssh goes by. */
size_t bh_home(char *to, size_t n) {
    struct passwd *p = getpwuid(getuid()); size_t k = p && p->pw_dir ? strlen(p->pw_dir) : 0;
    if (k > n) return 0;
    if (k) memcpy(to, p->pw_dir, k);
    return k;
}

static int put(int fd, const char *d, size_t n) {
    while (n) { ssize_t k = write(fd, d, n > 1 << 30 ? 1 << 30 : n); if (k < 0 && errno == EINTR) continue; if (k <= 0) return 0; d += k; n -= (size_t)k; }
    return 1;
}
/* Makes a folder and those above it, as gh does: for others to read and never to write, whatever the umask. */
int bh_folders(const char *path, size_t n) {
    char p[4096]; if (n < 2 || n > sizeof p || *path != '/') return 0;
    memcpy(p, path, n);
    for (char *c = p + 1;; c++) {
        if (*c && *c != '/') continue;
        char was = *c; *c = 0;
        if (mkdir(p, 0755) && errno != EEXIST && errno != EISDIR && errno != EROFS && errno != EACCES) return 0;
        *c = was; if (!was) break;
    }
    struct stat s; return !stat(path, &s) && S_ISDIR(s.st_mode);
}
/* Puts `data` into the folder `dir` as `name`, whole or not at all, for the user alone. A file that has come
   there meanwhile stays. The first way has no name to leave behind when this is killed. The second, for disks
   that don't know the first, always uses the same one, so what a killed call left is taken over by the next. */
int bh_keep(const char *dir, size_t a, const char *name, size_t b, const char *data, size_t n) {
    char path[4096], part[4200]; int fd = -1, ok = 0; struct stat s, t;
    if (a < 2 || b < 2 || a + b > sizeof path) return 0;
    snprintf(path, sizeof path, "%s/%s", dir, name);
#if defined O_TMPFILE && !defined SECOND_WAY
    if ((fd = open(dir, O_TMPFILE | O_WRONLY | O_CLOEXEC, 0600)) >= 0) {
        snprintf(part, sizeof part, "/proc/self/fd/%d", fd);
        ok = put(fd, data, n) && (!linkat(AT_FDCWD, part, AT_FDCWD, path, AT_SYMLINK_FOLLOW) || errno == EEXIST);
        close(fd); if (ok) return 1;
    }
#endif
    snprintf(part, sizeof part, "%s.part", path);
    for (int tries = 0; tries < 500; tries++) {
        if ((fd = open(part, O_WRONLY | O_CREAT | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK, 0600)) < 0) return 0;
        /* Whoever is writing goes first. Then the name may stand for another file, or for none. */
        int mine = !flock(fd, LOCK_EX | LOCK_NB), busy = !mine && errno == EWOULDBLOCK;
        if (fstat(fd, &s) || !S_ISREG(s.st_mode) || s.st_uid != geteuid() || s.st_nlink > 1 || (!mine && !busy)) { close(fd); return 0; }
        if (mine && !lstat(part, &t) && t.st_ino == s.st_ino && t.st_dev == s.st_dev) break;
        close(fd); fd = -1;
        if (!stat(path, &t)) return 1;
        nanosleep(&(struct timespec){0, 10000000}, 0);
    }
    if (fd < 0) return 0;
    if (!stat(path, &t)) ok = 1, unlink(part);
    else { ok = !fchmod(fd, 0600) && !ftruncate(fd, 0) && put(fd, data, n) && !rename(part, path); if (!ok) unlink(part); }
    close(fd); return ok;
}
/* A kept file, for reading. -1: there is none. -2: it's something that the original should look at.
   -3: a device, which has no size and so is no zip file. */
int bh_kept(const char *path, size_t n, uint64_t *size) {
    struct stat s; int fd = n > 1 ? open(path, O_RDONLY | O_NONBLOCK | O_CLOEXEC) : -1;
    if (fd < 0) return errno == ENOENT ? -1 : -2;
    int bad = fstat(fd, &s) ? -2 : S_ISREG(s.st_mode) ? 0 : S_ISCHR(s.st_mode) || S_ISBLK(s.st_mode) ? -3 : -2;
    if (bad) { close(fd); return bad; }
    *size = (uint64_t)s.st_size; return fd;
}
/* Up to `n` bytes from the place `at`. Fewer only at the file's end or when it can't be read. */
size_t bh_kept_at(int fd, uint64_t at, char *to, size_t n) {
    size_t k = 0;
    while (k < n) { ssize_t r = pread(fd, to + k, n - k, (off_t)(at + k)); if (r < 0 && errno == EINTR) continue; if (r <= 0) break; k += (size_t)r; }
    return k;
}
/* Ends as a write to a reader that has left ends any program, even where that signal was switched off: Go does. */
void bh_reader_left(void) { signal(SIGPIPE, SIG_DFL); sigset_t s; sigemptyset(&s); sigaddset(&s, SIGPIPE); sigprocmask(SIG_UNBLOCK, &s, 0); raise(SIGPIPE); }
