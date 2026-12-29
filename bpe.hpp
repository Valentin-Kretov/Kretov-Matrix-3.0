#pragma once
#include <cassert>
#include <cerrno>
#include <ctime>
#include <csignal>
#include <algorithm>
#include <array>
#include <bit>
#include <charconv>
#include <chrono>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <deque>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <limits>
#include <map>
#include <memory>
#include <numeric>
#include <optional>
#include <random>
#include <set>
#include <span>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;
using Id=uint16_t;
using Tokens=vector<Id>;
constexpr int V=8192,D=640,B=128;
string file(const string& path){
    ifstream f(path,ios::binary);
    if(!f) throw runtime_error("cannot open "+path);
    return {istreambuf_iterator<char>(f),{}};
}
struct BPE{
    vector<string> words;
    unordered_map<string,int> rank;
    BPE(){
        ifstream f("vocab.hex");
        string t;
        while(f>>t){
            if(t.size()%2 || t.size()>96)throw runtime_error("bad vocabulary");
            string w;
            for(size_t j=0;j<t.size();j+=2)w+=char(stoi(t.substr(j,2),nullptr,16));
            if(words.size()<256 && w!=string(1,char(words.size())))throw runtime_error("byte ranks");
            rank[w]=int(words.size()); words.push_back(w);
        }
        if(rank.size()!=V || words.size()!=V)throw runtime_error("expected 8192 ranks");
    }
    static int kind(unsigned char c){
        if(c==' ')return 1;
        if((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_')return 2;
        return 0;
    }
    Tokens encode(const string& text)const{
        unordered_map<string,Tokens> cache;
        Tokens out;out.reserve(text.size()/2);
        for(size_t i=0;i<text.size();){
            int k=kind(text[i]);
            size_t j=i+1;
            while(k && j<text.size() && j-i<48 && kind(text[j])==k)++j;
            if(j==i+1){out.push_back((unsigned char)text[i++]);continue;}
            string w=text.substr(i,j-i); i=j;
            auto hit=cache.find(w);
            if(hit!=cache.end()){out.insert(out.end(),hit->second.begin(),hit->second.end());continue;}
            Tokens a;
            for(unsigned char c:w)a.push_back(c);
            for(;;){
                int best=V; size_t p=0;
                for(size_t r=1;r<a.size();r++){
                    auto it=rank.find(words[a[r-1]]+words[a[r]]);
                    if(it!=rank.end() && it->second<best){best=it->second;p=r;}
                }
                if(best==V)break;
                a[p-1]=best;a.erase(a.begin()+p);
            }
            if(cache.size()<65536)cache.emplace(w,a);
            out.insert(out.end(),a.begin(),a.end());
        }
        return out;
    }
    string decode(const Tokens& ids)const{
        string s;
        for(Id id:ids)s+=words.at(id);
        return s;
    }
};
