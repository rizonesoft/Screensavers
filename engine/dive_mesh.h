#pragma once
#include <stdint.h>
/* The dive's geometry (design/SPEC.md "The dive"), rebuilt by tools/dive_mesh.mjs from the page's own builders.
   A point's p is the page's position times 32767 / (scale / 65536), n its normal times 32767, q its place on the sheet
   times 32767 / (sheet / 65536), and part the page's part times ten (31 is the second fin on the midline, -30 the turtle's left flipper).
   The manta carries (u, v, part) in p alone and the painter shapes it, as it shapes the turtle's flippers (parts 30 and 40, signed by side)
   and the jellyfish's arms (20) and tentacles (30). */
typedef struct {
    int16_t p[3], n[3], q[3];
    int16_t part;
} dive_vertex;
typedef struct {
    const dive_vertex *vertices;
    const uint16_t *indices;
    const uint16_t *adjacent; /* reduced mesh alone: the face across each edge, 65535 for none */
    unsigned count, faces;
} dive_part;
enum dive_id {
    DIVE_AMBERJACK, DIVE_TREVALLY, DIVE_SARDINE, DIVE_BARRACUDA, DIVE_BANNERFISH, DIVE_TUNA, DIVE_FUSILIER, DIVE_MAHI, DIVE_SAILFISH,
    DIVE_REMORA, DIVE_CLOWNFISH, DIVE_CHROMIS, DIVE_MORAY, DIVE_REEFSHARK, DIVE_HAMMERHEAD, DIVE_WHALESHARK, DIVE_DOLPHIN, DIVE_MOLA,
    DIVE_HUMPBACK, DIVE_TURTLE, DIVE_MANTA, DIVE_JELLYFISH,
    /* The reef: each of the six colonies near, then the lighter shape for far ones. */
    DIVE_TABLE, DIVE_TABLE_FAR, DIVE_STAGHORN, DIVE_STAGHORN_FAR, DIVE_FAN, DIVE_FAN_FAR, DIVE_BARREL, DIVE_BARREL_FAR, DIVE_WHIPS,
    DIVE_WHIPS_FAR, DIVE_LETTUCE, DIVE_LETTUCE_FAR, DIVE_ANEMONE, DIVE_GRASS, DIVE_TUBES, DIVE_CLAM, DIVE_ANTHIAS,
    DIVE_MODELS
};
/* scale and sheet in Q16. species is the page's sp, the branch of CAST_FS that paints the skin, or -1; mode, wave and eye are the page's, in Q16. */
typedef struct {
    const char *name;
    dive_part full, cpu;
    int scale, sheet, species, mode;
    int wave[4], eye[3];
} dive_model;
extern const dive_model dive_models[DIVE_MODELS];
