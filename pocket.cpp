#include "crystal.hpp"
using namespace brain;
int main(int argc,char** argv){
    try{
        if(argc>1&&string(argv[1])=="build"){
            build("data/knowledge.tsv",argc>2?argv[2]:"data/crystal.bin",argc>3?stoul(argv[3]):0);return 0;
        }
        if(argc>1&&string(argv[1])=="sat"){
            string text(istreambuf_iterator<char>(cin),{});
            cout<<logic::solve(text).text<<endl;return 0;
        }
        if(argc>1&&string(argv[1])=="capacity"){
            for(int i=0;i<11;i++){
                auto t=Clock::now();MapFile db("tmp/million.bin");double open=ms(t);
                t=Clock::now();auto rows=db.nearest(feature("circuit current"));
                double scan=ms(t);
                cout<<db.n<<' '<<open<<' '<<scan<<' '<<rss()<<' '<<rows.front().topic<<endl;
            }
            return 0;
        }
        MapFile db("data/crystal.bin");
        if(argc>1&&string(argv[1])=="test"){
            assert(logic::solve("a=1;a->b;b=-1").count==0);
            assert(logic::solve("a=1;a->b;b+c=0").text.find("c = -1")!=string::npos);
            assert(logic::solve("a+b=0").count==3);
            assert(logic::solve("a=1;b=a;a&b->c;c->d;d!=a").count==0);
            assert(logic::solve("p=1;q=-1;p+q=r;r>=q;r<=p;p|q->s").count==1);
            vector<Row> base,all;
            array<string,K> name;
            for(size_t i=0;i<db.n;i++){
                auto r=db.get(i);if(r.label<12)base.push_back(r);all.push_back(r);name[r.label]=r.topic;
            }
            Adapter prior(base),global(all);
            ifstream input("data/questions.tsv");string line;
            while(getline(input,line)){
                stringstream ss(line);string split,truth,q;
                getline(ss,split,'\t');getline(ss,truth,'\t');getline(ss,q);
                auto t=Clock::now();
                auto rows=db.nearest(feature(q));
                auto x=encode(q);double search=ms(t);
                Adapter local(rows);int label=local.predict(x);
                double total=ms(t);
                array<int,K> vote{};for(auto& r:rows)vote[r.label]++;
                cout<<split<<'\t'<<truth<<'\t'<<name[prior.predict(x)]<<'\t'<<name[global.predict(x)]<<'\t'<<rows.front().topic<<'\t'<<name[max_element(vote.begin(),vote.end())-vote.begin()]<<'\t'<<name[label]<<'\t'<<search<<'\t'<<total<<'\t'<<q<<'\n';
            }
            return 0;
        }
        string question(istreambuf_iterator<char>(cin),{});
        cout<<answer(db,question,[](auto&&...){})<<endl;
    }catch(const exception& e){cerr<<e.what()<<endl;return 1;}
}
