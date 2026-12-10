unsigned long f(const unsigned long *xs, unsigned long n){
  unsigned long *tab;
  __asm__ volatile("sub sp, sp, #0x6000\n\tmov %0, sp" : "=r"(tab) :: "memory");
  volatile unsigned char *used = (volatile unsigned char *)tab + 16384;
  for(unsigned long i=0;i<2048;i++) used[i]=0;
  unsigned long cnt=0;
  for(unsigned long i=0;i<n;i++){ unsigned long v=xs[i]; unsigned long h=(((v ^ (v>>32)) * 2654435761UL) >> 7) & 2047;
    for(;;){ if(!used[h]){ used[h]=1; tab[h]=v; cnt++; break; } if(tab[h]==v) break; h=(h+1)&2047; } }
  __asm__ volatile("add sp, sp, #0x6000" ::: "memory");
  return cnt; }
