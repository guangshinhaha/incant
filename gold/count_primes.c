unsigned long f(unsigned long n){ unsigned long c=0; for(unsigned long k=2;k<n;k++){ int p=1; for(unsigned long d=2;d*d<=k;d++) if(k%d==0){p=0;break;} c+=p; } return c; }
