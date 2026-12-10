unsigned long f(const unsigned char *p, unsigned long n){
  if(n==0) return ~0UL; unsigned long v=0;
  for(unsigned long i=0;i<n;i++){ unsigned c=p[i]-'0'; if(c>9) return ~0UL;
    unsigned long t; if(__builtin_mul_overflow(v,10UL,&t)||__builtin_add_overflow(t,(unsigned long)c,&v)) return ~0UL; }
  return v; }
