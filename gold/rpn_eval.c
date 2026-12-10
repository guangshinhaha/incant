unsigned long f(const unsigned char *p, unsigned long n){ unsigned long st[128]; long sp=0;
  for(unsigned long i=0;i<n;i++){ unsigned c=p[i];
    if(c-'0'<=9){ st[sp++]=c-'0'; }
    else if(c==' '){}
    else if(c=='+'||c=='-'||c=='*'){ if(sp<2) return 1UL<<63; unsigned long b=st[--sp], a=st[--sp]; st[sp++]= c=='+'?a+b : c=='-'?a-b : a*b; }
    else return 1UL<<63; }
  return sp==1 ? st[0] : 1UL<<63; }
