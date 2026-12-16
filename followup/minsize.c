// Exact smallest program size (node count) for every one of the 65,536 functions of 4 inputs, in LogicCircDSL's own operators.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static uint8_t sz[65536];static uint16_t *L[64];static int n[64];static int tot;
static void put(int f,int s){if(!sz[f]){sz[f]=s;L[s][n[s]++]=f;tot++;}}
int main(){for(int i=0;i<64;i++)L[i]=malloc(65536*2);int v[4]={0,0,0,0};for(int i=0;i<16;i++)for(int j=0;j<4;j++)if(i>>(3-j)&1)v[j]|=1<<i;
 for(int j=0;j<4;j++)put(v[j],1);put(0,1);put(65535,1);
 for(int s=2;s<60&&tot<65536;s++){for(int i=0;i<n[s-1];i++)put(65535^L[s-1][i],s);
  for(int a=1;a<s-1;a++){int b=s-1-a;for(int i=0;i<n[a];i++)for(int j=0;j<n[b];j++){int x=L[a][i],y=L[b][j];put((65535^x)|y,s);if(a<=b){put(x&y,s);put(x|y,s);put(x^y,s);put(65535^(x&y),s);put(65535^(x|y),s);}}}
  fprintf(stderr,"size %d: %d functions, %d of 65536 so far\n",s,n[s],tot);}
 fwrite(sz,1,65536,stdout);}
