unsigned long f(unsigned long *a, unsigned long n){
  if(n<2) return 0;
  for(long s=(long)n/2-1; s>=0; s--){ long r=s; for(;;){ long c=2*r+1; if(c>=(long)n) break; if(c+1<(long)n && a[c+1]>a[c]) c++; if(a[r]>=a[c]) break; unsigned long t=a[r]; a[r]=a[c]; a[c]=t; r=c; } }
  for(long e=(long)n-1; e>0; e--){ unsigned long t=a[0]; a[0]=a[e]; a[e]=t; long r=0; for(;;){ long c=2*r+1; if(c>=e) break; if(c+1<e && a[c+1]>a[c]) c++; if(a[r]>=a[c]) break; t=a[r]; a[r]=a[c]; a[c]=t; r=c; } }
  return 0; }
