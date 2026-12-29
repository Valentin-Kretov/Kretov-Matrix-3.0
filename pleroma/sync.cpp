#include <iomanip>
#include "crystal.hpp"
#include "ring.hpp"
#include <atomic>
#include <cstdlib>
#ifndef NO_TRACK_NEW
static atomic<size_t> allocations=0;
void* operator new(size_t n){
    allocations.fetch_add(1,memory_order_relaxed);
    if(auto p=malloc(n?n:1))return p;
    throw bad_alloc();
}
void operator delete(void* p)noexcept{free(p);}
void operator delete(void* p,size_t)noexcept{free(p);}
#endif
int main(int argc,char** argv){
    try{
        if(argc!=3)throw runtime_error("sync add|export|import|test ledger.file");
        string op=argv[1];
        if(op=="quarantine"){
            string label;
            ledger::Cycle ring;
            int n=0;
            while(getline(cin,label)){
                if(label.size()>2048||++n>32)throw runtime_error("quarantine limit");
                auto sig=signature(brain::feature(label));
                ring.start();ring.push(.5f);ring.invert();
                for(auto w:sig)cout<<hex<<setw(16)<<setfill('0')<<w;
                cout<<'\n';ring.reset();
            }
            return 0;
        }
        ledger::Store db(argv[2]);
        if(op=="export"){
            for(int i=0;i<db.limit;i++){auto p=db.at(i);if(p.valid())cout.write((char*)&p,sizeof p);}
        }else if(op=="import"){
            vector<ledger::Packet> inbox;
            ledger::Packet p;
            while(cin.read((char*)&p,sizeof p)){
                if(!p.valid()||inbox.size()==db.limit)throw runtime_error("invalid frame");
                inbox.push_back(p);
            }
            if(cin.gcount()||!cin.eof())throw runtime_error("truncated packet");
            int accepted=0;for(auto& x:inbox)accepted+=db.insert(x);
            cout<<accepted<<" accepted of "<<inbox.size()<<endl;
        }else if(op=="add"){
            string label;getline(cin,label);ledger::Cycle ring;float t;
            if(label.empty())throw runtime_error("empty label");
            while(cin>>t)if(!ring.push(t))throw runtime_error("bad evidence");
            if(!cin.eof()||!ring.invert())throw runtime_error("incoherent evidence");
            auto sig=signature(brain::feature(label));
            bool saved=ring.commit(db,sig,time(nullptr));ring.reset();
            cout<<(saved?"saved":"unchanged")<<endl;
        }else if(op=="test"){
            ledger::Cycle ring;
            Sig key=signature(brain::feature("kinetic energy"));
            ring.push(1);ring.push(-1);assert(!ring.invert());ring.start();
            ring.push(.8f);ring.push(.7f);assert(ring.invert());
            ring.commit(db,key,1);ring.reset();
            auto run=[&](int iteration){
                ring.start();ring.push(.9f);ring.push(.8f);ring.push(-.05f);
                if(!ring.invert()||!ring.commit(db,key,iteration+2))throw runtime_error("commit failed");
                ring.reset();
                if(ring.used||ring.angle!=720||ring.evidence[0])throw runtime_error("reset failed");
            };
            auto start=brain::Clock::now();
            double first=0,last=0;
            auto before=brain::rss();
#ifndef NO_TRACK_NEW
            auto count=allocations.load();
#endif
            for(int i=0;i<10000;i++){
                if(i==9000)last=brain::ms(start);
                run(i);if(i==999)first=brain::ms(start);
            }
            double elapsed=brain::ms(start);last=elapsed-last;
#ifndef NO_TRACK_NEW
            auto calls=allocations.load()-count;
            assert(calls==0);
            cout<<"new_calls "<<calls<<endl;
#endif
            cout<<"cycles 10000 total_ms "<<elapsed<<" first_1000_ms "<<first<<" last_1000_ms "<<last<<" peak_before_MB "<<before<<" peak_after_MB "<<brain::rss()<<endl;
        }else throw runtime_error("unknown mode");
    }catch(const exception& e){cerr<<e.what()<<endl;return 1;}
}
