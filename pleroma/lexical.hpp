#pragma once
#include <utility>
#include "reservoir.hpp"
struct Lexicon{
    using Row=vector<pair<Id,uint32_t>>;
    map<Tokens,Row> rows;
    Lexicon(){
        ifstream f("counts.bin",ios::binary);
        auto read=[&](auto& x){if(!f.read((char*)&x,sizeof(x)))throw runtime_error("bad lexical counts");};
        uint32_t n;read(n);
        if(n>1000000)throw runtime_error("too many rows");
        while(n--){
            uint8_t d;Id l;read(d);read(l);
            if(d>6 || l>EOS+1)throw runtime_error("invalid prefix");
            Tokens key(d);for(auto& i:key)read(i);
            auto& row=rows[key];row.resize(l);
            for(auto& [id,count]:row){
                read(id);read(count);
                if(id>EOS || !count)throw runtime_error("bad event");
            }
        }
    }
    // Learn P(next | recent lexical events) with interpolated absolute support.
    vector<float> probabilities(const Tokens& history)const{
        vector<float> p(EOS+1,0.f);
        double mass=1;
        for(int n=min(5,int(history.size()));n>=0;n--){
            Tokens key(history.end()-n,history.end());
            key.insert(key.begin(),history.front());
            auto r=rows.find(key);
            if(r==rows.end())r=rows.find(Tokens(history.end()-n,history.end()));
            if(r==rows.end())continue;
            double count=0;for(auto [id,c]:r->second){(void)id;count+=c;}
            double back=.3*r->second.size();
            for(auto [id,c]:r->second)p[id]+=mass*c/(count+back);
            mass*=back/(count+back);
        }
        for(auto& a:p)a+=mass/p.size();
        return p;
    }
};
// Scope extraction concerns the supplied prompt only. No output grammar.
inline vector<string> formals(const string& text){
    size_t end=text.rfind('\n');
    if(end==string::npos || !end)return {};
    auto pos=text.rfind('\n',end-1);
    string header=text.substr(pos+1,end-(pos+1));
    if(!header.starts_with("def ") || !header.ends_with("):"))return {};
    auto open=header.find('(');
    if(open==string::npos)return {};
    auto args=terms(string_view(header).substr(open+1));
    if(args.size()>8)return {};
    return args;
}
template<class M>
Tokens free_body(const M& m,const string& prompt,int cap,float temp,bool deep=true){
    auto args=formals(prompt);
    if(args.empty())throw runtime_error("function header with one to eight plain parameters required");
    struct Path{
        Tokens history;
        Reservoir r;
        double lp=0;
        bool done=false;
        double rank()const{return lp/pow((history.size()+4.)/6.,.65);}
    };
    Path root;
    root.history.push_back(BOS+args.size()-1);
    root.r.step(m.stack,root.history.back(),"?");
    vector<Path> active{root};
    mt19937 gen(27);
    const int width=temp>0?1:12;
    Path finished;finished.lp=-INFINITY;
    for(int t=0;t<cap;t++){
        vector<Path> next;
        bool running=false;
        for(auto& path:active){
            if(path.done){next.push_back(path);continue;}
            running=true;
            auto p=m.lexicon().probabilities(path.history);
            float best=-INFINITY;
            for(int i=0;i<=EOS;i++){
                float y=deep?path.r.dot(m.stack.lexical(i)):0;
                p[i]=(logf(p[i])+3.f*clamp(y,-.5f,.5f))/(temp>0?temp:1.f);
                best=max(best,p[i]);
            }
            double sum=0;
            for(auto& a:p){a=expf(a-best);sum+=a;}
            for(int l=0;l<width;l++){
                int id=temp>0?discrete_distribution<int>(p.begin(),p.end())(gen):max_element(p.begin(),p.end())-p.begin();
                if(p[id]<=0)break;
                Path child=path;
                child.lp+=log(p[id]/sum);
                p[id]=0;
                child.history.push_back(id);
                child.done=id==EOS;
                if(!child.done)child.r.step(m.stack,id,id<V?m.bpe.words[id]:"?");
                if(child.done && child.rank()>finished.rank())finished=child;
                next.push_back(std::move(child));
            }
        }
        if(!running)break;
        stable_sort(next.begin(),next.end(),[](auto& a,auto& b){return a.rank()>b.rank();});
        if(int(next.size())>width)next.resize(width);
        active.swap(next);
    }
    Tokens out;
    const auto& h=finished.done?finished.history:active.front().history;
    for(size_t j=1;j<h.size() && h[j]!=EOS;j++){
        if(h[j]<V)out.push_back(h[j]);
        else{
            unsigned ix=h[j]-V;
            auto ids=m.bpe.encode(ix<args.size()?args[ix]:"<unbound>");
            out.insert(out.end(),ids.begin(),ids.end());
        }
    }
    if(int(out.size())>cap)out.resize(cap);
    return out;
}
