#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "include/operator_scalar.h"

static uint64_t rng = 0x9e3779b97f4a7c15ULL;
static uint32_t r32(void) {
    rng ^= rng << 7; rng ^= rng >> 9; rng ^= rng << 8;
    return (uint32_t)rng;
}
static float bitsf(uint32_t b) { union { uint32_t u; float f; } v = {b}; return v.f; }
static uint32_t fbits(float f) { union { uint32_t u; float f; } v = {.f = f}; return v.u; }

static uint64_t div_alt(uint64_t num, uint64_t den, int mode) {
    /* mode 0 = half-up (away from zero magnitude), 1 = truncation */
    uint64_t q = num / den;
    if (mode == 0) {
        uint64_t r = num % den;
        if (r >= (den >> 1) && (den & 1u) == 0u) ++q;
        else if ((den & 1u) && r > (den >> 1)) ++q;
    }
    return q;
}

static int16_t alt_scale(int32_t value, float scale, int mode) {
    uint32_t bits = fbits(scale);
    int exponent = (int)((bits >> 23) & 0xffu);
    uint64_t significand = UINT64_C(0x800000) | (bits & 0x7fffffu);
    uint64_t magnitude = value < 0 ? (uint64_t)(-(int64_t)value) : (uint64_t)value;
    uint64_t product = magnitude * significand;
    int shift = exponent - 139;
    uint64_t scaled = shift >= 0 ? product << shift : div_alt(product, UINT64_C(1) << -shift, mode);
    if (value < 0) return scaled >= 32768u ? INT16_MIN : (int16_t)-(int32_t)scaled;
    return scaled >= 32767u ? INT16_MAX : (int16_t)scaled;
}

static int8_t alt_requant(int64_t value, float scale, int mode) {
    uint32_t bits = fbits(scale);
    int exponent = (int)((bits >> 23) & 0xffu);
    uint64_t significand = UINT64_C(0x800000) | (bits & 0x7fffffu);
    uint64_t magnitude = value < 0 ? (uint64_t)(-value) : (uint64_t)value;
    int shift = 128 - exponent;
    uint64_t numerator;
    if (shift >= 0) {
        if (magnitude > (UINT64_MAX >> shift)) return value < 0 ? INT8_MIN : INT8_MAX;
        numerator = magnitude << shift;
    } else {
        numerator = magnitude >> -shift;
    }
    uint64_t rounded = div_alt(numerator, significand, mode);
    if (value < 0) return rounded >= 128u ? INT8_MIN : (int8_t)-(int32_t)rounded;
    return rounded >= 127u ? INT8_MAX : (int8_t)rounded;
}

int main(int argc, char **argv) {
    long n = argc > 1 ? strtol(argv[1], 0, 0) : 1000000;
    long scale_half = 0, scale_trunc = 0, req_half = 0, req_trunc = 0, bf_trunc = 0, bf_half = 0;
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
        if ((r32() & 31) == 0) sb = 0x47800000u;
        float scale = bitsf(sb);
        int16_t ref; course_int32_scale_to_q5_11(value, scale, &ref);
        if (alt_scale(value, scale, 0) != ref) ++scale_half;
        if (alt_scale(value, scale, 1) != ref) ++scale_trunc;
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
        if ((r32() & 31) == 0) sb = 0x47800000u;
        float scale = bitsf(sb);
        int64_t v = neg ? -(int64_t)mag : (int64_t)mag;
        int8_t ref; course_q22_requantize_int8(v, scale, &ref);
        if (alt_requant(v, scale, 0) != ref) ++req_half;
        if (alt_requant(v, scale, 1) != ref) ++req_trunc;
    }
    for (long i = 0; i < n; ++i) {
        uint32_t bits = r32();
        /* skip NaN/Inf patterns for meaningful finite-value comparison */
        if (((bits >> 23) & 0xffu) == 0xffu) { --i; continue; }
        float f = bitsf(bits);
        uint16_t ref = course_bf16_rne_bits(f);
        uint32_t upper = bits >> 16;
        uint32_t lower = bits & 0xffffu;
        uint16_t trunc = (uint16_t)upper;
        uint16_t half_up = (uint16_t)(upper + (lower >= 0x8000u ? 1u : 0u));
        if (trunc != ref) ++bf_trunc;
        if (half_up != ref) ++bf_half;
    }
    printf("n=%ld\n", n);
    printf("scale_q5_11 half_up_mismatch=%ld rate=%.6f trunc_mismatch=%ld rate=%.6f\n",
           scale_half, (double)scale_half / n, scale_trunc, (double)scale_trunc / n);
    printf("requant_q22 half_up_mismatch=%ld rate=%.6f trunc_mismatch=%ld rate=%.6f\n",
           req_half, (double)req_half / n, req_trunc, (double)req_trunc / n);
    printf("bf16 half_up_mismatch=%ld rate=%.6f trunc_mismatch=%ld rate=%.6f\n",
           bf_half, (double)bf_half / n, bf_trunc, (double)bf_trunc / n);
    return 0;
}
