#pragma once
#include "base.hpp"
using Feature=array<float,128>;
static uint32_t hashword(string_view w){
    uint32_t h=2166136261u;
    for(unsigned char c:w)h=(h^tolower(c))*16777619u;
    return h;
}
static vector<string> terms(string_view text){
    vector<string> out;
    size_t i=0;
    while(i<text.size()){
        if(BPE::kind(text[i])!=2){i++;continue;}
        size_t a=i++;
        while(i<text.size() && BPE::kind(text[i])==2)i++;
        out.emplace_back(text.substr(a,i-a));
    }
    return out;
}
struct Projector{
    unordered_map<uint32_t,Feature> words;
    unordered_map<uint32_t,float> rarity;
    Feature prose{},noise{},question{};
    explicit Projector(int){
        ifstream f("dual.bin",ios::binary);
        uint32_t n=0;
        if(!f.read((char*)&n,4)||n>16384)throw runtime_error("dual header");
        vector<uint32_t> ids(n);
        f.read((char*)ids.data(),4*n);
        for(auto h:ids)f.read((char*)words[h].data(),sizeof(Feature));
        f.read((char*)prose.data(),sizeof(Feature));
        if(!f.read((char*)noise.data(),sizeof(Feature)))throw runtime_error("dual weights");
        if(!f.read((char*)question.data(),sizeof(Feature)))throw runtime_error("missing query weights");
        for(auto h:ids)if(!f.read((char*)&rarity[h],4))throw runtime_error("missing rarity");
    }
    static bool ignored(const string& w){
        static const unordered_set<string> stop={"the","is","a","what","how","of","in","an","to","which","for","are","does","many","much","was","can","did","it","at","by","on","with","that","and","find","report","please","give","me","number","value","list","has","during","last","long","stored","contains","contain"};
        return stop.count(w);
    }
    Feature embed(const vector<string>& input,int role=0)const{
        Feature x{},other{};
        int seen=0;float evidence=0;
        for(auto w:input){
            for(auto& c:w)c=tolower((unsigned char)c);
            if(w.empty() || isdigit((unsigned char)w[0]) || ignored(w))continue;
            uint32_t h=hashword(w);
            auto it=words.find(h);
            if(it==words.end() && w.size()>3 && w.back()=='s')
                it=words.find(hashword(string_view(w).substr(0,w.size()-1)));
            if(it!=words.end()){
                ++seen;evidence+=rarity.at(it->first);
                for(int j=0;j<128;j++)x[j]+=it->second[j];
            }else{
                for(auto& a:other){
                    h^=h<<13;h^=h>>17;h^=h<<5;
                    a+=(h&1)?.08838835f:-.08838835f;
                }
            }
        }
        for(int i=0;i<128;i++){
            if(!seen)x[i]=other[i];
            else{
                x[i]+=.09f*other[i];
                x[i]+=role==0?question[i]:role==1 && evidence>=.8f?prose[i]:noise[i];
            }
        }
        if(seen){
            float len=sqrtf(inner_product(x.begin(),x.end(),x.begin(),1e-12f));
            x[127]=len*(role==0?.9f:role==1?clamp(evidence-.8f,-.8f,.9f):-.9f);
        }
        float inv=1/sqrtf(inner_product(x.begin(),x.end(),x.begin(),1e-12f));
        for(auto& a:x)a*=inv;
        return x;
    }
};
// Exact nearest point of the 240-root shell, with deterministic tie breaking.
// IDs 0..111 enumerate two signed unit entries; 112..239 encode even sign masks.
int root8(const float* x){
    int a=0,b=1,small=0,mask=0;
    if(abs(x[b])>abs(x[a]))swap(a,b);
    float sum=0;
    for(int i=0;i<8;i++){
        float y=abs(x[i]);sum+=y;
        if(x[i]<0)mask|=1<<i;
        if(y<abs(x[small]))small=i;
        if(i>=2){
            if(y>abs(x[a])){b=a;a=i;}
            else if(y>abs(x[b]))b=i;
        }
    }
    if(popcount(unsigned(mask))%2){mask^=1<<small;sum-=2*abs(x[small]);}
    if(.5f*sum>abs(x[a])+abs(x[b]))return 112+(mask>>1);
    if(a>b)swap(a,b);
    return 4*(a*(15-a)/2+b-a-1)+2*(x[a]<0)+(x[b]<0);
}
// Preserve root angles better than the Hamming distance between ordinal IDs.
const array<uint8_t,240>& root_bits(){
    static const auto lut=[](){
        array<uint8_t,240> a{};
        auto store=[&](float* x){
            int id=root8(x);
            for(int j=0;j<8;j++){
                float dot=0;
                for(int l=0;l<8;l++)dot+=x[l]*cosf((l+.5f)*(j+.5f)*.3926990817f);
                if(dot>0)a[id]|=1<<j;
            }
        };
        for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)for(int u:{-1,1})for(int w:{-1,1}){
            float x[8]{};x[i]=u;x[j]=w;store(x);
        }
        for(unsigned i=0;i<256;i++)if(popcount(i)%2==0){
            float x[8];for(int j=0;j<8;j++)x[j]=i&(1<<j)?-.5f:.5f;
            store(x);
        }
        return a;
    }();
    return lut;
}
Sig signature(const Feature& v){
    // Eight fixed permutations of two banks of 64 coordinates.
    static const auto perm=[](){
        array<array<int,64>,8> p{};
        mt19937 gen(27);
        for(auto& a:p){iota(a.begin(),a.end(),0);for(int i=63;i>0;i--)swap(a[i],a[gen()%(i+1)]);}
        return p;
    }();
    Sig s{};
    for(int j=0;j<8;j++)for(int k=0;k<8;k++){
        float x[8];for(int i=0;i<8;i++)x[i]=v[64*(j%2)+perm[j][8*k+i]];
        s[j]|=uint64_t(root_bits()[root8(x)])<<(8*k);
    }
    return s;
}
struct Keys{
    array<uint8_t,7> packed{};
    uint16_t get(int slot)const{
        uint64_t bits=0;memcpy(&bits,packed.data(),7);
        return (bits>>(slot*11))&2047;
    }
    void set(int slot,uint16_t id){
        uint64_t bits=0;memcpy(&bits,packed.data(),7);
        int shift=slot*11;
        bits=(bits&~(uint64_t(2047)<<shift))|(uint64_t(id)<<shift);
        memcpy(packed.data(),&bits,7);
    }
    bool has(uint16_t t)const{
        for(int i=0;i<5;i++)if(get(i)==t)return true;
        return false;
    }
};
Keys salient(const vector<string>& words){
    Keys keys{};int n=0;uint16_t named=0;
    for(auto w:words){
        bool title=!w.empty() && isupper((unsigned char)w.front());
        for(char& c:w)c=tolower((unsigned char)c);
        if(w.empty()||isdigit((unsigned char)w.front())||Projector::ignored(w))continue;
        uint16_t token=1+hashword(w)%2047;
        keys.set(min(n++,4),token);
        if(title)named=token;
    }
    if(named && !keys.has(named))keys.set(3,named);
    return keys;
}
int domain(string_view line,bool code){
    if(line.starts_with("[P]"))return 1;
    if(line.starts_with("[M]"))return 2;
    if(line.starts_with("[H]"))return 3;
    if(line.starts_with("[C]"))return 4;
    if(line.starts_with("[E]"))return 0;
    return code?4:0;
}
int tagmask(string_view& s){
    if(s.size()>=3 && s[0]=='[' && s[2]==']' && string_view("EPMHC").find(s[1])!=string_view::npos){
        int mask=1<<domain(s,false);s.remove_prefix(3);return mask;
    }
    return 31;
}
struct Semantic{
    static constexpr int limit=1048576;
    struct Value{uint64_t number;array<int8_t,128> v;Keys keys;uint8_t bank;};
    static_assert(sizeof(Value)==144);
    vector<Sig> codes;
    // Fixed pages avoid deque metadata and peak RSS during growth.
    struct Pages{
        array<unique_ptr<Value[]>,1024> page;
        Value& operator[](int i){
            if(!page[i>>10])page[i>>10]=make_unique<Value[]>(1024);
            return page[i>>10][i&1023];
        }
        const Value& operator[](int i)const{return page[i>>10][i&1023];}
    } values;
    uint64_t writes=0;
    Semantic(){codes.reserve(limit);}
    void add(const Feature& v,uint64_t value,Keys keys={},int bank=0){
        int id=writes++%limit;
        if(id==int(codes.size()))codes.emplace_back();
        codes[id]=signature(v);
        auto& dst=values[id];dst.number=value;dst.keys=keys;dst.bank=bank;
        for(int i=0;i<128;i++)dst.v[i]=lrintf(clamp(v[i],-1.f,1.f)*127.f);
    }
    static float dot(const Feature& a,const Value& b){
        float lanes[16]{};
        for(int i=0;i<128;i++)lanes[i%16]+=a[i]*b.v[i];
        return accumulate(lanes,lanes+16,0.f)/127.f;
    }
    vector<Hit> search(const Feature& v,int k=128,int mask=31)const{
        auto q=signature(v);
        vector<uint16_t> dist(codes.size(),513);
        int histogram[513]{};
        for(size_t i=0;i<codes.size();i++){
            if(mask!=31 && !(mask&(1<<values[i].bank)))continue;
            int d=distance512(q,codes[i]);dist[i]=d;histogram[d]++;
        }
        int cutoff=0,remain=k;
        while(cutoff<512 && remain>histogram[cutoff])remain-=histogram[cutoff++];
        vector<Hit> best;best.reserve(k);
        for(int i=0;i<int(codes.size());i++)
            if(dist[i]<cutoff || (dist[i]==cutoff && remain-->0))best.emplace_back(dist[i],i);
        sort(best.begin(),best.end());
        return best;
    }
    // MaxSim for a sparse one-hot vocabulary of 2047 token buckets.
    static float late(Keys q,Keys d){
        float score=0;
        for(int i=0;i<5;i++){
            uint16_t t=q.get(i);
            if(t && d.has(t))score+=1;
        }
        return score;
    }
    optional<uint64_t> rerank(const Feature& v,const vector<Hit>& hits,Keys keys={})const{
        vector<pair<float,int>> order;
        for(auto h:hits)order.emplace_back(-dot(v,values[h.second]),h.second);
        int n=min(16,int(order.size()));
        partial_sort(order.begin(),order.begin()+n,order.end());
        float best=-1;optional<uint64_t> number;
        for(int j=0;j<n;j++){
            auto [neg,i]=order[j];
            if(-neg<.4f)continue;
            auto& obj=values[i];
            float score=-neg+.28f*late(keys,obj.keys);
            if(score>best){best=score;number=obj.number;}
        }
        return number;
    }
    optional<uint64_t> read(const Feature& v,Keys keys={},int mask=31)const{return rerank(v,search(v,128,mask),keys);}
};
static optional<uint64_t> integer(string_view w){
    uint64_t x=0;
    auto r=from_chars(w.data(),w.data()+w.size(),x);
    if(r.ec==errc() && r.ptr==w.data()+w.size())return x;
    return nullopt;
}
struct Facts{
    const Projector& encoder;
    Semantic index;
    // Unit keys use an identifier hash. At beta=1 each column is replaced
    // by v via S[:,j] += (v - S[:,j]) over the unsigned integer ring.
    struct Binding{uint32_t key=0;uint64_t val=0;bool valid=false;};
    vector<Binding> delta=vector<Binding>(1<<17);
    size_t home(uint32_t key)const{return (key%32768)*4;}
    Binding& reserve(uint32_t key){
        auto start=home(key);
        for(unsigned j=0;j<4;j++)if(delta[start+j].key==key)return delta[start+j];
        for(unsigned j=0;j<4;j++)if(!delta[start+j].valid)return delta[start+j];
        return delta[start+(key>>30)];
    }
    string line;
    explicit Facts(const Projector& p):encoder(p){}
    optional<uint64_t> lookup(const string& name)const{
        uint32_t key=hashword(name);
        for(unsigned j=0;j<4;j++){
            const auto& b=delta[home(key)+j];
            if(b.valid && key==b.key)return b.val;
        }
        return nullopt;
    }
    void commit(){
        auto pos=line.find('=');
        if(pos!=string::npos && pos+1<line.size() && line[pos+1]!='='){
            auto lhs=terms(string_view(line).substr(0,pos));
            auto rhs=terms(string_view(line).substr(pos+1));
            if(lhs.size()==1 && !isdigit((unsigned char)lhs[0][0])){
                uint32_t key=hashword(lhs[0]);
                auto& b=reserve(key);
                optional<uint64_t> value;
                if(rhs.size()==1){
                    value=integer(rhs[0]);
                    if(!value)value=lookup(rhs[0]);
                }
                b.valid=value.has_value();b.key=key;
                if(value)b.val+=*value-b.val;
                return;
            }
        }
        if(none_of(line.begin(),line.end(),[](unsigned char c){return c>='0'&&c<='9';}))return;
        string_view body=line;int mask=tagmask(body);auto w=terms(body);
        if(w.size()<2)return;
        for(auto& t:w)if(auto n=integer(t)){
            bool source=line.find_first_of("()[]{}=_:#%+*`<>~")!=string::npos || w.size()<4 || isdigit((unsigned char)w.front()[0]);
            index.add(encoder.embed(w,(mask!=31?mask==16:source)?2:1),*n,salient(w),domain(line,source));
            break;
        }
    }
    void push(const string& piece){
        if(piece.size()==1 && (piece[0]=='\n' || piece[0]==';')){
            commit();line.clear();
        }else if(line.size()<512)line+=piece;
    }
    string answer(string_view query)const{
        int mask=tagmask(query);auto words=terms(query);
        vector<string> group;
        string out;
        auto resolve=[&](){
            optional<uint64_t> num;
            vector<string> names;
            for(auto w:group){
                for(auto& c:w)c=tolower((unsigned char)c);
                if(!Projector::ignored(w))names.push_back(w);
            }
            if(mask==31 && names.size()==1)num=lookup(names.front());
            if(!num)num=index.read(encoder.embed(group),salient(group),mask);
            if(!out.empty())out+=", ";
            out+=num?to_string(*num):"unknown";
            group.clear();
        };
        for(auto& w:words){
            if(w=="and" && !group.empty())resolve();
            else group.push_back(w);
        }
        if(!group.empty())resolve();
        return out;
    }
};
