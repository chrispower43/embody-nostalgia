#include <stdio.h>
#include <stdlib.h>
#include <dirent.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#include <errno.h>

int is_directory_empty(const char *path) {
    struct dirent *entry;
    DIR *dp = opendir(path);
    if (dp == NULL) {
        perror("opendir");
        return 0; // assume not empty if error
    }

    int count = 0;
    while ((entry = readdir(dp)) != NULL) {
        if (strcmp(entry->d_name, ".") != 0 && strcmp(entry->d_name, "..") != 0) {
            count++;
            break;
        }
    }

    closedir(dp);
    return count == 0;
}

void delete_empty_dirs(const char *root) {
    DIR *dir;
    struct dirent *entry;
    char path[4096];

    dir = opendir(root);
    if (!dir) {
        perror("opendir");
        return;
    }

    while ((entry = readdir(dir)) != NULL) {
        // Skip "." and ".."
        if (strcmp(entry->d_name, ".") == 0 || strcmp(entry->d_name, "..") == 0)
            continue;

        snprintf(path, sizeof(path), "%s/%s", root, entry->d_name);

        struct stat st;
        if (stat(path, &st) == -1) {
            perror("stat");
            continue;
        }

        if (S_ISDIR(st.st_mode)) {
            delete_empty_dirs(path); // Recurse into subdirectory

            if (is_directory_empty(path)) {
                if (rmdir(path) == 0) {
                    printf("Deleted empty directory: %s\n", path);
                } else {
                    perror("rmdir");
                }
            }
        }
    }

    closedir(dir);
}

int main(int argc, char *argv[]) {
    const char *target_dir = "./subjects/"; // default to current directory
    if (argc > 1) {
        target_dir = argv[1];
    }

    delete_empty_dirs(target_dir);

    return 0;
}

