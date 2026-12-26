#include "Vkretov_npu_cell.h"
#include <iostream>
#include <cstdint>
int main(){
 Vkretov_npu_cell dut;
 unsigned r,l,e,b,n=0; uint64_t a,y;
 while(std::cin>>r>>l>>e>>a>>y>>b){
  dut.rst=r;dut.load=l;dut.en=e;dut.din=a;
  dut.clk=0;dut.eval();dut.clk=1;dut.eval();
  if(dut.q!=y||dut.bad_load!=b){std::cerr<<"Mismatch at cycle "<<n<<" expected "<<y<<" got "<<dut.q<<"\n";return 1;}
  ++n;
 }
 dut.final(); std::cout<<n<<"\n";
}
