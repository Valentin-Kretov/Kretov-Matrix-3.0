#pragma once
#include "bpe.hpp"
#include "pleroma_simd.hpp"
using Vec=array<float,D>;
using Scores=array<float,V>;
using Sig=array<uint64_t,8>;
using Hit=pair<int,int>;
inline int distance512(const Sig& a,const Sig& b){return simd::distance(a.data(),b.data());}
struct alignas(64) Bits{
    uint64_t nz[16]{},neg[16]{};
    void set(int j,int v){
        uint64_t b=1ull<<(j%64);
        if(v)nz[j/64]|=b;
        if(v<0)neg[j/64]|=b;
    }
    int dot(const Bits& w)const{
        int sum=0;
        uint64_t active[8],opposite[8],zero[8]{};
        for(int i:{0,8}){
            for(int j=0;j<8;j++){
                active[j]=nz[i+j]&w.nz[i+j];
                opposite[j]=active[j]&(neg[i+j]^w.neg[i+j]);
            }
            sum+=simd::distance(active,zero)-2*simd::distance(opposite,zero);
        }
        return sum;
    }
};
