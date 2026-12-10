unsigned long f(const unsigned char *a, unsigned long n, const unsigned char *b, unsigned long m){
  volatile unsigned long rows[2][65]; 
  for(unsigned long j=0;j<=m;j++) rows[0][j]=j;
  for(unsigned long i=1;i<=n;i++){ unsigned long cur=i&1, prv=cur^1; rows[cur][0]=i;
    for(unsigned long j=1;j<=m;j++){ unsigned long x=rows[prv][j]+1, y=rows[cur][j-1]+1, z=rows[prv][j-1]+(a[i-1]!=b[j-1]); unsigned long mn=x<y?x:y; rows[cur][j]= mn<z?mn:z; } }
  return rows[n&1][m]; }
