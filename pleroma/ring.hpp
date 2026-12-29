#pragma once
#include "memory.hpp"
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/file.h>
#ifdef __APPLE__
#include <CommonCrypto/CommonDigest.h>
#else
#define OPENSSL_API_COMPAT 0x10100000L
#include <openssl/sha.h>
#endif

namespace ledger {
// Wire format is two consecutive 64-byte frames, little-endian only.
struct Packet{
    Sig signature{};
    uint32_t version=13;
    float tau=0,coherence=0;
    uint32_t support=0;
    uint64_t generation=0,reserved=0;
    array<unsigned char,32> checksum{};
    void seal(){
#ifdef __APPLE__
        CC_SHA256(this,96,checksum.data());
#else
        SHA256_CTX ctx;
        if(!SHA256_Init(&ctx)||!SHA256_Update(&ctx,this,96)||!SHA256_Final(checksum.data(),&ctx))
            throw runtime_error("SHA256 failed");
#endif
    }
    bool valid()const{
        if(version!=13||reserved!=0||support<2||support>256||!(coherence>.75f&&coherence<=1&&abs(tau)>0&&abs(tau)<=1))return false;
        Packet test=*this;test.seal();return checksum==test.checksum;
    }
};
static_assert(sizeof(Packet)==128 && offsetof(Packet,checksum)==96 && endian::native==endian::little);
struct Store{
    static constexpr int limit=4096,bytes=sizeof(Packet)*limit;
    int fd=-1;unsigned char* base=nullptr;
    explicit Store(const char* path){
        fd=open(path,O_RDWR|O_CREAT|O_CLOEXEC|O_NOFOLLOW,0600);
        if(fd<0)throw runtime_error("ledger open");
        struct stat st{};
        if(flock(fd,LOCK_EX|LOCK_NB)||fstat(fd,&st)||!S_ISREG(st.st_mode)||(st.st_size!=0&&st.st_size!=bytes)||ftruncate(fd,bytes)){
            close(fd);throw runtime_error("ledger size or lock");
        }
        auto p=mmap(nullptr,bytes,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
        if(p==MAP_FAILED){close(fd);throw runtime_error("ledger mmap");}
        base=(unsigned char*)p;
    }
    Store(const Store&)=delete;
    ~Store(){msync(base,bytes,MS_SYNC);munmap(base,bytes);close(fd);}
    Packet at(int i)const{Packet p;memcpy(&p,base+i*sizeof(Packet),sizeof p);return p;}
    bool insert(const Packet& p){
        if(!p.valid())return false;
        size_t start=p.signature[0]%limit;
        for(int j=0;j<limit;j++){
            int i=(start+j)%limit;auto old=at(i);
            if(old.version==0 || old.signature==p.signature){
                if(old.version!=0&&(!old.valid()||old.generation>=p.generation))return false;
                memcpy(base+i*sizeof(Packet),&p,sizeof p);return true;
            }
        }
        return false;
    }
};
// Bounded aggregation. The signed accumulator is inverted once per half-turn.
struct Cycle{
    array<float,256> evidence{};
    size_t used=0;int angle=0;
    float tau=0,C=0;
    bool push(float t){
        if(angle!=0||used>=evidence.size()||!isfinite(t)||abs(t)>1||t==0)return false;
        evidence[used++]=t;return true;
    }
    bool invert(){
        if(angle!=0)return false;
        angle=360;
        double sum=0,mass=0;
        for(size_t i=0;i<used;i++){evidence[i]=-evidence[i];sum-=evidence[i];mass+=abs(evidence[i]);}
        tau=used?float(sum/used):0;C=mass?float(abs(sum)/mass):0;
        return used>=2&&C>.75f&&abs(tau)>0;
    }
    bool commit(Store& db,const Sig& s,uint64_t serial){
        if(angle!=360||used<2||C<=.75f||tau==0)return false;
        Packet p;p.signature=s;p.tau=tau;p.coherence=C;p.support=used;p.generation=serial;p.seal();
        return db.insert(p);
    }
    void reset(){evidence.fill(0);used=0;angle=720;C=tau=0;}
    void start(){reset();angle=0;}
};
}
