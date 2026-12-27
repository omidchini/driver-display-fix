/* Restarts the display's interface, and then the whole display after 10 minutes unless the keep file appears.
 *
 * trial <keep file>
 */
#include <dirent.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/reboot.h>
#include <unistd.h>

enum { SECONDS_TO_CONFIRM = 600 };

#define LINE "/dev/ttyS1"
#define CHIP_LINE "/dev/ttyS1.chip"

static const char *const STARTED_BY_THE_INTERFACE[] = {"lyLinkApp", "gocsdk"};

static void stop_processes(const char *name) {
    DIR *processes = opendir("/proc");
    if (!processes) return;
    for (struct dirent *entry; (entry = readdir(processes));) {
        int id = atoi(entry->d_name);
        if (id <= 1) continue;
        char path[64], command[256] = "";
        snprintf(path, sizeof path, "/proc/%d/cmdline", id);
        FILE *file = fopen(path, "r");
        if (!file) continue;
        size_t size = fread(command, 1, sizeof command - 1, file);
        fclose(file);
        command[size] = 0;
        const char *program = strrchr(command, '/');
        if (!strcmp(program ? program + 1 : command, name)) kill(id, SIGKILL);
    }
    closedir(processes);
}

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

    system("/bin/setprop ctl.stop zkswe");
    sleep(1);
    for (size_t i = 0; i < sizeof STARTED_BY_THE_INTERFACE / sizeof *STARTED_BY_THE_INTERFACE; i++)
        stop_processes(STARTED_BY_THE_INTERFACE[i]);
    if (!access(CHIP_LINE, F_OK)) {
        stop_processes("relay"); /* The interface starts the relay that lies in memory. */
        rename(CHIP_LINE, LINE);
    }
    system("/bin/setprop ctl.start zkswe");
    for (int waited = 0; waited < SECONDS_TO_CONFIRM; waited++) {
        if (!access(argv[1], F_OK)) return 0;
        sleep(1);
    }
    sync();
    return reboot(RB_AUTOBOOT);
}
