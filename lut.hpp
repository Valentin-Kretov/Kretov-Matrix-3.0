#pragma once
#include "pleroma_simd.hpp"
namespace lut {
constexpr auto decode=[]{
    std::array<std::array<uint8_t,5>,243> a{};
    for(int i=0;i<243;i++){int v=i;for(auto& t:a[i]){t=v%3;v/=3;}}
    return a;
}();
constexpr int stride=192;
using Row=std::array<uint8_t,stride>;
using Input=std::array<uint8_t,4*stride>;
inline void put(Row& a,int j,unsigned t){a[j>>2]|=t<<((j&3)<<1);}
inline void arrange(Input& a,int j,uint8_t v){a[(j&3)*stride+(j>>2)]=v;}
template<int sign>constexpr auto masks(){
    std::array<std::array<uint8_t,64>,2> z{};
    for(int i=0;i<64;i++)for(int k=0;k<2;k++)
        z[k][i]=((i>>(2*k))&3)==sign?255:0;
    return z;
}
inline constexpr auto pos=masks<2>(),neg=masks<0>();
// Unsigned activations. LUT outputs two masks, then a difference of byte sums.
inline int dot(const Input& u,const Row& w){
#if PL_512 && defined(__AVX512VBMI__)
    auto acc=_mm512_setzero_si512();
    for(int j=0;j<stride;j+=64){
        auto x=_mm512_loadu_si512(w.data()+j);
        for(int k=0;k<4;k++){
            auto key=k<2?x:_mm512_srli_epi16(x,4);
            auto v=_mm512_loadu_si512(u.data()+k*stride+j);
            auto p=_mm512_permutexvar_epi8(key,_mm512_loadu_si512(pos[k&1].data()));
            auto n=_mm512_permutexvar_epi8(key,_mm512_loadu_si512(neg[k&1].data()));
            auto a=_mm512_sad_epu8(_mm512_and_si512(v,p),_mm512_setzero_si512());
            auto b=_mm512_sad_epu8(_mm512_and_si512(v,n),_mm512_setzero_si512());
            acc=_mm512_add_epi64(acc,_mm512_sub_epi64(a,b));
        }
    }
    alignas(64) int64_t tmp[8];_mm512_store_si512(tmp,acc);
    int s=0;for(auto i:tmp)s+=int(i);return s;
#elif PL_256 || (PL_512 && defined(__AVX2__))
    auto acc=_mm256_setzero_si256();
    for(int j=0;j<160;j+=32){
        auto x=_mm256_loadu_si256((const __m256i*)(w.data()+j));
        for(int k=0;k<4;k++){
            auto key=_mm256_and_si256(k<2?x:_mm256_srli_epi16(x,4),_mm256_set1_epi8(15));
            auto v=_mm256_loadu_si256((const __m256i*)(u.data()+k*stride+j));
            auto p=_mm256_shuffle_epi8(_mm256_loadu_si256((const __m256i*)pos[k&1].data()),key);
            auto n=_mm256_shuffle_epi8(_mm256_loadu_si256((const __m256i*)neg[k&1].data()),key);
            auto a=_mm256_sad_epu8(_mm256_and_si256(v,p),_mm256_setzero_si256());
            auto b=_mm256_sad_epu8(_mm256_and_si256(v,n),_mm256_setzero_si256());
            acc=_mm256_add_epi64(acc,_mm256_sub_epi64(a,b));
        }
    }
    alignas(32) int64_t tmp[4];_mm256_store_si256((__m256i*)tmp,acc);
    int s=0;for(auto i:tmp)s+=int(i);return s;
#elif PL_ARM
    int s=0;
    for(int j=0;j<160;j+=16){
        auto x=vld1q_u8(w.data()+j);
        for(int k=0;k<4;k++){
            auto key=vandq_u8(k<2?x:vshrq_n_u8(x,4),vdupq_n_u8(15));
            auto v=vld1q_u8(u.data()+k*stride+j);
            s+=vaddlvq_u8(vandq_u8(v,vqtbl1q_u8(vld1q_u8(pos[k&1].data()),key)));
            s-=vaddlvq_u8(vandq_u8(v,vqtbl1q_u8(vld1q_u8(neg[k&1].data()),key)));
        }
    }
    return s;
#else
    int s=0;
    for(int j=0;j<160;j++)for(int k=0;k<4;k++){
        int t=(w[j]>>(2*k))&3,v=u[k*stride+j];s+=(t==2?v:t==0?-v:0);
    }
    return s;
#endif
}
}
