/* What happens when there is no memory left: a sentence, instead of the runtime's report with addresses.
   build.sh lets this take the place of the runtime's own function. */
#include <unistd.h>
_Noreturn void __blood_trap_arena_out_of_memory(const void *site) {
    static const char said[] = "gh: out of memory\n"; (void)site;
    if (write(2, said, sizeof said - 1)) {}
    _exit(1);
}
