// Stands in for the original: says a version, notes that it was asked, then becomes TARGET or leaves with 77.
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int main(int c, char **v) {
  if (c == 2 && !strcmp(v[1], "--version")) { puts("gh version " VERSION " (2026-01-01)\nhttps://x"); return 0; }
  char *h = getenv("HANDED"); if (h) close(open(h, O_CREAT | O_WRONLY, 0600));
  char *t = getenv("TARGET"); if (t) execv(t, v);
  return 77; }
