unsigned long f(unsigned long n){
  unsigned long all=(1UL<<n)-1, count=0, cols[16], ld[16], rd[16], av[16]; long row=0;
  cols[0]=ld[0]=rd[0]=0; av[0]=all;
  while(row>=0){
    if(av[row]==0){ row--; continue; }
    unsigned long bit=av[row] & -av[row]; av[row]^=bit;
    if(row==(long)n-1){ count++; continue; }
    cols[row+1]=cols[row]|bit; ld[row+1]=((ld[row]|bit)<<1)&all; rd[row+1]=(rd[row]|bit)>>1;
    row++; av[row]=all & ~(cols[row]|ld[row]|rd[row]);
  }
  return count;
}
