#pragma once
// Lane semantics only. This is not a native instruction timing emulator.
using U8=std::array<uint8_t,16>;
inline U8 vld1q_u8(const uint8_t* p){U8 a;std::memcpy(a.data(),p,16);return a;}
inline U8 vdupq_n_u8(uint8_t x){U8 a;a.fill(x);return a;}
inline U8 vcntq_u8(U8 a){for(auto& x:a)x=std::popcount(x);return a;}
inline int vaddlvq_u8(U8 a){int s=0;for(auto x:a)s+=x;return s;}
inline U8 vqtbl1q_u8(U8 a,U8 b){for(auto& x:b)x=x<16?a[x]:0;return b;}
inline U8 vandq_u8(U8 a,U8 b){for(int i=0;i<16;i++)a[i]&=b[i];return a;}
inline U8 veorq_u8(U8 a,U8 b){for(int i=0;i<16;i++)a[i]^=b[i];return a;}
inline U8 vmulq_u8(U8 a,U8 b){for(int i=0;i<16;i++)a[i]*=b[i];return a;}
inline U8 vshrq_n_u8(U8 a,int n){for(auto& x:a)x>>=n;return a;}
