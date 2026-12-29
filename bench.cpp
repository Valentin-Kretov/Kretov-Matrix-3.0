#include "engine.hpp"
#include <sys/resource.h>
using Clock=chrono::steady_clock;
long rss(){rusage u{};getrusage(RUSAGE_SELF,&u);return u.ru_maxrss;}
Tokens data(string path,int n){
    ifstream f(path,ios::binary);
    Tokens x(n);
    if(!f.read((char*)x.data(),2*n))throw runtime_error(path);
    return x;
}
void score(int seed){
    Model m(seed);Session s(m);
    auto x=data("data/test.bin",4097);
    double nll[2]={};
    for(int j=0;j<4096;j++){
        s.feed(&x[j],1);
        for(int b:{0,1}){
            s.neural=b;
            auto z=s.scores();
            double total=0;for(float a:z)total+=exp(double(a));
            nll[b]+=log(total)-z[x[j+1]];
        }
    }
    cout<<seed<<" "<<exp(nll[0]/4096)<<" "<<exp(nll[1]/4096)<<endl;
}
void scale(int n){
    Model m;Session s(m);
    ifstream input("data/long.ids",ios::binary); Tokens x(16384);
    auto start=Clock::now();
    for(int pos=0;pos<n;pos+=16384){
        int len=min(16384,n-pos);
        if(!input.read((char*)x.data(),2*len))throw runtime_error("short file");
        s.feed(x.data(),len);
    }
    auto z=s.scores();
    auto mid=Clock::now();
    constexpr int steps=256;
    array<Id,steps> result{};
    int k=0;s.generate(steps,0,[&](Id id){result[k++]=id;});
    auto end=Clock::now();
    auto peak=rss();
    auto stats=s.burst_stats;
    cout<<n<<" "<<n/chrono::duration<double>(mid-start).count()<<" "<<steps/chrono::duration<double>(end-mid).count()<<" "<<peak<<" "<<s.facts.index.codes.size()<<" "<<accumulate(result.begin(),result.end(),0)<<" "<<z[0]<<" "<<stats.batches<<" "<<stats.accepted<<" "<<stats.wide<<" "<<stats.certified<<" "<<stats.full<<endl;
    if(getenv("VERIFY")){
        Session ref(m);
        input.clear();input.seekg(0);
        for(int pos=0;pos<n;pos+=16384){
            int len=min(16384,n-pos);
            if(!input.read((char*)x.data(),2*len))throw runtime_error("reference read");
            ref.feed(x.data(),len);
        }
        for(auto id:result){
            auto scores=ref.scores();
            if(max_element(scores.begin(),scores.end())-scores.begin()!=id)throw runtime_error("burst divergence");
            ref.feed(&id,1);
        }
        cerr<<simd::name<<" "<<n<<" exact "<<steps<<endl;
    }
}
int main(int argc,char** argv){
    if(argc==1)score(27);
    else scale(stoi(argv[1]));
}
