unsigned long f(const unsigned char *p, unsigned long n){ unsigned long a=1,b=0; for(unsigned long i=0;i<n;i++){ a=(a+p[i])%65521; b=(b+a)%65521; } return (b<<16)|a; }
