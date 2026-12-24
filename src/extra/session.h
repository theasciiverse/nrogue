#ifndef SESSION_H
#define SESSION_H

//
// Asciiverse packaging: where files go, and the session log (PATCHES.md).
//
#include <string>

namespace Session
{
  // name inside the state folder: $XDG_STATE_HOME/nrogue, on Windows
  // %LOCALAPPDATA%\nrogue; the folder is made if need be
  std::string StatePath(const std::string& name);

  // the first config.txt there is: state folder, then beside the binary;
  // empty if there is none
  std::string ConfigPath();

  // LOG_LEVEL=error|warn|info|debug writes the session to stderr
  bool Logs(int level);
  void Log(int level, const char* format, ...);
}

#define LogError(format, ...) Session::Log(0, format, ##__VA_ARGS__)
#define LogWarn(format, ...)  Session::Log(1, format, ##__VA_ARGS__)
#define LogInfo(format, ...)  Session::Log(2, format, ##__VA_ARGS__)
#define LogDebug(format, ...) Session::Log(3, format, ##__VA_ARGS__)

#endif
