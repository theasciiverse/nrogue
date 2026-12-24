// The game includes <ncurses.h>; on Windows that is PDCurses (build.sh).
#include <curses.h>
#ifdef MOUSE_MOVED
#undef MOUSE_MOVED  // also in windows.h
#endif
#define use_extended_names(yes) ((void)0)
