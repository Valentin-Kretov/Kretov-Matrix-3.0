#include <utility>
#include <sys/mman.h>
#include "engine.hpp"
#include "ring.hpp"
#ifdef __linux__
#include <sys/epoll.h>
#endif
#include "crystal.hpp"
#include <arpa/inet.h>
#include <sys/socket.h>
#ifndef MSG_NOSIGNAL
#define MSG_NOSIGNAL 0
#endif
#include <unistd.h>
#include <sys/wait.h>
// Public C ABI of libjson-c. Only the runtime shared object is needed.
extern "C"{
struct json_object;
json_object* json_tokener_parse(const char*);
json_object* json_object_object_get(const json_object*,const char*);
int json_object_put(json_object*);
int json_object_is_type(const json_object*,int);
const char* json_object_get_string(json_object*);
int json_object_get_string_len(const json_object*);
int json_object_get_boolean(const json_object*);
int json_object_get_int(const json_object*);
double json_object_get_double(const json_object*);
size_t json_object_array_length(const json_object*);
json_object* json_object_array_get_idx(const json_object*,size_t);
}
namespace {
using Json=json_object*;
void require(bool cond){if(!cond)throw runtime_error("invalid input");}
string field(Json o,const char* key){
    auto p=json_object_object_get(o,key);
    require(p && json_object_is_type(p,6));
    return string(json_object_get_string(p),json_object_get_string_len(p));
}
string quote(const string& s){
    string out="\"";
    for(unsigned char c:s){
        if(c=='"' || c=='\\')out+='\\';
        if(c<32){
            char u[8];snprintf(u,sizeof u,"\\u%04x",unsigned(c));out+=u;
        }else out+=char(c);
    }
    return out+'"';
}
string utf8(string& buf,bool finish){
    string out;
    size_t i=0;
    while(i<buf.size()){
        unsigned char c=buf[i];
        size_t n=c<128?1:c>=194 && c<224?2:c>=224 && c<240?3:c>=240 && c<=244?4:0;
        if(i+n>buf.size() && !finish)break;
        bool valid=n && i+n<=buf.size();
        for(size_t j=1;valid && j<n;j++)valid=((unsigned char)buf[i+j]&192)==128;
        if(valid && n>=3){
            unsigned char b=buf[i+1];
            valid=!(c==224 && b<160) && !(c==237 && b>=160) && !(c==240 && b<144) && !(c==244 && b>=144);
        }
        if(valid){out+=buf.substr(i,n);i+=n;}
        else{out+="\xef\xbf\xbd";++i;}
    }
    buf.erase(0,i);return out;
}
void sendall(int fd,string_view s){
    while(!s.empty()){
        ssize_t n=send(fd,s.data(),s.size(),MSG_NOSIGNAL);
        if(n<=0)throw runtime_error("socket write");
        s.remove_prefix(n);
    }
}
string request(int fd){
    string s;
    auto readmore=[&](){
        char b[8192];
        ssize_t n=recv(fd,b,sizeof b,0);require(n>0);s.append(b,n);
    };
    while(s.find("\r\n\r\n")==string::npos){require(s.size()<32768);readmore();}
    auto end=s.find("\r\n\r\n");
    sockaddr_in local{};socklen_t size=sizeof local;
    require(getsockname(fd,(sockaddr*)&local,&size)==0);
    string suffix=":"+to_string(ntohs(local.sin_port));
    string host,origin;
    istringstream headers(s.substr(0,end));
    string line;
    while(getline(headers,line)){
        if(!line.empty()&&line.back()=='\r')line.pop_back();
        for(char& c:line)c=char(tolower(static_cast<unsigned char>(c)));
        if(line.starts_with("host:")){require(host.empty());host=line.substr(line.find_first_not_of(" \t",5));}
        if(line.starts_with("origin:")){require(origin.empty());origin=line.substr(line.find_first_not_of(" \t",7));}
        require(!line.starts_with("sec-fetch-site: cross-site")||s.starts_with("GET "));
    }
    require(host=="127.0.0.1"+suffix||host=="localhost"+suffix);
    require(origin.empty()||origin=="http://"+host);
    for(string path:{"/","/manifest.webmanifest","/sw.js","/icon-192.png","/icon-512.png","/status"})
        if(s.starts_with("GET "+path+" HTTP/1."))return path;
    require(s.starts_with("POST /v1/chat/completions HTTP/1."));
    istringstream head(s.substr(0,end));
    string row;size_t len=0;
    while(getline(head,row)){
        for(auto& c:row)c=char(tolower((unsigned char)c));
        require(!row.starts_with("transfer-encoding:"));
        if(row.starts_with("content-length:")){
            require(!len);len=stoull(row.substr(15));
        }
    }
    require(len && len<=128*1024*1024);
    while(s.size()<end+4+len)readmore();
    require(s[end+4]!='/');
    return s.substr(end+4,len);
}
// No shell, no interpolation of client text in the executable or argv.
string worker(const string& mode,const string& input,function<void(string)> event){
    require(input.size()<=65535);
#if !defined(__linux__) || defined(__ANDROID__)
    if(mode=="solve")return "Доступно только в Linux с libseccomp.";
    auto cleanup=[](FILE* p){fclose(p);};unique_ptr<FILE,decltype(cleanup)> f(tmpfile(),cleanup);
#else
    auto cleanup=[](FILE* p){fclose(p);}; unique_ptr<FILE,decltype(cleanup)> f(fdopen(memfd_create("input",MFD_CLOEXEC),"w+"),cleanup);
#endif
    require(f && fwrite(input.data(),1,input.size(),f.get())==input.size());
    rewind(f.get());
    int p[2];require(pipe(p)==0);
    pid_t pid=fork();
    if(pid<0){close(p[0]);close(p[1]);require(false);}
    if(pid==0){
        dup2(fileno(f.get()),0);dup2(p[1],1);
        for(int file=3;file<1024;file++)close(file);
        alarm(7);
        execlp("python","python","-IS","analysis.py",mode.c_str(),nullptr);
        _exit(127);
    }
    close(p[1]);
    FILE* stream=fdopen(p[0],"r");string answer;
    char* line=nullptr;size_t cap=0;
    try{
        while(stream && getline(&line,&cap,stream)>0){
            string msg(line);if(msg.ends_with('\n'))msg.pop_back();
            unique_ptr<json_object,decltype(&json_object_put)> j(json_tokener_parse(msg.c_str()),json_object_put);
            require(bool(j));
            if(json_object_object_get(j.get(),"content"))answer=field(j.get(),"content");
            else event(msg);
        }
    }catch(...){
        free(line);if(stream)fclose(stream);else close(p[0]);
        kill(pid,SIGKILL);waitpid(pid,nullptr,0);throw;
    }
    free(line);if(stream)fclose(stream);else close(p[0]);
    int status=0;
    require(waitpid(pid,&status,0)==pid && status==0 && !answer.empty());
    return answer;
}
void respond(int fd,const BPE& b,const Model& m,bool& started){
    string body=request(fd);
    if(body.starts_with("/")){
        require(body=="/" || body=="/status" || body=="/manifest.webmanifest" || body=="/sw.js" || body=="/icon-192.png" || body=="/icon-512.png");
        string type="text/html; charset=utf-8",data;
        if(body=="/status"){
            type="application/json";data="{\"backend\":"+quote(simd::name)+",\"rss\":"+to_string(brain::rss())+"}";
        }else{
            if(body.ends_with(".png"))type="image/png";
            if(body=="/sw.js")type="text/javascript";
            if(body=="/manifest.webmanifest")type="application/manifest+json";
            data=file(body=="/"?"index.html":body.substr(1));
        }
        started=true;
        sendall(fd,"HTTP/1.1 200 OK\r\nCache-Control: no-cache\r\nContent-Type: "+type+"\r\nContent-Length: "+to_string(data.size())+"\r\nConnection: close\r\n\r\n"+data);
        return;
    }
    unique_ptr<json_object,decltype(&json_object_put)> root(json_tokener_parse(body.c_str()),json_object_put);
    require(root && json_object_is_type(root.get(),4));
    auto get=[&](const char* k){return json_object_object_get(root.get(),k);};
    auto msgs=get("messages");
    require(msgs && json_object_is_type(msgs,5) && json_object_array_length(msgs)>0);
    string prompt,last,context;
    for(size_t i=0;i<json_object_array_length(msgs);i++){
        auto item=json_object_array_get_idx(msgs,i);
        require(item && json_object_is_type(item,4));
        if(i)context+=last+"\n";
        last=field(item,"content");
        prompt+=field(item,"role")+": "+last+"\n";
    }
    auto mode=get("pleroma_mode")?field(root.get(),"pleroma_mode"):"generate";
    bool analysis=mode=="analyze" || mode=="solve";
    bool expert=mode=="jit"||mode=="sat"||mode=="consolidate";
    if(expert)require(last.size()<=32768);
    require(expert || analysis || mode=="generate" || mode=="numeric" || mode=="python");
    if(mode=="generate")prompt+="assistant: ";
    else prompt=std::move(context);
    if(mode=="python")prompt+=last;
    auto limit=get("max_completion_tokens");
    if(!limit)limit=get("max_tokens");
    int n=limit?json_object_get_int(limit):64;
    float temp=get("temperature")?json_object_get_double(get("temperature")):.75f;
    require(n>0 && n<=4096 && temp>=0 && temp<=2);
    bool stream=get("stream") && json_object_get_boolean(get("stream"));
    Tokens x=b.encode(prompt);
    Session s(m);s.feed(x);
    Tokens forced;
    if(mode=="numeric")forced=b.encode(s.facts.answer(last));
    if(mode=="python")forced=free_body(m,last,n,temp);
    int actual=mode=="generate"?n:min(n,int(forced.size()));
    string reason=actual<n?"\"stop\"":"\"length\"";
    auto now=to_string(time(nullptr));
    string base="{\"id\":\"chatcmpl-"+now+"\",\"created\":"+now+",\"model\":\"pleroma-13\",\"object\":\"chat.completion";
    string prefix=base+".chunk\",\"choices\":[{\"index\":0,\"delta\":";
    auto chunk=[&](string d,string reason){
        sendall(fd,"data: "+prefix+d+",\"finish_reason\":"+reason+"}]}\n\n");
    };
    started=true;
    if(stream){
        sendall(fd,"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nCache-Control: no-cache\r\nConnection: close\r\n\r\n");
        chunk("{\"role\":\"assistant\"}","null");
    }
    ledger::Cycle cycle;
    cycle.start();
    auto phase=[&](double rate,int width){
        if(!stream)return;
        string meta="{\"phase\":\"Цикл "+to_string(cycle.angle)+"°\",\"angle\":"+to_string(cycle.angle)+",\"rate\":"+to_string(rate)+",\"width\":"+to_string(width)+",\"rss\":"+to_string(brain::rss())+",\"backend\":"+quote(simd::name)+",\"domains\":[],\"tau\":"+to_string(cycle.tau)+",\"C\":"+to_string(cycle.C)+"}";
        chunk("{\"telemetry\":"+meta+"}","null");
    };
    phase(0,0);
    if(expert){
        auto telemetry=[&](string phase,int root,string banks,double elapsed,double tau,double c){
            if(c>.75 && tau!=0)cycle.push(float(tau));
            if(!stream)return;
            string payload="{\"phase\":"+quote(phase)+",\"backend\":"+quote(simd::name)+",\"rss\":"+to_string(brain::rss())+
                ",\"ms\":"+to_string(elapsed)+",\"tau\":"+to_string(tau)+",\"C\":"+to_string(c)+",\"root\":"+to_string(root)+",\"domains\":[";
            for(size_t j=0;j<banks.size();j++)payload+=(j?",":"")+quote(banks.substr(j,1));
            chunk("{\"telemetry\":"+payload+"]}}","null");
        };
        string result;
        try{
            if(mode=="consolidate"){
                istringstream input(last);
                string label;getline(input,label);
                float t;
                while(input>>t)if(!cycle.push(t))throw invalid_argument("invalid vote");
                if(!input.eof()||label.empty())throw invalid_argument("invalid label");
                bool ok=cycle.invert();phase(0,0);
                if(ok){
                    ledger::Store db("local.ledger");
                    auto key=signature(brain::feature(label));
                    ok=cycle.commit(db,key,uint64_t(time(nullptr)));
                }
                result=ok?"Сигнатура сохранена в local.ledger":"Запись отклонена или уже существует";
            }else if(mode=="jit"){
                static const brain::MapFile db("data/crystal.bin");
                result=brain::answer(db,last,telemetry);
            }else{
                auto a=logic::solve(last);
                telemetry("SAT",-1,"",0,a.tau,a.coherence);result=a.text;
            }
        }catch(const exception& e){result=string("Ошибка: ")+e.what();}
        forced=b.encode(result);actual=min(n,int(forced.size()));
        reason=actual<int(forced.size())?"\"length\"":"\"stop\"";x=b.encode(prompt+last);
    }
    if(analysis){
        auto result=worker(mode,mode=="solve"?last:prompt+last,[&](string telemetry){
            if(stream)chunk("{\"telemetry\":"+telemetry+"}","null");
        });
        forced=b.encode(result);actual=min(n,int(forced.size()));
        reason=actual<int(forced.size())?"\"length\"":"\"stop\"";
        x=b.encode(prompt+last);
    }
    string pending,all;
    auto deliver=[&](bool finish){
        string delta=utf8(pending,finish);
        if(delta.empty())return;
        if(stream)chunk("{\"content\":"+quote(delta)+"}","null");
        else all+=delta;
    };
    auto emit=[&](Id id){pending+=b.words[id];deliver(false);};
    double rate=0;int width=0;
    if(mode=="generate"&&temp==0){
        int left=n;array<Id,16> ids;
        while(left>0){
            auto start=brain::Clock::now();
            width=s.burst(span<Id>(ids.data(),min(left,16)));
            rate=1000.*width/max(.000001,brain::ms(start));
            phase(rate,width);
            for(int j=0;j<width;j++)emit(ids[j]);
            left-=width;
        }
    }
    else if(mode=="generate")s.generate(n,temp,emit);
    else for(int i=0;i<actual;i++)emit(forced[i]);
    deliver(true);
    cycle.invert();phase(rate,width);cycle.reset();phase(rate,width);
    if(stream){
        chunk("{}",reason);sendall(fd,"data: [DONE]\n\n");
    }else{
        string reply=base+"\",\"choices\":[{\"index\":0,\"message\":{\"role\":\"assistant\",\"content\":"+quote(all)+"},\"finish_reason\":"+reason+"}],\"usage\":{\"prompt_tokens\":"+to_string(x.size()+(mode=="numeric"?b.encode(last).size():0))+",\"completion_tokens\":"+to_string(actual)+",\"total_tokens\":"+to_string(actual+x.size()+(mode=="numeric"?b.encode(last).size():0))+"}}";
        sendall(fd,"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: "+to_string(reply.size())+"\r\nConnection: close\r\n\r\n"+reply);
    }
}
void serve(int port,const BPE& b,const Model& m){
    require(port>0 && port<=65535);
    signal(SIGPIPE,SIG_IGN);
    int listener=socket(AF_INET,SOCK_STREAM,0);require(listener>=0);
    int one=1;setsockopt(listener,SOL_SOCKET,SO_REUSEADDR,&one,sizeof one);
    sockaddr_in addr{};addr.sin_family=AF_INET;addr.sin_port=htons(port);addr.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
    require(::bind(listener,reinterpret_cast<sockaddr*>(&addr),static_cast<socklen_t>(sizeof addr))==0 && listen(listener,16)==0);
    cerr<<"127.0.0.1:"<<port<<endl;
#ifdef __linux__
    int events=epoll_create1(EPOLL_CLOEXEC);require(events>=0);
    epoll_event event{};event.events=EPOLLIN;event.data.fd=listener;
    require(epoll_ctl(events,EPOLL_CTL_ADD,listener,&event)==0);
#endif
    for(;;){
#ifdef __linux__
        int wake=epoll_wait(events,&event,1,-1);
        if(wake<0&&errno==EINTR)continue;
        require(wake==1);
#endif
        int fd=accept(listener,nullptr,nullptr);
        if(fd<0){if(errno==EINTR)continue;throw runtime_error("accept");}
        timeval tv{30,0};
        for(int opt:{SO_RCVTIMEO,SO_SNDTIMEO})setsockopt(fd,SOL_SOCKET,opt,&tv,sizeof tv);
        bool started=false;
        try{respond(fd,b,m,started);}
        catch(const exception&){
            const char msg[]="HTTP/1.1 400 Bad Request\r\nConnection: close\r\nContent-Length: 0\r\n\r\n";
            if(!started)send(fd,msg,sizeof(msg)-1,MSG_NOSIGNAL);
        }
        close(fd);
    }
}
}
int main(int argc,char** argv){
    try{
        BPE b;Model m;
        if(argc>1 && string(argv[1])=="serve"){serve(argc>2?stoi(argv[2]):8080,b,m);return 0;}
        if(argc>1 && (string(argv[1])=="ask" || string(argv[1])=="code")){
            Session s(m);string input(istreambuf_iterator<char>(cin),{});
            s.feed(b.encode(input));
            if(string(argv[1])=="ask"){
                require(argc==3);
                s.feed(b.encode("\n"));cout<<s.facts.answer(argv[2])<<endl;
            }else cout<<b.decode(free_body(m,input,48,0));
            return 0;
        }
        int n=argc>1?stoi(argv[1]):64;
        float temp=argc>2?stof(argv[2]):.75f;
        require(n>=0 && n<=65536 && temp>=0 && temp<=2);
        Session session(m);
        string text(istreambuf_iterator<char>(cin),{});
        session.feed(b.encode(text));
        if(!formals(text).empty()){cout<<b.decode(free_body(m,text,n,temp));return 0;}
        session.generate(n,temp,[&](Id id){cout<<b.words[id]<<flush;});
    }catch(const exception& e){cerr<<e.what()<<endl;return 1;}
}
