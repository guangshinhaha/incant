unsigned long f(unsigned long *a, unsigned long n){ for(unsigned long i=1;i<n;i++){ unsigned long v=a[i], j=i; while(j>0 && a[j-1]>v){ a[j]=a[j-1]; j--; } a[j]=v; } return 0; }
