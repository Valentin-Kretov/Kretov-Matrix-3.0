#pragma once
#include "memory.hpp"
#include "expression.hpp"
#include "constraint.hpp"
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/resource.h>
#include <unistd.h>
#include <fcntl.h>
namespace brain {
using Clock=chrono::steady_clock;
inline double ms(Clock::time_point t){return chrono::duration<double,milli>(Clock::now()-t).count();}
inline double rss(){
    rusage r{};getrusage(RUSAGE_SELF,&r);
#ifdef __APPLE__
    return r.ru_maxrss/1e6;
#else
    return r.ru_maxrss*1024./1e6;
#endif
}
constexpr int N=64,K=32;
using X=array<double,N>;
using Mat=array<X,N>;
struct Row{uint8_t label,bank;char topic[30],words[120],body[168];};
static_assert(sizeof(Row)==320);
struct Header{uint64_t magic,count;};
constexpr uint64_t magic=0x504c45524f4d4112ULL;
inline vector<string> words(string_view text){
    vector<string> out;string a;
    auto flush=[&](){
        if(a.size()>=2&&!Projector::ignored(a))out.push_back(a);
        a.clear();
    };
    for(unsigned char c:text){
        if(c>=128||isalnum(c)||c=='_')a+=char(tolower(c));else flush();
    }
    flush();return out;
}
inline Feature feature(string_view text){
    Feature v{};
    for(auto& w:words(text)){
        uint32_t h=hashword(w);
        for(auto& x:v){h^=h<<13;h^=h>>17;h^=h<<5;x+=(h&1)?1:-1;}
    }
    return v;
}
inline X encode(string_view text){
    X x{};
    for(auto& w:words(text)){
        uint32_t h=hashword(w);
        for(int k=0;k<4;k++){
            h=h*1664525u+1013904223u;
            x[h>>26]+=(h&1)?1:-1;
        }
    }
    double norm=sqrt(inner_product(x.begin(),x.end(),x.begin(),1e-12));
    for(auto& t:x)t/=norm;
    return x;
}
inline void build(string source,string path,size_t requested=0){
    ifstream f(source);string line;vector<Row> rows;map<string,int> classes;
    vector<Sig> codes;
    while(getline(f,line)){
        stringstream in(line);string bank,topic,keys,body;
        getline(in,bank,'\t');getline(in,topic,'\t');getline(in,keys,'\t');getline(in,body);
        Row row{};
        if(bank.size()!=1||string("EPMHC").find(bank)==string::npos||topic.empty()||keys.empty()||body.empty()||
           topic.size()>=sizeof row.topic||keys.size()>=sizeof row.words||body.size()>=sizeof row.body)
            throw invalid_argument("bad corpus row");
        int next=int(classes.size());
        row.label=classes.emplace(topic,next).first->second;
        if(classes.size()>K)throw invalid_argument("max 32 classes");
        row.bank=bank.front();strcpy(row.topic,topic.c_str());strcpy(row.words,keys.c_str());strcpy(row.body,body.c_str());
        rows.push_back(row);codes.push_back(signature(feature(keys)));
    }
    if(rows.size()<64)throw invalid_argument("need at least 64 rows");
    size_t n=requested?requested:rows.size();
    ofstream out(path,ios::binary);Header h{magic,n};out.write((char*)&h,sizeof h);
    for(size_t j=0;j<n;j++)out.write((char*)&codes[j%codes.size()],sizeof(Sig));
    for(size_t j=0;j<n;j++)out.write((char*)&rows[j%rows.size()],sizeof(Row));
    out.close();if(!out)throw runtime_error("crystal write");
}
struct MapFile{
    void* ptr=MAP_FAILED;size_t len=0,n=0;
    explicit MapFile(const string& path){
        int fd=open(path.c_str(),O_RDONLY);
        if(fd<0)throw runtime_error("missing crystal");
        struct stat st{};
        if(fstat(fd,&st)||st.st_size<int(sizeof(Header))){close(fd);throw runtime_error("crystal size");}
        len=st.st_size;ptr=mmap(nullptr,len,PROT_READ,MAP_PRIVATE,fd,0);close(fd);
        if(ptr==MAP_FAILED)throw runtime_error("mmap");
        Header h;memcpy(&h,ptr,sizeof h);n=h.count;
        if(h.magic!=magic||n<64||n>10000000||len!=sizeof(Header)+n*(sizeof(Sig)+sizeof(Row))){
            munmap(ptr,len);throw runtime_error("bad crystal");
        }
    }
    MapFile(const MapFile&)=delete;
    MapFile& operator=(const MapFile&)=delete;
    ~MapFile(){munmap(ptr,len);}
    Row get(size_t i)const{
        if(i>=n)throw out_of_range("row");
        Row row;memcpy(&row,(char*)ptr+sizeof(Header)+n*sizeof(Sig)+i*sizeof(Row),sizeof row);
        row.words[119]=row.body[167]=row.topic[29]=0;
        if(row.label>=K)throw runtime_error("bad label");
        return row;
    }
    vector<Row> nearest(const Feature& v)const{
        Sig q=signature(v);
        vector<Hit> heap;heap.reserve(64);
        const char* data=(char*)ptr+sizeof(Header);
        for(size_t i=0;i<n;i++){
            Sig s;memcpy(&s,data+64*i,64);
            Hit h{distance512(q,s),int(i)};
            if(heap.size()<64){heap.push_back(h);push_heap(heap.begin(),heap.end());}
            else if(h<heap.front()){pop_heap(heap.begin(),heap.end());heap.back()=h;push_heap(heap.begin(),heap.end());}
            if((i+1)%32768==0){
                auto* page=(char*)ptr+(i+1-32768)*64;
                madvise(page,32768*64,MADV_DONTNEED);
            }
        }
        sort_heap(heap.begin(),heap.end());
        vector<Row> result;result.reserve(64);
        for(auto h:heap)result.push_back(get(h.second));
        return result;
    }
};
inline Mat chol(const Mat& a){
    Mat l{};
    for(int i=0;i<N;i++)for(int j=0;j<=i;j++){
        double t=a[i][j];
        for(int k=0;k<j;k++)t-=l[i][k]*l[j][k];
        if(i==j&&!(t>0))throw runtime_error("non-positive Gram");
        l[i][j]=i==j?sqrt(t):t/l[j][j];
    }
    return l;
}
inline X solve(const Mat& l,X y){
    for(int i=0;i<N;i++){
        for(int j=0;j<i;j++)y[i]-=y[j]*l[i][j];
        y[i]/=l[i][i];
    }
    for(int i=N-1;i>=0;i--){
        for(int j=i+1;j<N;j++)y[i]-=y[j]*l[j][i];
        y[i]/=l[i][i];
    }
    return y;
}
struct Adapter{
    array<array<uint8_t,N/4>,K> trits{};
    array<double,K> scale{};
    explicit Adapter(span<const Row> docs){
        Mat g{};array<X,K> rhs{};
        for(int i=0;i<N;i++)g[i][i]=.35;
        for(auto& r:docs){
            X x=encode(r.words);
            for(int i=0;i<N;i++){
                rhs[r.label][i]+=x[i];
                for(int j=0;j<N;j++)g[i][j]+=x[i]*x[j];
            }
        }
        Mat l=chol(g),inv{};
        // Solve L Z = I, then L^T Y = Z with contiguous RHS lanes.
        Mat block{};
        for(int i=0;i<N;i++){
            block[i][i]=1;
            for(int j=0;j<i;j++)for(int k=0;k<N;k++)block[i][k]-=block[j][k]*l[i][j];
            for(double& x:block[i])x/=l[i][i];
        }
        for(int i=N-1;i>=0;i--){
            for(int j=i+1;j<N;j++)for(int k=0;k<N;k++)block[i][k]-=block[j][k]*l[j][i];
            for(int k=0;k<N;k++)inv[k][i]=(block[i][k]/=l[i][i]);
        }
        Mat u=chol(inv);
        for(int c=0;c<K;c++){
            if(none_of(rhs[c].begin(),rhs[c].end(),[](double x){return x!=0;}))continue;
            X w=solve(l,rhs[c]);
            double s=sqrt(inner_product(w.begin(),w.end(),w.begin(),0.)/N)*1.23;
            if(s==0)continue;
            scale[c]=s;
            for(int j=0;j<N;j++){
                int t=clamp(int(round(w[j]/s)),-1,1);
                trits[c][j/4]|=uint8_t((t+1)<<(2*(j%4)));
                double error=(w[j]-t*s)/u[j][j];
                for(int k=j;k<N;k++)w[k]-=error*u[k][j];
            }
        }
    }
    int predict(const X& x)const{
        int best=-1;double high=-1e30;
        for(int c=0;c<K;c++)if(scale[c]>0){
            double score=0;
            for(int j=0;j<N;j++){
                unsigned t=(trits[c][j/4]>>(2*(j%4)))&3;
                score+=t==0?-x[j]:t==2?x[j]:0.;
            }
            score*=scale[c];if(score>high){high=score;best=c;}
        }
        return best;
    }
};
}
namespace brain {
template<class Emit>string answer(const MapFile& db,string text,Emit emit){
    auto start=Clock::now();auto mark=text.find("\n---\n");
    string question=text.substr(0,mark);
    auto feat=feature(question);auto rows=db.nearest(feat);
    auto root=root8(feat.data());
    string banks;
    for(auto& row:rows)if(banks.find(char(row.bank))==string::npos)banks+=char(row.bank);
    emit("Top-64",root,banks,ms(start),0.,0.);
    Adapter local(rows);
    int id=local.predict(encode(question));
    auto duration=ms(start);emit("Ridge + GPTQ",root,banks,duration,0.,0.);
    logic::Result result{true,0,0,0,"Ограничения не заданы."};
    if(mark!=string::npos)result=logic::solve(text.substr(mark+5));
    emit("Проверка",root,banks,duration,result.tau,result.coherence);
    if(!result.consistent)return result.text+"\nВывод остановлен. Проверьте ограничения.";
    string out,seen,law,code;int matches=0;
    auto input=words(question);
    for(auto& row:rows)if(row.label==id){
        for(auto& w:words(row.words))matches+=count(input.begin(),input.end(),w);
        if(seen.find(char(row.bank))!=string::npos)continue;
        if(row.bank=='P')law=row.body;
        if(row.bank=='C')code=row.body;
        if(out.empty())out="Тема · "+string(row.topic);
        out+="\n["+string(1,row.bank)+"] "+string(row.body);seen+=char(row.bank);
    }
    if(!matches)return "Недостаточно данных в индексе.\n"+result.text;
    return calculate(question,law,code)+out+"\n\n"+result.text;
}
}
