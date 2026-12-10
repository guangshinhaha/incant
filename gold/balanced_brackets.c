unsigned long f(const unsigned char *p, unsigned long n){ unsigned char st[2048]; unsigned long sp=0;
  for(unsigned long i=0;i<n;i++){ unsigned char c=p[i];
    if(c=='('){ if(sp>=2048) return 0; st[sp++]=')'; } else if(c=='['){ if(sp>=2048) return 0; st[sp++]=']'; }
    else { if(sp==0||st[--sp]!=c) return 0; } }
  return sp==0; }
