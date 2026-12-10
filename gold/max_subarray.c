long f(const long *a, unsigned long n){ long best=a[0], cur=a[0]; for(unsigned long i=1;i<n;i++){ cur = cur>0 ? cur+a[i] : a[i]; if(cur>best) best=cur; } return best; }
