#pragma once
#include "bpe.hpp"
namespace logic {
struct Result{bool consistent;int count;double tau,coherence;string text;};
inline Result solve(string text){
    struct Rule{int a,b,n;char op;int c=-1;};
    vector<Rule> constraints;vector<string> names;
    auto id=[&](string name){
        if(name.empty()||name.size()>40||!isalpha((unsigned char)name[0])||
            name.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_0123456789")!=string::npos)
            throw invalid_argument("identifier");
        auto it=find(names.begin(),names.end(),name);
        if(it!=names.end())return int(it-names.begin());
        if(names.size()>=10)throw invalid_argument("at most ten variables");
        names.push_back(name);return int(names.size())-1;
    };
    replace(text.begin(),text.end(),'\n',';');
    stringstream ss(text);string row;
    while(getline(ss,row,';')){
        row.erase(remove_if(row.begin(),row.end(),[](unsigned char c){return isspace(c);}),row.end());
        if(row.empty())continue;
        if(constraints.size()==64)throw invalid_argument("too many rules");
        auto imp=row.find("->"),eq=row.find('='),plus=row.find('+');
        auto rel=row.find_first_of("<>!");
        if(imp!=string::npos){
            auto join=row.find_first_of("&|");
            if(join<imp)constraints.push_back({id(row.substr(0,join)),id(row.substr(join+1,imp-join-1)),0,row[join],id(row.substr(imp+2))});
            else constraints.push_back({id(row.substr(0,imp)),id(row.substr(imp+2)),0,'>'});
        }else if(rel!=string::npos){
            if(eq!=rel+1)throw invalid_argument("use <=, >= or !=");
            constraints.push_back({id(row.substr(0,rel)),id(row.substr(eq+1)),0,row[rel]=='>'?'G':row[rel]});
        }else if(eq!=string::npos){
            string rhs=row.substr(eq+1);int v;
            if(!rhs.empty()&&isalpha((unsigned char)rhs[0])){
                if(plus<eq)constraints.push_back({id(row.substr(0,plus)),id(row.substr(plus+1,eq-plus-1)),0,'S',id(rhs)});
                else constraints.push_back({id(row.substr(0,eq)),id(rhs),0,'E'});
                continue;
            }
            auto [p,ec]=from_chars(rhs.data(),rhs.data()+rhs.size(),v);
            if(ec!=errc{}||p!=rhs.data()+rhs.size()||v< -2||v>2)throw invalid_argument("integer -2..2");
            if(plus<eq)constraints.push_back({id(row.substr(0,plus)),id(row.substr(plus+1,eq-plus-1)),v,'+'});
            else constraints.push_back({id(row.substr(0,eq)),0,v,'='});
        }else throw invalid_argument("use a=1; a->b; b+c=0");
    }
    if(names.empty())throw invalid_argument("no constraints");
    array<int,10> value{},mask{};int count=0;double sum=0;
    auto walk=[&](auto&& self,int n)->void{
        for(auto r:constraints){
            if(r.a>=n||r.b>=n||r.c>=n)continue;
            int x=value.at(r.a),y=value.at(r.b);
            if((r.op=='G'&&x<y)||(r.op=='<'&&x>y)||(r.op=='!'&&x==y)||(r.op=='E'&&x!=y))return;
            if(r.c>=0){
                int z=value.at(r.c);
                if((r.op=='S'&&x+y!=z)||(r.op=='&'&&x==1&&y==1&&z!=1)||(r.op=='|'&&(x==1||y==1)&&z!=1))return;
            }
            if((r.op=='>' &&x==1&&y!=1)||(r.op=='='&&x!=r.n)||(r.op=='+'&&x+y!=r.n))return;
        }
        if(n==int(names.size())){
            ++count;for(int j=0;j<n;j++){mask[j]|=1<<(value[j]+1);sum+=value[j];}
            return;
        }
        for(int t=-1;t<=1;t++){value[n]=t;self(self,n+1);}
    };
    walk(walk,0);
    if(!count)return {false,0,0,0,"UNSAT · совместных решений нет"};
    string s="SAT · решений: "+to_string(count);int fixed=0;
    for(size_t j=0;j<names.size();j++){
        bool known=has_single_bit(unsigned(mask[j]));fixed+=known;
        s+="\n"+names[j]+" = "+(known?to_string(countr_zero(unsigned(mask[j]))-1):"?");
    }
    return {true,count,sum/(count*names.size()),double(fixed)/names.size(),s};
}
}
