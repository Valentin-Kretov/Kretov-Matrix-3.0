#pragma once
#include "base.hpp"
#include "lut.hpp"
constexpr int EOS=V+8,BOS=EOS+1,NLEX=BOS+8;
using Hidden=array<float,24>;
struct Stack{
    struct alignas(32) Matrix{float a[8][8];};
    vector<Hidden> drive=vector<Hidden>(NLEX),head=vector<Hidden>(V);
    Matrix weight[3]{};
    void load_stack(ifstream& f){
        auto read=[&](void* p,size_t n){if(!f.read((char*)p,n))throw runtime_error("truncated stack");};
        uint8_t size;read(&size,1);array<float,256> values{};read(values.data(),size*4);
        for(auto& row:drive)for(float& v:row){uint8_t code;read(&code,1);if(code>=size)throw runtime_error("invalid drive");v=values[code];}
        auto load=[&](int n,int d,auto put){
            vector<unsigned char> packed((n*d+4)/5);
            vector<float> scale(n);
            read(packed.data(),packed.size());read(scale.data(),4*n);
            for(int i=0;i<n;i++)for(int j=0;j<d;j++){
                int k=i*d+j,t=lut::decode.at(packed[k/5])[k%5]-1;
                if(t>1)throw runtime_error("bad weight");
                put(i,j,scale[i]*t);
            }
        };
        for(auto& m:weight)load(8,8,[&](int i,int j,float w){m.a[j][i]=w;});
        load(V,24,[&](int i,int j,float w){head[i][j]=w;});
    }
    const Hidden& lexical(int i)const{
        static const auto data=[]{
        vector<Hidden> lex(EOS+1);
        if(!ifstream("lexical.bin",ios::binary).read((char*)lex.data(),lex.size()*sizeof(Hidden)))throw runtime_error("bad lexical head");
        return lex;}();return data.at(i);
    }
};
struct Reservoir{
    alignas(32) Hidden state{},lag{},output{};
    int depth=0,indent=0;
    bool start=true;
    void step(const Stack& model,Id id,string_view word,bool emit=true){
        char c=word.size()==1?word.front():0;
        if(c=='\n'){start=true;indent=0;}
        else if(start && !word.empty() && word.front()==' ')indent=min(64,indent+int(word.size()));
        else start=false;
        if(c=='('||c=='['||c=='{')depth=min(32,depth+1);
        if(c==')'||c==']'||c=='}')depth=max(0,depth-1);
#if PL_256 || PL_512
        auto muladd=[](__m256 x,__m256 y,__m256 z){return _mm256_add_ps(_mm256_mul_ps(x,y),z);};
        __m256 lower=_mm256_setzero_ps();
        for(int k=0;k<3;k++){
            int pos=8*k;
            auto u=_mm256_add_ps(lower,_mm256_loadu_ps(model.drive[id].data()+pos));
            if(k==2)u=_mm256_add_ps(u,_mm256_setr_ps(depth*.125f,indent*.03125f,0,0,0,0,0,0));
            auto y=muladd(_mm256_load_ps(lag.data()+pos),_mm256_set1_ps(.25f),u);
            _mm256_store_ps(lag.data()+pos,u);
            auto z=_mm256_load_ps(state.data()+pos);
            z=muladd(_mm256_sub_ps(y,z),_mm256_set1_ps(.5f/(1<<k)),z);
            _mm256_store_ps(state.data()+pos,z);
            if(k==2 && !emit)break;
            lower=_mm256_setzero_ps();
            for(int j=0;j<8;j++)
                lower=muladd(_mm256_broadcast_ss(&state[pos+j]),_mm256_load_ps(model.weight[k].a[j]),lower);
            if(emit)_mm256_store_ps(output.data()+pos,_mm256_add_ps(z,lower));
        }
#else
        float lower[8]{};
        for(int k=0;k<3;k++){
            int pos=k*8;
            for(int i=0;i<8;i++){
                int j=pos+i;
                float u=lower[i]+model.drive[id][j];
                if(k==2)u+=i==0?depth*.125f:i==1?indent*.03125f:0;
                float y=lag[j]*.25f+u;
                lag[j]=u;
                state[j]+=(y-state[j])*(.5f/(1<<k));
                lower[i]=0;
            }
            if(k==2 && !emit)break;
            for(int j=0;j<8;j++)for(int i=0;i<8;i++)
                lower[i]+=state[pos+j]*model.weight[k].a[j][i];
            if(emit)for(int i=0;i<8;i++)output[pos+i]=lower[i]+state[pos+i];
        }
#endif
    }
    float dot(const Hidden& w)const{
        float a[8]{};
        for(int i=0;i<24;i++)a[i%8]+=output[i]*w[i];
        return accumulate(a,a+8,0.f);
    }
};
