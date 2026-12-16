#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "student_mini_scalar.c"

static uint64_t rng = 0x9e3779b97f4a7c15ULL;
static uint32_t r32(void) {
    rng ^= rng << 7; rng ^= rng >> 9; rng ^= rng << 8;
    return (uint32_t)rng;
}
static float bitsf(uint32_t b) { union { uint32_t u; float f; } v = {b}; return v.f; }
static uint32_t fbits(float f) { union { uint32_t u; float f; } v = {f}; return v.u; }

int main(int argc, char **argv) {
    long n = argc > 1 ? strtol(argv[1], 0, 0) : 2000000;
    long fails = 0;
    /* scale range exponents 2^-16 .. 2^16 => biased 111..143 */
    for (long i = 0; i < n; ++i) {
        int32_t value;
        switch (i & 7) {
        case 0: value = (int32_t)r32() % 260097; break;
        case 1: value = -(int32_t)(r32() % 260097); break;
        case 2: value = 0; break;
        case 3: value = 127 * 128 * 16; break;
        case 4: value = -128 * 128 * 16; break;
        default: value = (int32_t)(r32() % (2 * 260096 + 1)) - 260096; break;
        }
        uint32_t exp = 111 + (r32() % 32);
        uint32_t frac; uint32_t kind = r32() % 8;
        if (kind == 0) frac = 0;
        else if (kind == 1) frac = 0x7fffff;
        else if (kind == 2) frac = 1;
        else frac = r32() & 0x7fffff;
        uint32_t sb = (exp << 23) | frac;
        if ((r32() & 31) == 0) sb = 0x47800000u; /* exact 2^16 upper bound */
        int16_t ref, got;
        int rc = course_int32_scale_to_q5_11(value, bitsf(sb), &ref);
        got = p3_scale_q5_11(value, sb);
        if (rc != 0 || ref != got) {
            if (++fails <= 20) printf("SCALE fail value=%d sb=%08x ref=%d got=%d rc=%d\n", value, sb, ref, got, rc);
        }
    }
    for (long i = 0; i < n; ++i) {
        uint32_t mag;
        switch (i & 7) {
        case 0: mag = r32() & 0x3fffffff; break;
        case 1: mag = r32() & 0x1fffffff; break;
        case 2: mag = 0; break;
        case 3: mag = 0x40000000; break;
        case 4: mag = r32() & 0x7fffffff; break;
        default: mag = r32() & 0x3fffffff; break;
        }
        if (mag > 0x40000000u) mag = 0x40000000u;
        unsigned neg = r32() & 1;
        uint32_t exp = 111 + (r32() % 32);
        uint32_t frac; uint32_t kind = r32() % 8;
        if (kind == 0) frac = 0;
        else if (kind == 1) frac = 0x7fffff;
        else if (kind == 2) frac = 1;
        else frac = r32() & 0x7fffff;
        uint32_t sb = (exp << 23) | frac;
        if ((r32() & 31) == 0) sb = 0x47800000u; /* exact 2^16 upper bound */
        int64_t v = neg ? -(int64_t)mag : (int64_t)mag;
        int8_t ref = 0, got;
        int rc = course_q22_requantize_int8(v, bitsf(sb), &ref);
        got = p3_requant_i8(mag, neg, sb);
        if (rc != 0 || ref != got) {
            if (++fails <= 40) printf("REQ fail v=%lld sb=%08x ref=%d got=%d rc=%d\n", (long long)v, sb, ref, got, rc);
        }
    }
    printf("fails=%ld\n", fails);
    return fails ? 1 : 0;
}
