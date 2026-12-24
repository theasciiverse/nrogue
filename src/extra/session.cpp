#include "session.h"

#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <filesystem>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#elif defined(__APPLE__)
#include <mach-o/dyld.h>
#endif

namespace fs = std::filesystem;

namespace
{
  const char* Env(const char* name)
  {
    const char* value = std::getenv(name);
    return (value && *value) ? value : nullptr;
  }

  fs::path StateFolder()
  {
    fs::path base;
    if (const char* xdg = Env("XDG_STATE_HOME"))
    {
      base = xdg;
    }
#ifdef _WIN32
    else if (const char* local = Env("LOCALAPPDATA"))
    {
      base = local;
    }
#endif
    else if (const char* home = Env("HOME"))
    {
      base = fs::path(home) / ".local" / "state";
    }
    else
    {
      return ".";
    }

    std::error_code ec;
    fs::create_directories(base / "nrogue", ec);
    if (ec)
    {
      LogError("no state folder: %s", ec.message().c_str());
    }
    return base / "nrogue";
  }

  fs::path BinaryFolder()
  {
    std::error_code ec;
#ifdef _WIN32
    char path[MAX_PATH] = { 0 };
    GetModuleFileNameA(nullptr, path, MAX_PATH - 1);
    return fs::path(path).parent_path();
#elif defined(__APPLE__)
    char path[4096] = { 0 };
    uint32_t size = sizeof(path);
    _NSGetExecutablePath(path, &size);
    return fs::weakly_canonical(path, ec).parent_path();
#else
    return fs::read_symlink("/proc/self/exe", ec).parent_path();
#endif
  }
}

namespace Session
{
  std::string StatePath(const std::string& name)
  {
    return (StateFolder() / name).string();
  }

  std::string ConfigPath()
  {
    for (const fs::path& folder : { StateFolder(), BinaryFolder() })
    {
      std::error_code ec;
      if (fs::exists(folder / "config.txt", ec))
      {
        return (folder / "config.txt").string();
      }
    }
    return "";
  }

  bool Logs(int level)
  {
    static const int wanted = []
    {
      const char* env = Env("LOG_LEVEL");
      const std::string name = env ? env : "";
      return name == "error" ? 0
           : (name == "warn" || name == "warning") ? 1
           : name == "info"  ? 2
           : (name == "debug" || name == "trace") ? 3
           : -1;
    }();
    return level <= wanted;
  }

  void Log(int level, const char* format, ...)
  {
    if (!Logs(level))
    {
      return;
    }

    static const char* names[] = { "error", "warn", "info", "debug" };
    char when[16];
    const std::time_t now = std::time(nullptr);
    std::strftime(when, sizeof(when), "%H:%M:%S", std::localtime(&now));
    std::fprintf(stderr, "%s %-5s ", when, names[level]);

    va_list args;
    va_start(args, format);
    std::vfprintf(stderr, format, args);
    va_end(args);
    std::fputc('\n', stderr);
  }
}
