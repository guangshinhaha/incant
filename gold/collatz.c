unsigned long f(unsigned long n){ unsigned long s=0; while(n!=1){ n=(n&1)?3*n+1:n>>1; s++; } return s; }
