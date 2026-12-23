/* Where this program stands and whose files those are, for src/checkout.blood, and keeping a file, for
   src/logs.blood. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <pwd.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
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
/* Puts `data` into the folder `dir` as `name`, whole or not at all, for the user alone. A file that has come
   there meanwhile stays. The first way has no name to leave behind when this is killed. */
int bh_keep(const char *dir, size_t a, const char *name, size_t b, const char *data, size_t n) {
    char path[4096], part[4200]; int fd = -1, ok = 0;
    if (a < 2 || b < 2 || a + b > sizeof path) return 0;
    snprintf(path, sizeof path, "%s/%s", dir, name);
#ifdef O_TMPFILE
    if ((fd = open(dir, O_TMPFILE | O_WRONLY | O_CLOEXEC, 0600)) >= 0) {
        snprintf(part, sizeof part, "/proc/self/fd/%d", fd);
        ok = put(fd, data, n) && (!linkat(AT_FDCWD, part, AT_FDCWD, path, AT_SYMLINK_FOLLOW) || errno == EEXIST);
        close(fd); if (ok) return 1;
    }
#endif
    snprintf(part, sizeof part, "%s.%ld", path, (long)getpid());
    if ((fd = open(part, O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC | O_NOFOLLOW, 0600)) < 0) return 0;
    ok = put(fd, data, n); ok = !close(fd) && ok && !rename(part, path);
    if (!ok) unlink(part);
    return ok;
}
