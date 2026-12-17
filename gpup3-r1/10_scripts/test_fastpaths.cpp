#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <cmath>
#include <limits>
#include <random>
#include <vector>

static uint32_t fb(float v){ union{float f;uint32_t u;} x={v}; return x.u; }
static uint64_t mag64(int64_t v){ uint64_t raw=(uint64_t)v; uint64_t m=0- (raw>>63); return (raw^m)-m; }
static uint64_t rne64(uint64_t num,uint64_t den){
    if(!den) return 0;
    uint64_t q,r;
    if(!(den&(den-1))){ unsigned s=0; for(uint64_t p=den;p>1;p>>=1)++s; q=num>>s; r=num&(den-1); }
    else { q=num/den; r=num%den; }
    uint64_t twice=r*2u;
    if(twice>den || (twice==den && (q&1u))) ++q;
    return q;
}
static uint64_t rne_pow2(uint64_t num,unsigned s){
    if(s==0) return num;
    uint64_t q=num>>s;
    uint64_t mask=(UINT64_C(1)<<s)-1u;
    uint64_t r=num&mask;
    uint64_t half=UINT64_C(1)<<(s-1);
    if(r>half || (r==half && (q&1u))) ++q;
    return q;
}
static int orig_q511(int32_t value,float scale,int16_t*out){
    if(!out) return -1;
    uint32_t bits=fb(scale);
    if((bits&0x7f800000u)==0x7f800000u || !(bits&0x7fffffffu) || scale<0x1p-16f || scale>0x1p16f) return -2;
    int exp=(int)((bits>>23)&0xffu);
    uint64_t sig=UINT64_C(0x800000)|(bits&0x7fffffu);
    uint64_t m=mag64((int64_t)value);
    uint64_t prod=m*sig;
    int sh=exp-139;
    uint64_t scaled= sh>=0 ? prod<<sh : rne64(prod,UINT64_C(1)<<-sh);
    if(value<0) *out= scaled>=32768u?INT16_MIN:(int16_t)-(int32_t)scaled;
    else *out= scaled>=32767u?INT16_MAX:(int16_t)scaled;
    return 0;
}
static int fast_q511(int32_t value,float scale,int16_t*out){
    if(!out) return -1;
    uint32_t bits=fb(scale);
    if((bits&0x7f800000u)==0x7f800000u || !(bits&0x7fffffffu) || scale<0x1p-16f || scale>0x1p16f) return -2;
    int exp=(int)((bits>>23)&0xffu);
    uint64_t sig=UINT64_C(0x800000)|(bits&0x7fffffu);
    uint64_t m=mag64((int64_t)value);
    uint64_t scaled;
    if(sig==UINT64_C(0x800000)){
        int sh=exp-116;
        if(sh>=0) scaled=m<<sh;
        else scaled=rne_pow2(m,(unsigned)(-sh));
    } else {
        uint64_t prod=m*sig; int sh=exp-139;
        scaled= sh>=0 ? prod<<sh : rne64(prod,UINT64_C(1)<<-sh);
    }
    if(value<0) *out= scaled>=32768u?INT16_MIN:(int16_t)-(int32_t)scaled;
    else *out= scaled>=32767u?INT16_MAX:(int16_t)scaled;
    return 0;
}
static int orig_rq8(int64_t value,float scale,int8_t*out){
    if(!out) return -1;
    uint32_t bits=fb(scale);
    if((bits&0x7f800000u)==0x7f800000u || !(bits&0x7fffffffu) || scale<0x1p-16f || scale>0x1p16f) return -2;
    if(value< -INT64_C(140737488355328) || value>INT64_C(140737488355327)) return -3;
    int exp=(int)((bits>>23)&0xffu);
    uint64_t sig=UINT64_C(0x800000)|(bits&0x7fffffu);
    uint64_t m=mag64(value);
    int sh=128-exp;
    uint64_t num;
    if(sh>=0){ if(m>(UINT64_MAX>>sh)){*out=value<0?INT8_MIN:INT8_MAX;return 0;} num=m<<sh; }
    else num=m>>-sh;
    uint64_t rounded=rne64(num,sig);
    if(value<0) *out= rounded>=128u?INT8_MIN:(int8_t)-(int32_t)rounded;
    else *out= rounded>=127u?INT8_MAX:(int8_t)rounded;
    return 0;
}
static int fast_rq8(int64_t value,float scale,int8_t*out){
    if(!out) return -1;
    uint32_t bits=fb(scale);
    if((bits&0x7f800000u)==0x7f800000u || !(bits&0x7fffffffu) || scale<0x1p-16f || scale>0x1p16f) return -2;
    if(value< -INT64_C(140737488355328) || value>INT64_C(140737488355327)) return -3;
    int exp=(int)((bits>>23)&0xffu);
    uint64_t sig=UINT64_C(0x800000)|(bits&0x7fffffu);
    uint64_t m=mag64(value);
    int sh=128-exp;
    uint64_t rounded;
    if(sig==UINT64_C(0x800000)){
        if(sh>=0){ if(m>(UINT64_MAX>>sh)){*out=value<0?INT8_MIN:INT8_MAX;return 0;} rounded=rne_pow2(m<<sh,23); }
        else rounded=rne_pow2(m>>(-sh),23);
    } else {
        uint64_t num;
        if(sh>=0){ if(m>(UINT64_MAX>>sh)){*out=value<0?INT8_MIN:INT8_MAX;return 0;} num=m<<sh; }
        else num=m>>-sh;
        rounded=rne64(num,sig);
    }
    if(value<0) *out= rounded>=128u?INT8_MIN:(int8_t)-(int32_t)rounded;
    else *out= rounded>=127u?INT8_MAX:(int8_t)rounded;
    return 0;
}
int main(){
    std::mt19937_64 rng(12345);
    // Scales: every valid FP32 power of two 2^-16..2^16, boundaries, random normal values, invalid values.
    std::vector<float> scales;
    for(int e=-16;e<=16;e++) scales.push_back(std::ldexp(1.0f,e));
    scales.push_back(0.0f); scales.push_back(-1.0f); scales.push_back(std::numeric_limits<float>::infinity()); scales.push_back(-std::numeric_limits<float>::infinity()); scales.push_back(std::numeric_limits<float>::quiet_NaN());
    for(int i=0;i<200;i++){ uint32_t u=rng() & 0x7fffffff; float f; memcpy(&f,&u,4); if(std::isfinite(f)) scales.push_back(f); }
    long long checks=0, bad=0;
    for(float s: scales){
        int32_t vals[]={0,1,-1,INT32_MAX,INT32_MIN,32767,32768,-32768,1<<28,-(1<<28),123456789,-123456789};
        for(int32_t v: vals) for(int k=0;k<2000;k++){
            int32_t x = (k<12)?v:(int32_t)(rng() & 0xffffffffu);
            int16_t a=0,b=0; int ra=orig_q511(x,s,&a), rb=fast_q511(x,s,&b);
            if(ra!=rb || (ra==0 && a!=b)){ if(bad<10) printf("Q511 mismatch x=%d s=%g orig=%d/%d fast=%d/%d\n",x,s,ra,a,rb,b); bad++; }
            checks++;
        }
    }
    // Q22 range +/- 2^47
    const int64_t LIM=INT64_C(140737488355328);
    for(float s: scales){
        int64_t vals[]={0,1,-1,LIM-1,-LIM,LIM,-LIM+1,INT64_C(1)<<22,-(INT64_C(1)<<22),12345678901234LL,-12345678901234LL};
        for(int64_t v: vals) for(int k=0;k<2000;k++){
            int64_t x=(k<11)?v:(int64_t)(rng()% (uint64_t)(2*LIM))-LIM;
            int8_t a=0,b=0; int ra=orig_rq8(x,s,&a), rb=fast_rq8(x,s,&b);
            if(ra!=rb || (ra==0 && a!=b)){ if(bad<20) printf("RQ8 mismatch x=%lld s=%g orig=%d/%d fast=%d/%d\n",(long long)x,s,ra,a,rb,b); bad++; }
            checks++;
        }
    }
    // Exhaustive-ish int16 x int16 products (P3 uses silu*up, both int16), all scales powers of two.
    for(int e=-16;e<=16;e++){ float s=std::ldexp(1.0f,e);
        for(int i=0;i<200000;i++){ int32_t a=(int16_t)rng(), b=(int16_t)rng(); int64_t x=(int64_t)a*b;
            int8_t o=0,f=0; int ro=orig_rq8(x,s,&o), rf=fast_rq8(x,s,&f);
            if(ro!=rf||(ro==0&&o!=f)){ if(bad<30) printf("RQ8 prod mismatch %d*%d x=%lld s=%g %d/%d %d/%d\n",a,b,(long long)x,s,ro,o,rf,f); bad++; }
            checks++;
        }
    }
    printf("checks=%lld bad=%lld\n",checks,bad);
    return bad?1:0;
}
