unsigned long f(const unsigned char *p, unsigned long n){ unsigned long h=0xcbf29ce484222325UL; for(unsigned long i=0;i<n;i++){ h^=p[i]; h*=0x100000001b3UL; } return h; }
