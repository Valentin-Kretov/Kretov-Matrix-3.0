#pragma once
#include "bpe.hpp"
namespace brain {
// Only the arithmetic grammar used in the tagged physical relations is accepted.
class Expr {
    string_view input;
    double x,y;
    bool take(string_view token){
        if(!input.starts_with(token))return false;
        input.remove_prefix(token.size());return true;
    }
    double atom(){
        if(take("(")){
            double a=add();
            if(!take(")"))throw invalid_argument("missing )");
            return a;
        }
        if(take("x"))return x;
        if(take("y"))return y;
        size_t count=0;
        while(count<input.size() && (isdigit((unsigned char)input[count])||input[count]=='.'))++count;
        if(count==0)throw invalid_argument("formula");
        size_t n;auto a=stod(string(input.substr(0,count)),&n);
        if(n!=count)throw invalid_argument("constant");
        input.remove_prefix(n);return a;
    }
    double product(){
        double a=atom();
        while(!input.empty()){
            if(take("**0.5"))a=sqrt(a);
            else if(take("*"))a*=atom();
            else if(take("/"))a/=atom();
            else break;
        }
        return a;
    }
    double add(){
        double a=product();
        while(take("+"))a+=product();
        return a;
    }
public:
    Expr(string_view v,double first,double second):input(v),x(first),y(second){}
    double run(){
        double a=add();
        if(!isfinite(a)||!input.empty())throw invalid_argument("invalid formula");
        return a;
    }
};
inline optional<double> parameter(const string& s,string_view key){
    size_t i=s.find(key);
    if(i==string::npos)return nullopt;
    size_t n=0;i+=key.size();
    double v=stod(s.substr(i),&n);
    if(!isfinite(v)||v<=0||v>1e12||
       (i+n<s.size()&&!isspace((unsigned char)s[i+n])&&s[i+n]!=','))throw invalid_argument("expected positive number");
    return v;
}
inline string calculate(const string& q,const string& law,const string& check){
    auto x=parameter(q,"x="),y=parameter(q,"y=");
    if(!x&&!y)return "";
    auto a=law.find(" = "),b=law.rfind(" [");
    if(a==string::npos||b==string::npos||a+3>=b)return "Формула отсутствует.";
    string expr=law.substr(a+3,b-a-3);
    if(!x||(!y&&expr.find('y')!=string::npos))return "Укажите необходимые параметры x= и y=.";
    if(!check.ends_with("return "+expr))return "Нет подтверждения формулы из банка C.";
    double value=Expr(expr,*x,y.value_or(1)).run();
    ostringstream s;s<<setprecision(10)<<"Результат · "<<value<<law.substr(b)<<"\n";
    return s.str();
}
}
