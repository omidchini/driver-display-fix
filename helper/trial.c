/* Restarts the display's interface, and then the whole display after 10 minutes unless the keep file appears.
 *
 * trial <keep file>
 */
#include "interface.h"
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <sys/reboot.h>
#include <unistd.h>

enum { SECONDS_TO_CONFIRM = 600 };

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "trial <keep file>\n");
        return 2;
    }
    unlink(argv[1]);
    printf("the screen restarts now\n");
    fflush(stdout);
    signal(SIGHUP, SIG_IGN); /* The closing connection may hang up before the child has a session of its own. */
    if (fork()) return 0;
    setsid();
    int silent = open("/dev/null", O_RDWR);
    for (int stream = 0; stream < 3; stream++) dup2(silent, stream);

    restart_interface();
    for (int waited = 0; waited < SECONDS_TO_CONFIRM; waited++) {
        if (!access(argv[1], F_OK)) return 0;
        sleep(1);
    }
    sync();
    return reboot(RB_AUTOBOOT);
}
