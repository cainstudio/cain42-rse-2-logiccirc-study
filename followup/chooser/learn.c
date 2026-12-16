// Learned chooser. Input file: lines "truth mask split" (split 0 = practice, 1 = held out). Learns how likely each gate is, from practice only, by hill climbing on
// log P(truth | shown rows); then picks the likeliest function among the 256 that fit. All sizes up to 13 nodes. Development only.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define S 13
static double c[S+1][65536],W[65536];static int L[S+1][65536],n[S+1];
static void inside(const double*w){ // w: and or xor nand nor imply not const size-decay
 static int v[4];memset(v,0,sizeof v);memset(c,0,sizeof c);memset(n,0,sizeof n);for(int i=0;i<16;i++)for(int j=0;j<4;j++)if(i>>(3-j)&1)v[j]|=1<<i;
 double d=w[8];for(int j=0;j<4;j++)c[1][v[j]]+=d;c[1][0]+=d*w[7];c[1][65535]+=d*w[7];
 for(int s=1;s<=S;s++){if(s>1){for(int f=0;f<65536;f++)c[s][65535^f]+=d*w[6]*c[s-1][f];
  for(int a=1;a<s-1;a++){int b=s-1-a;for(int i=0;i<n[a];i++){int x=L[a][i];double cx=d*c[a][x];for(int j=0;j<n[b];j++){int y=L[b][j];double q=cx*c[b][y];c[s][x&y]+=q*w[0];c[s][x|y]+=q*w[1];c[s][x^y]+=q*w[2];c[s][65535^(x&y)]+=q*w[3];c[s][65535^(x|y)]+=q*w[4];c[s][(65535^x)|y]+=q*w[5];}}}}
  if(s<=S-2)for(int f=0;f<65536;f++)if(c[s][f]>0)L[s][n[s]++]=f;}
 for(int f=0;f<65536;f++){W[f]=1e-300;for(int s=1;s<=S;s++)W[f]+=c[s][f];}}
static int T[20000],M[20000],P[20000],N;
static double ev(int sp,double*acc){double ll=0;int k=0,ok=0;for(int t=0;t<N;t++)if(P[t]==sp){int m=M[t],u=65535^m,s=u,best=-1;double z=0,bw=-1;for(;;){int f=(T[t]&m)|s;z+=W[f];if(W[f]>bw||(W[f]==bw&&f<best)){bw=W[f];best=f;}if(!s)break;s=(s-1)&u;}ll+=log(W[T[t]]/z);ok+=best==T[t];k++;}*acc=100.0*ok/k;return ll/k;}
int main(int c_,char**a){FILE*f=fopen(a[1],"r");while(fscanf(f,"%d %d %d",&T[N],&M[N],&P[N])==3)N++;srand(atoi(a[2]));int it=atoi(a[3]);
 double w[9]={1,1,1,1,1,1,1,1,1.0/24},ac,at;inside(w);double b=ev(0,&ac);ev(1,&at);printf("equal weights : practice %.1f%%  held out %.1f%%\n",ac,at);double st=1.0;
 for(int i=0;i<it;i++){double q[9];memcpy(q,w,sizeof q);int k=rand()%9;double r=rand()/(double)RAND_MAX*2-1;q[k]*=exp(st*r*1.5);inside(q);double e=ev(0,&ac);if(e>b){b=e;memcpy(w,q,sizeof w);}st=st>0.2?st*0.995:st;}
 inside(w);ev(0,&ac);ev(1,&at);printf("learned       : practice %.1f%%  held out %.1f%%  weights and %.2f or %.2f xor %.2f nand %.2f nor %.2f imply %.2f not %.2f const %.3f decay %.4f\n",ac,at,w[0],w[1],w[2],w[3],w[4],w[5],w[6],w[7],w[8]);
 f=fopen(a[4],"w");for(int t=0;t<N;t++)if(P[t]==1){int m=M[t],u=65535^m,s=u,best=-1;double bw=-1;for(;;){int g=(T[t]&m)|s;if(W[g]>bw||(W[g]==bw&&g<best)){bw=W[g];best=g;}if(!s)break;s=(s-1)&u;}fprintf(f,"%d\n",best==T[t]);}}
