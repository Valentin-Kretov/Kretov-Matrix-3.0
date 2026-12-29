#pragma once
#include <array>
#include <bit>
#include <cstdint>
#include <cstring>
#if defined(PL_NEON_EMU)
#include "neon_test.hpp"
#define PL_ARM 1
#elif !defined(PL_SCALAR) && defined(__ARM_NEON) && (defined(__aarch64__) || defined(__arm64__))
#include <arm_neon.h>
#define PL_ARM 1
#elif !defined(PL_SCALAR) && defined(__AVX512VPOPCNTDQ__) && defined(__AVX512F__)
#include <immintrin.h>
#define PL_512 1
#elif !defined(PL_SCALAR) && defined(__AVX2__)
#include <immintrin.h>
#define PL_256 1
#endif

namespace simd {
#if PL_512
constexpr auto name="AVX-512";
#elif PL_256
constexpr auto name="AVX2";
#elif defined(PL_NEON_EMU)
constexpr auto name="NEON-emulated";
#elif PL_ARM
constexpr auto name="ARM NEON";
#else
constexpr auto name="Scalar";
#endif
inline int distance(const uint64_t* a,const uint64_t* b){
#if PL_512
    auto v=_mm512_popcnt_epi64(_mm512_xor_si512(_mm512_loadu_si512(a),_mm512_loadu_si512(b)));
    alignas(64) uint64_t u[8];_mm512_store_si512(u,v);
    int s=0;for(auto x:u)s+=int(x);return s;
#elif PL_256
    auto lut=_mm256_broadcastsi128_si256(_mm_setr_epi8(0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4));
    auto lo=_mm256_set1_epi8(15),cnt=_mm256_setzero_si256();
    for(int i:{0,4}){
        auto x=_mm256_xor_si256(_mm256_loadu_si256((const __m256i*)(a+i)),_mm256_loadu_si256((const __m256i*)(b+i)));
        auto l=_mm256_shuffle_epi8(lut,_mm256_and_si256(x,lo));
        auto h=_mm256_shuffle_epi8(lut,_mm256_and_si256(_mm256_srli_epi16(x,4),lo));
        cnt=_mm256_add_epi8(cnt,_mm256_add_epi8(l,h));
    }
    alignas(32) uint64_t u[4];
    _mm256_store_si256((__m256i*)u,_mm256_sad_epu8(cnt,_mm256_setzero_si256()));
    return int(u[0]+u[1]+u[2]+u[3]);
#elif PL_ARM
    int s=0;
    for(int i=0;i<8;i+=2){
        auto x=veorq_u8(vld1q_u8((const uint8_t*)(a+i)),vld1q_u8((const uint8_t*)(b+i)));
        s+=vaddlvq_u8(vcntq_u8(x));
    }
    return s;
#else
    int s=0;for(int i=0;i<8;i++)s+=std::popcount(a[i]^b[i]);return s;
#endif
}
inline int find6(const uint16_t* labels,unsigned used,uint16_t value){
#if PL_256 || PL_512
    __m128i block{};
    std::memcpy(&block,labels,12);
    unsigned bits=_mm_movemask_epi8(_mm_cmpeq_epi16(block,_mm_set1_epi16(short(value))));
    return int(std::countr_zero(bits&((1u<<(2*used))-1)))/2;
#else
    for(unsigned i=0;i<used;i++)if(labels[i]==value)return i;
    return 16;
#endif
}
inline int least6(const uint16_t* counts){
#if PL_256 || PL_512
    auto v=_mm_set1_epi16(-1);
    std::memcpy(&v,counts,12);
    return _mm_extract_epi16(_mm_minpos_epu16(v),1);
#else
    int j=0;for(int i=1;i<6;i++)if(counts[i]<counts[j])j=i;
    return j;
#endif
}
}
