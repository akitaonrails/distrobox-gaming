#define _GNU_SOURCE
#include <dlfcn.h>
#include <linux/fs.h>
#include <stdarg.h>
#include <string.h>
#include <sys/ioctl.h>
#include <unistd.h>

/*
 * Wine's ntdll get_dir_case_sensitivity() probes directory fds with
 * ioctl(fd, FS_IOC_GETFLAGS, &flags) and checks FS_CASEFOLD_FL (0x40000000).
 * On case-sensitive Linux filesystems without kernel casefold (e.g. btrfs),
 * every ENOENT probe of an optional stage file in RyGT's 28,211-file
 * shaders/CUSA03220-direct-sets/ directory falls back to scanning the entire
 * directory via getdents64(), turning splash-screen shader prewarming into a
 * single-threaded ~15-minute kernel bottleneck.
 *
 * RyGT's own shader store uses 100% lowercase hex/extension filenames.
 * Reporting FS_CASEFOLD_FL strictly for RyGT's .../shaders directories makes
 * Wine use direct O(1) stat()/open() lookups with zero readdir() sweeps.
 */
#ifndef FS_CASEFOLD_FL
#define FS_CASEFOLD_FL 0x40000000
#endif

typedef int (*real_ioctl_fn)(int, unsigned long, void *);

static int is_shaders_dir_path(const char *path, ssize_t len) {
    if (strstr(path, "/shaders/") != NULL) {
        return 1;
    }
    if (len >= 8 && memcmp(path + len - 8, "/shaders", 8) == 0) {
        return 1;
    }
    return 0;
}

int ioctl(int fd, unsigned long request, ...) {
    static real_ioctl_fn real_ioctl = NULL;
    if (!real_ioctl) {
        real_ioctl = (real_ioctl_fn)dlsym(RTLD_NEXT, "ioctl");
    }

    va_list ap;
    va_start(ap, request);
    void *arg = va_arg(ap, void *);
    va_end(ap);

    int rc = real_ioctl(fd, request, arg);
    if (request == (unsigned long)FS_IOC_GETFLAGS && arg != NULL && fd >= 0) {
        char proc_fd[64];
        char target[512];
        const char prefix[] = "/proc/self/fd/";
        memcpy(proc_fd, prefix, sizeof(prefix) - 1);
        char digits[20];
        int n = 0;
        unsigned int u = (unsigned int)fd;
        do {
            digits[n++] = (char)('0' + (u % 10));
            u /= 10;
        } while (u > 0);
        int pos = (int)(sizeof(prefix) - 1);
        while (n > 0) {
            proc_fd[pos++] = digits[--n];
        }
        proc_fd[pos] = '\0';

        ssize_t len = readlink(proc_fd, target, sizeof(target) - 1);
        if (len > 0) {
            target[len] = '\0';
            if (is_shaders_dir_path(target, len)) {
                int flags = (rc == 0) ? *(int *)arg : 0;
                *(int *)arg = flags | (int)FS_CASEFOLD_FL;
                return 0;
            }
        }
    }
    return rc;
}
