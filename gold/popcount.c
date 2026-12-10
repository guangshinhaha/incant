unsigned long f(unsigned long x){ unsigned long c=0; while(x){ x&=x-1; c++; } return c; }
