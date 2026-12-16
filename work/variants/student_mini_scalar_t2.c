#define P3_ABLATE_T2
// SPDX-License-Identifier: Apache-2.0
// Conservative B0 with a bit-exact P3 fixed-point fast path.
#include "include/student_mini_scalar.h"
#include "include/operator_scalar.h"
#include <string.h>

/* Declaration for the shared-LUT helper implemented in operator_scalar.c. */
extern int16_t course_p3_silu_q11(int16_t value_q5_11);

static uint32_t word(const uint8_t *p, unsigned i) {
    p+=4*i;
    return (uint32_t)p[0]|((uint32_t)p[1]<<8)|((uint32_t)p[2]<<16)|((uint32_t)p[3]<<24);
}
static float real(const uint8_t *p,unsigned i) {
    union {uint32_t u;float f;} v={.u=word(p,i)};
    return v.f;
}
static int valid_scale(float f) { return f>=0x1p-16f && f<=0x1p16f; }
static int64_t rne(int64_t n,int64_t d) {
    uint64_t m=n<0 ? (uint64_t)(-(n+1))+1u : (uint64_t)n;
    uint64_t q=m/(uint64_t)d,r=m%(uint64_t)d;
    if (r*2u>(uint64_t)d || (r*2u==(uint64_t)d && (q&1u))) ++q;
    return n<0 ? -(int64_t)q : (int64_t)q;
}
typedef struct {int32_t max,sum;int64_t value[8];unsigned valid;} state;
static void update(state *s,int32_t score,const int8_t *v) {
    if (!s->valid) {
        s->valid=1;s->max=score;s->sum=32768;
        for(unsigned j=0;j<8;++j)s->value[j]=(int32_t)v[j]*32768;
        return;
    }
    int32_t m=s->max>score?s->max:score;
    int32_t a=course_exp_neg_q15(s->max-m),b=course_exp_neg_q15(score-m);
    s->sum=(int32_t)rne((int64_t)s->sum*a,32768)+b;
    for(unsigned j=0;j<8;++j)s->value[j]=rne(s->value[j]*a,32768)+(int32_t)v[j]*b;
    s->max=m;
}
static void merge(state *a,const state *b) {
    if(!b->valid)return;
    if(!a->valid){*a=*b;return;}
    int32_t m=a->max>b->max?a->max:b->max;
    int32_t x=course_exp_neg_q15(a->max-m),y=course_exp_neg_q15(b->max-m);
    a->sum=(int32_t)(rne((int64_t)a->sum*x,32768)+rne((int64_t)b->sum*y,32768));
    for(unsigned j=0;j<8;++j)a->value[j]=rne(a->value[j]*x,32768)+rne(b->value[j]*y,32768);
    a->max=m;
}
static int32_t dot(const int8_t *a,const int8_t *b,unsigned n) {
    int32_t sum=0;
    for(unsigned j=0;j<n;++j)sum+=(int32_t)a[j]*b[j];
    return sum;
}

/* ------------------------------------------------------------------------- */
/* P3 fast path.  All inputs are already range-validated by the common        */
/* descriptor checks below.  Every helper is bit-exact with the original      */
/* operator_scalar.c / platform_numeric_runtime.h arithmetic on the frozen    */
/* P3 domain: INT8 x INT8 dot in INT32, Q5.11 scaling with RNE, Q22->INT8    */
/* requantization with RNE and saturation, and BF16-RNE output.               */

#define P3_ALWAYS_INLINE static inline __attribute__((always_inline))
P3_ALWAYS_INLINE uint32_t p3_load32(const uint8_t *p, unsigned offset) {
    uint32_t value;
    __builtin_memcpy(&value, p + offset, 4);
    return value;
}
P3_ALWAYS_INLINE float p3_as_float(uint32_t bits) {
    union { uint32_t u; float f; } value;
    value.u = bits;
    return value.f;
}
P3_ALWAYS_INLINE uint32_t p3_as_bits(float f) {
    union { uint32_t u; float f; } value;
    value.f = f;
    return value.u;
}
P3_ALWAYS_INLINE int32_t p3_dot16(const int8_t *a, const int8_t *b) {
    return (int32_t)a[0]  * (int32_t)b[0]  + (int32_t)a[1]  * (int32_t)b[1]
         + (int32_t)a[2]  * (int32_t)b[2]  + (int32_t)a[3]  * (int32_t)b[3]
         + (int32_t)a[4]  * (int32_t)b[4]  + (int32_t)a[5]  * (int32_t)b[5]
         + (int32_t)a[6]  * (int32_t)b[6]  + (int32_t)a[7]  * (int32_t)b[7]
         + (int32_t)a[8]  * (int32_t)b[8]  + (int32_t)a[9]  * (int32_t)b[9]
         + (int32_t)a[10] * (int32_t)b[10] + (int32_t)a[11] * (int32_t)b[11]
         + (int32_t)a[12] * (int32_t)b[12] + (int32_t)a[13] * (int32_t)b[13]
         + (int32_t)a[14] * (int32_t)b[14] + (int32_t)a[15] * (int32_t)b[15];
}
/* Exact course_int32_scale_to_q5_11 for a valid finite positive scale in
   [2^-16, 2^16].  The power-of-two denominator is applied with shifts and a
   RNE increment; no 64-bit division helper is referenced. */
P3_ALWAYS_INLINE int16_t p3_scale_q5_11(int32_t value, uint32_t scale_bits) {
    uint32_t exponent = (scale_bits >> 23) & 0xffu;
    uint32_t significand = 0x800000u | (scale_bits & 0x7fffffu);
    uint32_t raw = (uint32_t)value;
    uint32_t sign_mask = 0u - (raw >> 31);
    uint32_t magnitude = (raw ^ sign_mask) - sign_mask;
    /* P3 gate/up dot is bounded by 16*128*127 < 2^19, so the 19x24-bit
       product fits in 43 bits.  Keep its two 32-bit limbs explicitly: variable
       64-bit shifts below would otherwise call libgcc __ashldi3/__lshrdi3. */
    uint64_t product = (uint64_t)magnitude * significand;
    uint32_t lo = (uint32_t)product;
    uint32_t hi = (uint32_t)(product >> 32);
    int shift = (int)exponent - 139;
    uint32_t scaled;
    if (shift >= 0) {
        uint32_t threshold = 32768u >> (unsigned)shift;
        if (hi || lo >= threshold) scaled = 32768u;
        else scaled = lo << (unsigned)shift;
    } else {
        unsigned right = (unsigned)(-shift);
        uint32_t high_quotient = hi >> right;
        uint32_t quotient = (lo >> right) | (hi << (32u - right));
        if (high_quotient || quotient >= 32768u) {
            scaled = 32768u;
        } else {
            uint32_t remainder = lo & ((1u << right) - 1u);
            uint32_t half = 1u << (right - 1u);
            if (remainder > half || (remainder == half && (quotient & 1u))) ++quotient;
            scaled = quotient >= 32768u ? 32768u : quotient;
        }
    }
    if (raw >> 31) return (int16_t)(scaled >= 32768u ? -32768 : -(int32_t)scaled);
    return (int16_t)(scaled >= 32767u ? 32767 : (int32_t)scaled);
}
/* Exact course_q22_requantize_int8 for |value| <= 2^30 and a valid scale.
   Saturation is tested before materialising the shifted numerator; whenever
   rounding is needed the numerator is provably below 2^31, so one RV32
   divu/remainder pair replaces the 64-bit library division. */
P3_ALWAYS_INLINE int8_t p3_requant_i8(uint32_t magnitude, unsigned negative,
                                      uint32_t scale_bits) {
    uint32_t exponent = (scale_bits >> 23) & 0xffu;
    uint32_t significand = 0x800000u | (scale_bits & 0x7fffffu);
    int shift = 128 - (int)exponent;
    uint32_t threshold = significand * (negative ? 128u : 127u);
    uint32_t numerator;
    if (shift >= 0) {
        uint32_t round_up = (1u << (unsigned)shift) - 1u;
        uint32_t ceiling = (threshold + round_up) >> (unsigned)shift;
        if (magnitude >= ceiling) return negative ? (int8_t)-128 : (int8_t)127;
        numerator = magnitude << (unsigned)shift;
    } else {
        numerator = magnitude >> (unsigned)(-shift);
        if (numerator >= threshold) return negative ? (int8_t)-128 : (int8_t)127;
    }
    uint32_t quotient = numerator / significand;
    uint32_t remainder = numerator - quotient * significand;
    uint32_t twice = remainder << 1;
    if (twice > significand || (twice == significand && (quotient & 1u))) ++quotient;
    if (negative) return quotient >= 128u ? (int8_t)-128 : (int8_t)-(int32_t)quotient;
    return quotient >= 127u ? (int8_t)127 : (int8_t)quotient;
}
P3_ALWAYS_INLINE uint16_t p3_bf16_rne(float value) {
    uint32_t bits = p3_as_bits(value);
    uint32_t upper = bits >> 16;
    uint32_t lower = bits & 0xffffu;
    if (lower > 0x8000u || (lower == 0x8000u && (upper & 1u))) ++upper;
    return (uint16_t)upper;
}

void student_mini_execute(const uint8_t *p,student_mini_result *r) {
    memset(r,0,sizeof(*r));
    unsigned op=word(p,1),rows=word(p,4),n=word(p,5),k=word(p,6),splits=word(p,7);
    const int8_t *x=(const int8_t *)(p+128),*keys=x+32,*v=keys+96,*iq=v+64,*ik=iq+16;
    const int8_t *gate=ik+64,*up=gate+512,*down=up+512;
    if(word(p,0)!=0x31494e4d || op<1 || op>3){r->status=1;return;}
    if(op<3) {
        if(!rows || rows>2 || !n || n>8){r->status=2;return;}
        if((word(p,10)!=1 && word(p,10)!=4) || (op==1 && (!k || k>4)) ||
           (op==2 && splits!=1 && splits!=2 && splits!=4)){r->status=1;return;}
        if(op==2 && splits>n){r->status=2;return;}
        if(!valid_scale(real(p,21)) || !valid_scale(real(p,22))){r->status=4;return;}
    } else {
        if(!rows || rows>2 || word(p,8)!=16 || word(p,9)!=16){r->status=1;return;}
        for(unsigned i=0;i<rows;++i)if(word(p,14+i)>=2){r->status=1;return;}
        for(unsigned i=16;i<=20;++i)if(!valid_scale(real(p,i))){r->status=4;return;}
    }
    // Bus-fault injection belongs to the target adapter, never to this kernel.
    // 6 means unavailable witness, deliberately NOT the golden BUS_ERROR (5).
    if(word(p,12)&1u){r->status=6;return;}
    if(op<3) {
        for(unsigned row=0;row<rows;++row) {
            unsigned visible=word(p,11)?n-rows+row+1:n;
            unsigned ids[8];int32_t scores[8];
            for(unsigned i=0;i<visible;++i){ids[i]=i;scores[i]=dot(iq+row*8,ik+i*8,8);}
            unsigned count=visible;
            if(op==1) {
                for(unsigned i=0;i<visible;++i)for(unsigned j=i+1;j<visible;++j)
                    if(scores[ids[j]]>scores[ids[i]] || (scores[ids[j]]==scores[ids[i]] && ids[j]<ids[i])) {
                        unsigned t=ids[i];ids[i]=ids[j];ids[j]=t;
                    }
                if(count>k)count=k;
                for(unsigned i=0;i<count;++i)r->selected[r->selected_count++]=(uint8_t)ids[i];
            }
            state total={0};
            unsigned chunk=op==1?count:(count+splits-1)/splits;
            for(unsigned start=0;start<count;start+=chunk) {
                state partial={0};
                for(unsigned i=start;i<start+chunk && i<count;++i) {
                    unsigned token=ids[i];int16_t score;
                    course_int32_scale_to_q5_11(dot(x+row*12,keys+token*12,12),real(p,21),&score);
                    update(&partial,score,v+token*8);
                }
                merge(&total,&partial);
            }
            for(unsigned j=0;j<8;++j) {
                int64_t q=rne(total.value[j]*65536,total.sum);
                // Weighted average of INT8 values is in [-128,127]; its Q16
                // quotient fits INT32. Avoid an unavailable RV32 int64->float
                // helper without changing either rounding boundary.
                float scaled=((float)(int32_t)q/65536.0f)*real(p,22);
                r->output[r->count++]=course_bf16_rne_bits(scaled);
            }
        }
    } else {
        /* Loop-invariant scale products: the original kernel recomputed
           real(p,16)*real(p,17), real(p,16)*real(p,18) and word(p,19) inside
           the 16-iteration row loop through opaque calls.  IEEE-754 single
           precision results are deterministic, so one precomputation is
           bit-identical while removing 32 soft-float calls and 96 byte-wise
           word() calls per row. */
        uint32_t scale_a_bits = p3_load32(p, 16u * 4u);
        uint32_t gate_scale_bits = p3_load32(p, 17u * 4u);
        uint32_t up_scale_bits = p3_load32(p, 18u * 4u);
        uint32_t intermediate_scale_bits = p3_load32(p, 19u * 4u);
        uint32_t down_scale_bits = p3_load32(p, 20u * 4u);
        float scale_a = p3_as_float(scale_a_bits);
#ifndef P3_ABLATE_T1
        float gate_scale_product = scale_a * p3_as_float(gate_scale_bits);
        float up_scale_product = scale_a * p3_as_float(up_scale_bits);
        uint32_t gate_scale_q5_11_bits = p3_as_bits(gate_scale_product);
        uint32_t up_scale_q5_11_bits = p3_as_bits(up_scale_product);
#endif
        float intermediate_scale = p3_as_float(intermediate_scale_bits);
#ifndef P3_ABLATE_T1
        float down_scale_product = intermediate_scale * p3_as_float(down_scale_bits);
#endif

        for(unsigned row=0;row<rows;++row) {
            uint32_t expert = p3_load32(p, (14u + row) * 4u);
            const int8_t *row_x = x + row * 16;
            const int8_t *expert_gate = gate + expert * 256u;
            const int8_t *expert_up = up + expert * 256u;
            const int8_t *expert_down = down + expert * 256u;
            int8_t intermediate[16];
            for(unsigned j=0;j<16;++j) {
#ifdef P3_ABLATE_T1
                int32_t gate_acc = dot(row_x, expert_gate + j * 16u, 16);
                int32_t up_acc = dot(row_x, expert_up + j * 16u, 16);
                uint32_t use_gate_bits = p3_as_bits(real(p, 16) * real(p, 17));
                uint32_t use_up_bits = p3_as_bits(real(p, 16) * real(p, 18));
#else
                int32_t gate_acc = p3_dot16(row_x, expert_gate + j * 16u);
                int32_t up_acc = p3_dot16(row_x, expert_up + j * 16u);
                uint32_t use_gate_bits = gate_scale_q5_11_bits;
                uint32_t use_up_bits = up_scale_q5_11_bits;
#endif
#ifdef P3_ABLATE_T2
                int16_t g, u;
                course_int32_scale_to_q5_11(gate_acc, p3_as_float(use_gate_bits), &g);
                course_int32_scale_to_q5_11(up_acc, p3_as_float(use_up_bits), &u);
                int8_t quantized;
                course_q22_requantize_int8((int64_t)course_silu_q11(g) * u,
                    p3_as_float(intermediate_scale_bits), &quantized);
                intermediate[j] = quantized;
#else
                int16_t g = p3_scale_q5_11(gate_acc, use_gate_bits);
                int16_t u = p3_scale_q5_11(up_acc, use_up_bits);
                int32_t product = (int32_t)course_p3_silu_q11(g) * (int32_t)u;
                uint32_t raw = (uint32_t)product;
                uint32_t sign_mask = 0u - (raw >> 31);
                uint32_t magnitude = (raw ^ sign_mask) - sign_mask;
                intermediate[j] = p3_requant_i8(magnitude, raw >> 31,
                                                intermediate_scale_bits);
#endif
            }
            uint32_t route_bits = p3_load32(p, (23u + row) * 4u);
            if ((route_bits & 0x7fffffffu) == 0u) {
                for(unsigned j=0;j<16;++j) r->output[r->count++] = 0;
            } else {
                float route = p3_as_float(route_bits);
#ifdef P3_ABLATE_T1
                float output_scale = (real(p, 19) * real(p, 20)) * route;
#else
                float output_scale = down_scale_product * route;
#endif
                uint32_t output_scale_bits = p3_as_bits(output_scale);
                float output_scale_value = p3_as_float(output_scale_bits);
                for(unsigned j=0;j<16;++j) {
#ifdef P3_ABLATE_T1
                    int32_t acc = dot(intermediate, expert_down + j * 16u, 16);
#else
                    int32_t acc = p3_dot16(intermediate, expert_down + j * 16u);
#endif
                    float scaled = (float)acc * output_scale_value;
#ifdef P3_ABLATE_T2
                    r->output[r->count++] = course_bf16_rne_bits(scaled);
#else
                    r->output[r->count++] = p3_bf16_rne(scaled);
#endif
                }
            }
        }
    }
    if(word(p,25)==1)r->primitive=(int32_t)rne((int32_t)word(p,26),word(p,27));
    if(word(p,25)==2){int32_t z=(int32_t)word(p,28);r->primitive=z<-128?-128:z>127?127:z;}
}
