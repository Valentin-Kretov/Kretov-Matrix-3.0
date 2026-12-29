#pragma once
#include "memory.hpp"
#include "lexical.hpp"
struct Model{
    BPE bpe;
    Stack stack;
    const Lexicon& lexicon()const{static const Lexicon data;return data;}
    Projector encoder;
    using Row=lut::Row;
    vector<Row> head=vector<Row>(V);
    vector<Bits> in=vector<Bits>(V),mix=vector<Bits>(D); Vec gain;
    Scores scale{},prior{};array<int,V> bias{};
    explicit Model(int seed=27):encoder(seed){
        ifstream f("model.p13",ios::binary);
        auto read=[&](void* p,size_t n){if(!f.read((char*)p,n))throw runtime_error("truncated model");};
        string magic(8,' ');read(magic.data(),8);
        if(magic!="PLEROM13")throw runtime_error("bad magic");
        uint32_t embedded;read(&embedded,4);
        if(embedded!=unsigned(seed))throw runtime_error("seed mismatch");
        mt19937 gen(embedded);
        for(auto& bits:in)for(int j=0;j<D;j++)bits.set(j,int(gen()%3)-1);
        auto row=[&](auto put){
            uint8_t bytes[D/5];read(bytes,sizeof bytes);
            for(int j=0;j<D;j++)put(j,int(lut::decode.at(bytes[j/5])[j%5]));
        };
        for(auto& bits:mix)row([&](int j,int t){bits.set(j,t-1);});
        for(int i=0;i<V;i++)row([&](int j,int t){lut::put(head[i],j,t);bias[i]-=(t-1)*128;});
        auto& p=gain;read(p.data(),sizeof p);read(scale.data(),sizeof scale);read(prior.data(),sizeof prior);stack.load_stack(f);
    }
    int embed(Id id,int j)const{
        auto& bits=in[id];uint64_t bit=1ull<<(j&63);
        return (bits.nz[j>>6]&bit)?((bits.neg[j>>6]&bit)?-1:1):0;
    }
    void residual(const Vec& x,Scores& z,const Scores* probs=nullptr,float floor=0)const{

        alignas(64) lut::Input u{};
        float peak=1e-10f;for(auto a:x)peak=max(peak,abs(a));
        float unit=peak/127.f;
        for(int j=0;j<D;j++)lut::arrange(u,j,128+lrintf(x[j]/unit));
        for(int i=0;i<V;i++){
            if(probs && (*probs)[i]<floor)continue;
            z[i]=(lut::dot(u,head[i])+bias[i])*unit*scale[i];
        }

    }
};
struct Prefix{
    struct alignas(32) Node{
        uint32_t key=0;
        uint8_t depth=0,used=0;
        Id labels[6]{};
        uint16_t cnt[6]{};
        void add(Id id){
            int hit=simd::find6(labels,used,id);
            if(hit<6){
                if(cnt[hit]==65535)for(auto& x:cnt)x=(unsigned(x)+1)/2;
                ++cnt[hit];return;
            }
            int cold=used<6?used++:simd::least6(cnt);
            labels[cold]=id;cnt[cold]=1;
        }
    };
    vector<Node> nodes=vector<Node>(V+(1<<17));
    array<Id,32> history{};
    array<uint32_t,V> unigram{};
    uint64_t n=0;
    Id lag(unsigned j)const{return history[(n-j)&31];}
    template<class F> void path(F fn){
        uint32_t h=2166136261u;
        int depth=int(min<uint64_t>(32,n));
        for(int j=1;j<=depth;j++){
            h=(h^lag(j))*16777619u;
            auto& node=nodes[j==1?lag(1):V+((h^(h>>16))&131071)];
            bool found=node.depth==j && node.key==h;
            fn(node,found,h,j);
            if(!found)break;
        }
    }
    void step(Id x){
        path([&](Node& node,bool found,uint32_t h,int j){
            if(!found){node={};node.depth=j;node.key=h;}
            node.add(x);
        });
        ++unigram[x];history[n++&31]=x;
    }
    void probabilities(const Scores& base,Scores& z){
        Node* rows[32];int count=0;
        path([&](Node& a,bool found,uint32_t,int){if(found)rows[count++]=&a;});
        z.fill(0);
        float mass=1;
        int last=-1,previous=-1;
        while(count){
            auto& a=*rows[--count];
            int sum=accumulate(a.cnt,a.cnt+a.used,0);
            if(sum==last && previous==a.used)continue;
            last=sum;previous=a.used;
            float escape=(a.used==6?sum+6.f:2.f*a.used);
            float scale=mass/(sum+escape);
            for(int j=0;j<a.used;j++)z[a.labels[j]]+=scale*a.cnt[j];
            mass=scale*escape;
        }
        float inv=mass/(n+1024.f);
        for(int i=0;i<V;i++)z[i]+=inv*(unigram[i]+1024*base[i]);
    }
};
struct Session{
    const Model& model;
    Prefix prefix;
    Facts facts;
    Reservoir deep;
    bool neural=true;
    explicit Session(const Model& m):model(m),facts(m.encoder){}
    void feed(const Id* x,size_t len){
        for(size_t t=0;t<len;t++){
            Id i=x[t];if(i>=V)throw runtime_error("invalid token");
            if(t+16<len){
                uint32_t h=2166136261u;
                for(int j=15;j>=12;--j){
                    h=(h^x[t+j])*16777619u;
                    if(j<15)__builtin_prefetch(&prefix.nodes[V+((h^(h>>16))&131071)],1,2);
                }
            }
            prefix.step(i);if(tracking)track(i);
        }
        for(size_t t=0;t<len;t++)facts.push(model.bpe.words[x[t]]);
        for(size_t t=0;t<len;t++){
            Id i=x[t];
            deep.step(model.stack,i,model.bpe.words[i],t+1==len);
        }
    }
    void feed(const Tokens& x){feed(x.data(),x.size());}
    Vec hidden()const{
        if(!prefix.n)throw runtime_error("empty input");
        Vec h;Id last=prefix.lag(1);for(int j=0;j<D;j++)h[j]=model.embed(last,j)+model.gain[j]*model.in[last].dot(model.mix[j]);
        if(prefix.n>=2)for(int j=0;j<D;j++)h[j]+=.45f*model.embed(prefix.lag(2),j);
        if(prefix.n>=3)for(int j=0;j<D;j++)h[j]+=.2f*model.embed(prefix.lag(3),j);
        return h;
    }
    Scores residual(const Scores* p=nullptr,float floor=0)const{
        Scores z{};model.residual(hidden(),z,p,floor);return z;
    }
    Scores scores(){
        Scores z,r{};
        prefix.probabilities(model.prior,z);
        if(neural)r=residual();
        for(int i=0;i<V;i++){
            float correction=clamp(r[i]/(model.prior[i]+.002f),-.65f,20.f);
            z[i]=logf(max(z[i],1e-30f))+.65f*log1pf(correction);
            if(neural)z[i]+=.15f*clamp(deep.dot(model.stack.head[i])/(model.prior[i]+.002f),-.65f,3.f);
        }
        return z;
    }
    Id greedy(){
        // Maximum residual spread: .65*log(21/.35)+.15*3.65 < log(32).
        Scores p;
        prefix.probabilities(model.prior,p);
        float floor=max(*max_element(p.begin(),p.end()),1e-30f)/32;
        auto r=neural?residual(&p,floor):Scores{};
        float best=-numeric_limits<float>::infinity();Id id=0;
        for(int i=0;i<V;i++){
            if(p[i]<floor)continue;
            float correction=clamp(r[i]/(model.prior[i]+.002f),-.65f,20.f);
            float z=logf(max(p[i],1e-30f))+.65f*log1pf(correction);
            if(neural)z+=.15f*clamp(deep.dot(model.stack.head[i])/(model.prior[i]+.002f),-.65f,3.f);
            if(z>best){best=z;id=i;}
        }
        return id;
    }
    // Prefix corrections touch at most 32*6 tokens. Evaluate the rest only
    // when the global background bound cannot certify their exclusion.
    struct FeatureCache {
        uint64_t key=0;float unit=0;
        lut::Input u{};
    };
    array<FeatureCache,128> cache{};
    struct Metrics{uint64_t batches=0,accepted=0,emitted=0,certified=0,full=0,wide=0;};
    Metrics burst_stats;
    array<float,V/64> background{};
    bool tracking=false;
    void track(Id id){
        auto& m=background[id/64];
        m=max(m,prefix.unigram[id]+1024*model.prior[id]);
    }
    Scores sparse{};
    FeatureCache& features(){
        uint64_t key=1;
        for(int i=1;i<=3;i++)key=(key<<14)|(prefix.n>=unsigned(i)?prefix.lag(i):V);
        auto& a=cache[(key^(key>>14)^(key>>28)^(key>>7))&127];
        if(a.key!=key){
            a.key=key;
            Vec x=hidden();
            float peak=1e-10f;for(auto u:x)peak=max(peak,abs(u));
            a.unit=peak/127.f;
            for(int j=0;j<D;j++)lut::arrange(a.u,j,128+lrintf(x[j]/a.unit));
        }
        return a;
    }
    Id verified(){
        using Node=Prefix::Node;
        Node* rows[32];int count=0;
        prefix.path([&](Node& a,bool found,uint32_t,int){if(found)rows[count++]=&a;});
        Id touched[V];int n=0;
        float mass=1;
        int last=-1,previous=-1;
        while(count){
            auto& a=*rows[--count];
            int sum=accumulate(a.cnt,a.cnt+a.used,0);
            if(sum==last&&previous==a.used)continue;
            last=sum;previous=a.used;
            float escape=(a.used==6?sum+6.f:2.f*a.used);
            float scale=mass/(sum+escape);
            if(scale>0)for(int j=0;j<a.used;j++){
                auto id=a.labels[j];
                if(sparse[id]==0)touched[n++]=id;
                sparse[id]+=scale*a.cnt[j];
            }
            mass=scale*escape;
        }
        float inv=mass/(prefix.n+1024.f),top=0;
        for(int j=0;j<n;j++){
            auto i=touched[j];
            sparse[i]+=inv*(prefix.unigram[i]+1024*model.prior[i]);
            top=max(top,sparse[i]);
        }
        if(!tracking){for(int i=0;i<V;i++)track(i);tracking=true;}
        float bgmax=*max_element(background.begin(),background.end());
        top=max(top,inv*bgmax);
        float floor=top/32;
        if(inv*bgmax>=floor){
            ++burst_stats.full;
            for(int block=0;block<V/64;block++)if(inv*background[block]>=floor){
                for(int i=64*block;i<64*block+64;i++)if(!sparse[i]){
                    float q=inv*(prefix.unigram[i]+1024*model.prior[i]);
                    if(q>=floor){sparse[i]=q;touched[n++]=i;}
                }
            }
        }
        Id candidates[V];float probs[V];int live=0;
        for(int j=0;j<n;j++){
            Id i=touched[j];
            if(sparse[i]>=floor){candidates[live]=i;probs[live++]=sparse[i];}
            sparse[i]=0;
        }
        if(live==1){++burst_stats.certified;return candidates[0];}
        auto& a=features();
        float best=-numeric_limits<float>::infinity();Id id=0;
        for(int j=0;j<live;j++){
            Id i=candidates[j];
            float r=neural?(lut::dot(a.u,model.head[i])+model.bias[i])*a.unit*model.scale[i]:0;
            float corr=clamp(r/(model.prior[i]+.002f),-.65f,20.f);
            float z=logf(max(probs[j],1e-30f))+.65f*log1pf(corr);
            if(neural)z+=.15f*clamp(deep.dot(model.stack.head[i])/(model.prior[i]+.002f),-.65f,3.f);
            if(z>best||(z==best&&i<id)){best=z;id=i;}
        }
        return id;
    }
    struct Draft{
        array<array<Id,8>,16> level{};
        void propose(Prefix& p,int depth){
            int roots=0;
            Prefix::Node* path[32];int count=0;
            p.path([&](Prefix::Node& a,bool found,uint32_t,int){if(found)path[count++]=&a;});
            while(count&&roots<8){
                auto& node=*path[--count];
                for(int i=0;i<node.used&&roots<8;i++){
                    Id id=node.labels[i];
                    if(find(level[0].begin(),level[0].begin()+roots,id)==level[0].begin()+roots)
                        level[0][roots++]=id;
                }
            }
            for(Id i=0;roots<8;i++)
                if(find(level[0].begin(),level[0].begin()+roots,i)==level[0].begin()+roots)
                    level[0][roots++]=i;
            for(int d=1;d<depth;d++)for(int k=0;k<8;k++){
                Id id=level[d-1][k];auto* node=&p.nodes[id];
                uint32_t h=(2166136261u^id)*16777619u;
                for(int j=2;j<=min(6,int(min<uint64_t>(p.n,32))+d);j++){
                    Id lag=j<=d?level[d-j][k]:p.lag(j-d);
                    h=(h^lag)*16777619u;
                    auto& row=p.nodes[V+((h^(h>>16))&131071)];
                    if(row.depth!=j||row.key!=h)break;
                    node=&row;
                }
                int best=0;
                for(int i=1;i<node->used;i++)if(node->cnt[i]>node->cnt[best])best=i;
                level[d][k]=node->used?node->labels[best]:0;
            }
        }
        unsigned match(int d,Id id)const{
#if PL_256 || PL_512
            auto v=_mm_loadu_si128((const __m128i*)level[d].data());
            return _mm_movemask_epi8(_mm_cmpeq_epi16(v,_mm_set1_epi16(short(id))));
#else
            unsigned m=0;for(int j=0;j<8;j++)if(level[d][j]==id)m|=3u<<(2*j);return m;
#endif
        }
    };
    int burst(span<Id> output){
        int depth=int(min<size_t>(16,output.size()));
        if(!depth)return 0;
        Draft draft;draft.propose(prefix,depth);
        ++burst_stats.batches;
        unsigned active=65535;
        int sent=0;
        for(int j=0;j<depth;j++){
            auto id=verified();
            active&=draft.match(j,id);
            feed(&id,1);output[sent++]=id;
            if(!active)break;
            ++burst_stats.accepted;
        }
        burst_stats.emitted+=sent;
        if(sent>=12)++burst_stats.wide;
        return sent;
    }
    template<class Emit>void generate(int n,float temp,Emit emit){
        if(temp==0){
            array<Id,16> ids;
            while(n>0){
                int got=burst(span<Id>(ids.data(),min(16,n)));
                for(int j=0;j<got;j++)emit(ids[j]);
                n-=got;
            }
            return;
        }
        mt19937 gen(27);
        for(int i=0;i<n;i++){

            auto z=scores();
            Id c=max_element(z.begin(),z.end())-z.begin();
            if(temp>0){
                float best=z[c];for(auto& a:z)a=expf((a-best)/temp);
                c=discrete_distribution<int>(z.begin(),z.end())(gen);
            }
            feed(&c,1);emit(c);
        }
    }
};
