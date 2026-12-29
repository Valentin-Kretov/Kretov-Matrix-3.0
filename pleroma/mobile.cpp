#include "pocket.h"
#include "crystal.hpp"
struct pl_db{
    brain::MapFile map;
    explicit pl_db(const char* path):map(path){}
};
extern "C" const char* pl_backend(){return simd::name;}
extern "C" pl_db* pl_open(const char* path){
    try{return path?new pl_db(path):nullptr;}catch(...){return nullptr;}
}
extern "C" void pl_close(pl_db* db){delete db;}
static size_t deliver(const string& s,char* out,size_t cap){
    if(out && cap>s.size())memcpy(out,s.c_str(),s.size()+1);
    return s.size()+1;
}
extern "C" size_t pl_ask(const pl_db* db,const char* q,char* out,size_t cap){
    if(!db||!q||strlen(q)>32768)return 0;
    try{return deliver(brain::answer(db->map,q,[](auto&&...){}),out,cap);}catch(...){return 0;}
}
extern "C" size_t pl_sat(const char* rules,char* out,size_t cap){
    if(!rules||strlen(rules)>32768)return 0;
    try{return deliver(logic::solve(rules).text,out,cap);}catch(...){return 0;}
}
