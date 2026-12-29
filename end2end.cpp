#include "engine.hpp"
#include <sys/resource.h>
using Clock=chrono::steady_clock;
int main(){
    Model m;
    for(int n:{65536,1048576,4194304,10485760}){
        Tokens x(n);
        if(!ifstream("data/long.ids",ios::binary).read((char*)x.data(),2*n))return 1;
        string text=m.bpe.decode(x);
        Tokens{}.swap(x);
        Session s(m);
        auto a=Clock::now();
        auto ids=m.bpe.encode(text);
        auto b=Clock::now();
        s.feed(ids);
        auto z=s.scores();
        auto c=Clock::now();
        rusage u{};getrusage(RUSAGE_SELF,&u);
        cout<<ids.size()<<" "<<text.size()<<" "<<chrono::duration<double>(b-a).count()<<" "<<ids.size()/chrono::duration<double>(c-a).count()<<" "<<u.ru_maxrss<<" "<<z[0]<<endl;
    }
}
