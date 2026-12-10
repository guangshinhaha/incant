unsigned long f(unsigned long *a, unsigned long n){ if(n==0) return 0; unsigned long k=1; for(unsigned long i=1;i<n;i++) if(a[i]!=a[k-1]) a[k++]=a[i]; return k; }
