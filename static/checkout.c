/* Where this program stands and whose files those are, for src/checkout.blood. */
#include <pwd.h>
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
