#ifdef _WIN32
#include <windows.h>
#else
#include <dlfcn.h>
#endif
#include <stdio.h>
#include <stdlib.h>
#include "recomp_module.h"

int main(int argc, char **argv) {
    if (argc != 4) return 8;
#ifdef _WIN32
    HMODULE lib = LoadLibraryA(argv[1]);
    if (!lib) { fprintf(stderr, "LoadLibrary failed: %lu\n", GetLastError()); return 1; }
    RecompModuleEntry open_module = (RecompModuleEntry)GetProcAddress(lib, KEY3DS_MODULE_ENTRY);
#else
    void *lib = dlopen(argv[1], RTLD_NOW | RTLD_LOCAL);
    if (!lib) { fprintf(stderr, "dlopen failed: %s\n", dlerror()); return 1; }
    RecompModuleEntry open_module = (RecompModuleEntry)dlsym(lib, KEY3DS_MODULE_ENTRY);
#endif
    if (!open_module) return 2;
    RecompHost host = {0};
    host.version = KEY3DS_MODULE_VERSION + 1;
    if (open_module(&host)) return 3;
    host.version = KEY3DS_MODULE_VERSION;
    const RecompGame *game = open_module(&host);
    if (!game || game->version != host.version || !game->functions || !game->function_count) return 4;
    const RecompEntry *table = game->functions;
    if (game->function_count != strtoul(argv[2], NULL, 0) || table[0].addr != 0x100000) return 5;
    for (size_t i = 0; i < game->function_count; ++i) {
        if (!table[i].fn || (i && table[i-1].addr >= table[i].addr)) return 6;
        if (table[i].addr >= strtoul(argv[3], NULL, 0)) return 7;
    }
    printf("ABI %u, %zu entries, first %08X, last %08X\n", game->version,
           game->function_count, table[0].addr, table[game->function_count-1].addr);
#ifdef _WIN32
    FreeLibrary(lib);
#else
    dlclose(lib);
#endif
    return 0;
}
