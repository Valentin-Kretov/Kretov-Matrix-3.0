#include "engine.hpp"
#include <sys/resource.h>
int main(int argc,char**){
    Model m;auto& b=m.bpe;
    if(argc>1){
        Session session(m);auto& mem=session.facts.index;Feature v{};mt19937 rng(17);
        for(int i=0;i<Semantic::limit;i++){
            for(auto& u:v)u=float(int(rng()%201)-100)/512.f;
            mem.add(v,i);
        }
        auto t=chrono::steady_clock::now();
        auto a=mem.search(v);
        auto u=chrono::steady_clock::now();
        auto value=mem.rerank(v,a);
        auto f=chrono::steady_clock::now();
        assert(a.size()==128 && a[0].first==0 && value.has_value());
        rusage ru{};getrusage(RUSAGE_SELF,&ru);
        cout<<mem.codes.size()<<" "<<chrono::duration<double>(u-t).count()<<" "<<chrono::duration<double>(f-u).count()<<" "<<ru.ru_maxrss<<endl;
        return 0;
    }
    Keys packed;for(int j=0;j<5;j++)packed.set(j,2047-j);
    for(int j=0;j<5;j++)assert(packed.get(j)==2047-j);
    assert(Semantic::late(packed,packed)==5);
    set<int> codes;
    for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)for(int a:{-1,1})for(int c:{-1,1}){
        float x[8]{};x[i]=a;x[j]=c;codes.insert(root8(x));
    }
    for(unsigned i=0;i<256;i++)if(popcount(i)%2==0){
        float x[8];for(int j=0;j<8;j++)x[j]=i&(1<<j)?-.5f:.5f;
        codes.insert(root8(x));
    }
    assert(codes.size()==240 && *codes.begin()==0 && *codes.rbegin()==239);
    Sig h{},g{};g.fill(UINT64_MAX);assert(distance512(h,g)==512);
    Tokens x(2048);ifstream input("data/test.bin",ios::binary);
    if(!input.read((char*)x.data(),2*x.size()))return 2;
    Reservoir r;ifstream states("results/states.bin",ios::binary);
    float diff=0;
    for(Id id:x){
        r.step(m.stack,id,b.words[id]);Hidden h;
        if(!states.read((char*)h.data(),sizeof h))return 2;
        for(int i=0;i<24;i++)diff=max(diff,abs(h[i]-r.output[i]));
    }
    Scores ref{};
    if(!ifstream("results/head.bin",ios::binary).read((char*)ref.data(),sizeof ref))return 2;
    for(int i=0;i<V;i++)diff=max(diff,abs(ref[i]-r.dot(m.stack.head[i])));
    cout<<"state and head max error "<<diff<<endl;
    assert(diff<=1e-6f);
    Session a(m),c(m);
    for(int i=0;i<2048;i+=128){
        a.feed(x.data()+i,128);
        for(int j=0;j<128;j++)c.feed(&x[i+j],1);
        assert(a.scores()==c.scores());
        assert(a.facts.index.codes==c.facts.index.codes);
        auto prev=a.scores();Tokens copy=x;copy.back()^=1;
        if(i==256){
            Session d(m);d.feed(copy.data(),384);
            assert(prev==d.scores());
        }
    }
    {Session run(m);Tokens repeat(4096,45);run.feed(repeat);for(float z:run.scores())assert(isfinite(z));}
    Tokens expected,actual;
    a.generate(16,0,[&](Id l){actual.push_back(l);});
    c.generate(16,0,[&](Id l){expected.push_back(l);});
    assert(expected==actual);
    Session state(m);
    auto stream=b.encode("first_unit = 917\nsecond_unit = first_unit\nfirst_unit = 715\n");
    state.feed(stream);
    assert(state.facts.lookup("second_unit")==917 && state.facts.lookup("first_unit")==715);
    state.feed(b.encode("[P] luminara is 192.\n[H] luminara is 345.\n"));
    assert(state.facts.answer("[P] luminara")=="192");
    assert(state.facts.answer("[H] luminara")=="345");
    assert(state.facts.answer("[C] luminara")=="unknown");
    string test="test = 'тест'\n";assert(b.decode(b.encode(test))==test);
    cout<<"240 roots, popcount, BPE, prefix causality, stream parity, decode, reassignment OK\n";
}
