#include "engine.hpp"
#include "crystal.hpp"
int main(){
    mt19937 gen(12);
    auto emit=[](auto& v){cout.write(reinterpret_cast<const char*>(&v),sizeof v);};
    for(int r=0;r<4096;r++){
        Sig a{},b{};int ref=0;
        for(int i=0;i<8;i++){
            a[i]=(uint64_t(gen())<<32)|gen();b[i]=(uint64_t(gen())<<32)|gen();
            ref+=popcount(a[i]^b[i]);
        }
        int z=distance512(a,b);assert(z==ref);emit(z);
        uint8_t u[D];int8_t w[D];ref=0;
        for(int j=0;j<D;j++){u[j]=gen();w[j]=int(gen()%3)-1;ref+=int(u[j])*w[j];}
        lut::Input inp{};lut::Row row{};
        for(int j=0;j<D;j++){lut::arrange(inp,j,u[j]);lut::put(row,j,w[j]+1);}
        z=lut::dot(inp,row);assert(z==ref);emit(z);
    }
    Model m;Session s(m);
    for(int i=0;i<64;i++){
        Tokens block(128);
        for(auto& id:block)id=gen()%V;
        s.feed(block);
        auto scores=s.scores();assert(s.greedy()==max_element(scores.begin(),scores.end())-scores.begin());emit(scores);emit(s.deep.output);
        auto sig=signature(m.encoder.embed(terms(m.bpe.words[block.front()])));emit(sig);
    }
    s.generate(64,0,[&](Id id){emit(id);});
    brain::MapFile db("data/crystal.bin");
    ifstream test("data/questions.tsv");
    string line;int questions=0;
    while(getline(test,line)){
        string query=line.substr(line.rfind('\t')+1);
        auto rows=db.nearest(brain::feature(query));
        brain::Adapter local(rows);
        auto label=local.predict(brain::encode(query));
        emit(label);emit(local.trits);emit(local.scale);questions++;
    }
    assert(questions==90);
    cerr<<simd::name<<" OK\n";
}
