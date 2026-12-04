// task NB W1 (421Brain on Windows): forced into every Windows compile by CMakeLists.txt. The vendored LLVM libc
// asks math_errhandling whether to touch the floating-point exception flags; Windows' C library (and MinGW) may not
// define it. Without it the flags and errno are simply left alone: every result is the same.
#pragma once
#include <math.h>
#ifndef MATH_ERRNO
#define MATH_ERRNO 1
#endif
#ifndef MATH_ERREXCEPT
#define MATH_ERREXCEPT 2
#endif
#ifndef math_errhandling
#define math_errhandling 0
#endif
