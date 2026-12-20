/* cc -O3 -Iengine tools/bake_fjord.c engine/{noise,random,maths}.c -o "$scratch/bake"
   node tools/peaks.js | "$scratch/bake" "$scratch/heights" > engine/fjord_data.h */
#include <stdio.h>
#define FJORD_BAKE
#include "fjord.c"

int main(int argc, char **argv) {
    if (argc != 2 || fread(base, sizeof base, 1, stdin) != 1) return 1;
    for (int i = 0; i < 192 * 192; i++)
        base[i].h = base[i].h * 5 / 2 - K(300);
    for (int j = 0; j < 2048; j++)
        for (int i = 0; i < 2048; i++)
            peaks[j * 2048 + i] = detail((2 * i + 1) * 320 - 10 * Q, K(1400) + (2 * j + 1) * 224);
    FILE *file = fopen(argv[1], "wb");
    if (!file || fwrite(peaks, sizeof peaks, 1, file) != 1 || fclose(file)) return 2;
    puts("/* tools/bake_fjord.c */\nstatic const facet ranges[LAND_X*LAND_Y] = {");
    for (int j = 0; j < LAND_Y; j++)
        for (int i = 0; i < LAND_X; i++) {
            /* Average four subcell rays in linear material space. Keep the
               coverage separate so a silhouetted tree admits moving sky. */
            int west = 0, east = 0, air = 0, hits = 0;
            for (int r = 0; r < 4; r++) {
                int u = (4 * i + 2 * (r & 1) + 1 - 2 * LAND_X) * Q / 2800;
                int v = (4 * j + 2 * (r >> 1) + 1) * Q / 3600;
                facet f = trace(divq(u, Q - mag(u) / 2), divq(v, Q - 2 * v));
                if (!f.air) continue;
                west += f.west;
                east += f.east;
                air += f.air;
                ++hits;
            }
            if (hits)
                printf("[%d]={%d,%d,%d,%d},%s", j * LAND_X + i, (west + hits / 2) / hits,
                       (east + hits / 2) / hits, (air + hits / 2) / hits, hits, (i % 5 == 0) ? "\n" : "");
        }
    puts("\n};");
    return ferror(stdout);
}
