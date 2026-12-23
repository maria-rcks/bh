// measure COMMAND...: runs it with its output thrown away and says on descriptor 3:
// nanoseconds, processor microseconds, peak memory in KB, exit status. Tiny itself, so its own memory doesn't count.
#include <fcntl.h>
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
int main(int c, char **v) {
  struct timespec a, b; struct rusage u; int s; (void)c;
  clock_gettime(CLOCK_MONOTONIC, &a);
  pid_t p = vfork();
  if (!p) { int n = open("/dev/null", O_RDWR); dup2(n, 0); dup2(n, 1); dup2(n, 2); close(3); execv(v[1], v + 1); _exit(127); }
  wait4(p, &s, 0, &u); clock_gettime(CLOCK_MONOTONIC, &b);
  dprintf(3, "%lld %lld %ld %d\n", (b.tv_sec - a.tv_sec) * 1000000000LL + b.tv_nsec - a.tv_nsec,
          (u.ru_utime.tv_sec + u.ru_stime.tv_sec) * 1000000LL + u.ru_utime.tv_usec + u.ru_stime.tv_usec, u.ru_maxrss, WIFEXITED(s) ? WEXITSTATUS(s) : 255);
  return 0; }
