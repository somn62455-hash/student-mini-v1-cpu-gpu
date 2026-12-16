#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "student_mini_native_nano.h"

int ref_expert(void *user, unsigned expert, const int8_t *x, float input_scale,
               const mini_native_model *m, uint16_t *out);

static uint64_t rng = 0x123456789abcdefULL;
static uint32_t r32(void) { rng ^= rng << 7; rng ^= rng >> 9; rng ^= rng << 8; return (uint32_t)rng; }
static float rf(uint32_t lo, uint32_t hi) {
    union { uint32_t u; float f; } v;
    uint32_t e = lo % 33; /* 2^-16..2^16 via biased exp 111..143 */
    uint32_t frac = hi & 0x7fffff;
    if (e == 32) frac = 0; /* exactly 2^16 */
    v.u = ((111u + e) << 23) | frac;
    return v.f;
}
int main(int argc, char **argv) {
    long n = argc > 1 ? strtol(argv[1], 0, 0) : 20000;
    int8_t weight[MINI_TENSOR_COUNT][7168];
    int8_t x[16];
    mini_native_model m;
    memset(&m, 0, sizeof(m));
    for (int i = 0; i < MINI_TENSOR_COUNT; ++i) { m.weight[i] = weight[i]; m.scale[i] = 0.01f; }
    long fails = 0;
    for (long it = 0; it < n; ++it) {
        for (int t = 0; t < MINI_TENSOR_COUNT; ++t) {
            int sz = (t == MINI_ROUTER) ? 32 : (t == MINI_SHARED_GATE || t == MINI_SHARED_UP || t == MINI_SHARED_DOWN) ? 256 : (t == MINI_ATTN_NORM || t == MINI_MOE_NORM || t == MINI_FINAL_NORM) ? 16 : 512;
            if (t == MINI_EMBEDDING || t == MINI_LM_HEAD) sz = 4096;
            for (int k = 0; k < sz; ++k) weight[t][k] = (int8_t)(r32() & 0xff);
        }
        for (int k = 0; k < 16; ++k) x[k] = (int8_t)(r32() & 0xff);
        for (int t = 0; t < MINI_TENSOR_COUNT; ++t) m.scale[t] = rf(r32(), r32());
        float input_scale = rf(r32(), r32());
        unsigned expert = r32() % 3;
        int refc = 0, gotc = 0;
        uint16_t ref[16], got[16];
        if (expert == 0) { /* keep gate/up product in valid contract range; parent returns -2 otherwise */
        }
        /* parent may return -2 if input_scale*scale exceeds contract; only compare when within */
        refc = ref_expert(0, expert, x, input_scale, &m, ref);
        gotc = mini_native_scalar_expert(0, expert, x, input_scale, &m, got);
        if (refc != gotc) {
            if (++fails <= 10) printf("rc fail it=%ld exp=%u ref=%d got=%d\n", it, expert, refc, gotc);
        } else if (refc == 0 && memcmp(ref, got, sizeof(ref)) != 0) {
            if (++fails <= 10) printf("data fail it=%ld exp=%u ref0=%04x got0=%04x\n", it, expert, ref[0], got[0]);
        }
    }
    printf("fails=%ld\n", fails);
    return fails ? 1 : 0;
}
