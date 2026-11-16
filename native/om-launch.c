// SPDX-License-Identifier: BSD-3-Clause
#include <mach-o/dyld.h>
#include <sys/wait.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#ifndef OM_PROFILE_NAME
#define OM_PROFILE_NAME "OpenModelica-1.27.2-preview"
#endif

static void fail(const char *message) { perror(message); exit(1); }

int main(int argc, char **argv)
{
  (void)argc;
  char executable[PATH_MAX], resolved[PATH_MAX], contents[PATH_MAX];
  char prefix[PATH_MAX], libraries[PATH_MAX * 2], path[PATH_MAX * 2], target[PATH_MAX];
  uint32_t size = sizeof(executable);
  if (_NSGetExecutablePath(executable, &size) || !realpath(executable, resolved)) fail("Executable path");
  if (snprintf(contents, sizeof(contents), "%s", resolved) >= sizeof(contents)) fail("Path length");
  char *slash = strrchr(contents, '/'); if (!slash) return 1; *slash = 0;
  slash = strrchr(contents, '/'); if (!slash) return 1; *slash = 0;
  const char *home = getenv("HOME"); if (!home) return 1;
  if (snprintf(prefix, sizeof(prefix), "%s/Resources/omc", contents) >= sizeof(prefix) ||
      snprintf(libraries, sizeof(libraries), "%s/Resources/libraries:%s/.openmodelica/libraries", contents, home) >= sizeof(libraries) ||
      snprintf(path, sizeof(path), "%s/bin:/usr/bin:/bin:/usr/sbin:/sbin", prefix) >= sizeof(path)) return 1;
  if (setenv("OPENMODELICAHOME", prefix, 1) || setenv("OPENMODELICALIBRARY", libraries, 1) || setenv("PATH", path, 1)) fail("Environment");
  if (!getenv("CMAKE_GENERATOR") && setenv("CMAKE_GENERATOR", "Ninja", 1)) fail("CMake generator");
  if (!getenv("DEVELOPER_DIR") && !access("/Applications/Xcode.app/Contents/Developer/usr/bin/xcodebuild", X_OK))
    if (setenv("DEVELOPER_DIR", "/Applications/Xcode.app/Contents/Developer", 1)) fail("Xcode selection");
#ifdef OM_LAUNCH_GUI
  char config[PATH_MAX], work[PATH_MAX], helper[PATH_MAX];
  if (snprintf(config, sizeof(config), "%s/Library/Application Support/ALSETLab/%s/config", home, OM_PROFILE_NAME) >= sizeof(config) ||
      snprintf(work, sizeof(work), "%s/Library/Application Support/ALSETLab/%s/work", home, OM_PROFILE_NAME) >= sizeof(work) ||
      snprintf(helper, sizeof(helper), "%s/MacOS/configure-profile", contents) >= sizeof(helper)) return 1;
  if (setenv("XDG_CONFIG_HOME", config, 1)) fail("Private settings");
  unsetenv("QT_PLUGIN_PATH");
  unsetenv("QT_QPA_PLATFORM_PLUGIN_PATH");
  unsetenv("QML_IMPORT_PATH");
  unsetenv("QML2_IMPORT_PATH");
  pid_t pid = fork(); if (pid < 0) fail("Profile fork");
  if (!pid) { execl(helper, helper, libraries, work, (char *)NULL); fail("Profile helper"); }
  int status; if (waitpid(pid, &status, 0) < 0 || !WIFEXITED(status) || WEXITSTATUS(status)) return 1;
  if (chdir(work)) fail("Working directory");
  if (snprintf(target, sizeof(target), "%s/MacOS/OMEdit.bin", contents) >= sizeof(target)) return 1;
#else
  if (snprintf(target, sizeof(target), "%s/bin/omc", prefix) >= sizeof(target)) return 1;
#endif
  argv[0] = target;
  execv(target, argv);
  fail("OpenModelica execution");
}
