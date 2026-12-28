#include "interface.h"
#include <dirent.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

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

void restart_interface(void) {
    system("/bin/setprop ctl.stop zkswe");
    sleep(1);
    for (size_t i = 0; i < sizeof STARTED_BY_THE_INTERFACE / sizeof *STARTED_BY_THE_INTERFACE; i++)
        stop_processes(STARTED_BY_THE_INTERFACE[i]);
    if (!access(CHIP_LINE, F_OK)) {
        stop_processes("relay"); /* The interface starts the relay that lies in memory. */
        rename(CHIP_LINE, LINE);
    }
    system("/bin/setprop ctl.start zkswe");
}
