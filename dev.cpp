#include "engine.hpp"
int main(){
    Model m;string p;
    while(getline(cin,p)){
        for(bool deep:{true,false})cout<<m.bpe.decode(free_body(m,p+"\n    ",48,0,deep))<<"\n---\n";
    }
}
