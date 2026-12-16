// For every function of 4 inputs: how many programs of each size (1..15 nodes) compute it, in LogicCircDSL. Output: 65536 rows x 16 doubles.
#include <stdio.h>
#include <stdlib.h>
static double c[16][65536];static int L[16][65536],n[16];
int main(){int v[4]={0};for(int i=0;i<16;i++)for(int j=0;j<4;j++)if(i>>(3-j)&1)v[j]|=1<<i;for(int j=0;j<4;j++)c[1][v[j]]++;c[1][0]++;c[1][65535]++;
 for(int s=1;s<=15;s++){if(s>1){for(int f=0;f<65536;f++)c[s][65535^f]+=c[s-1][f];
   for(int a=1;a<s-1;a++){int b=s-1-a;for(int i=0;i<n[a];i++){int x=L[a][i];for(int j=0;j<n[b];j++){int y=L[b][j];double w=c[a][x]*c[b][y];c[s][x&y]+=w;c[s][x|y]+=w;c[s][x^y]+=w;c[s][65535^(x&y)]+=w;c[s][65535^(x|y)]+=w;c[s][(65535^x)|y]+=w;}}}}
  for(int f=0;f<65536;f++)if(c[s][f]>0)L[s][n[s]++]=f;fprintf(stderr,"size %d: %d functions\n",s,n[s]);}
 for(int f=0;f<65536;f++)for(int s=0;s<16;s++)fwrite(&c[s][f],8,1,stdout);}
