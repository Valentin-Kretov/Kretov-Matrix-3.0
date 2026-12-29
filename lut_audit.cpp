#include "lut.hpp"
extern "C" int lut_probe(const lut::Input* x,const lut::Row* r){return lut::dot(*x,*r);}
