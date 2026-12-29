#include "memory.hpp"
#include <chrono>
int main(int argc,char** argv){
    if(argc!=2)return 2;
    BPE b;Projector e(27);Facts f(e);
    string name="data/"+string(argv[1]);
    ifstream in(name+".ids",ios::binary),q(name+".queries");
    if(!in || !q)return 1;
    Id x;
    while(in.read((char*)&x,2))f.push(b.words.at(x));
    string line;
    while(getline(q,line)){
        auto v=e.embed(terms(line));
        auto a=chrono::steady_clock::now();
        auto hits=f.index.search(v);
        auto mid=chrono::steady_clock::now();
        auto ans=f.index.rerank(v,hits,salient(terms(line)));
        auto end=chrono::steady_clock::now();
        cerr<<chrono::duration<double,micro>(mid-a).count()<<" "<<chrono::duration<double,micro>(end-mid).count()<<" "<<ans.value_or(0);
        for(auto h:hits)cerr<<" "<<f.index.values[h.second].number;
        cerr<<"\n";
        cout<<f.answer(line)<<'\n';
    }
}
