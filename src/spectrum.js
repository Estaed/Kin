// Shared radix-2 Fourier transform. A plan reuses the same buffers.
(function(root){
'use strict'
class Spectrum{
  constructor(size){
    this.size=size
    const rev=this.rev=new Uint16Array(size)
    for(let i=1;i<size;i++)rev[i]=(rev[i>>1]>>1)|(i&1?size/2:0)
    this.c=Float32Array.from({length:size/2},(_,i)=>Math.cos(2*Math.PI*i/size))
    this.s=Float32Array.from({length:size/2},(_,i)=>-Math.sin(2*Math.PI*i/size))
    this.real=new Float32Array(size)
    this.imag=new Float32Array(size)
  }
  transform(input,offset=0,window=null){
    const {real,imag,rev,c,s,size}=this
    const n=Math.min(size,input.length-offset)
    if(n<size)real.fill(0)
    for(let j=0;j<n;j++)real[rev[j]]=input[offset+j]*(window?window[j]:1)
    imag.fill(0)
    for(let h=1;h<size;h*=2){
      const stride=size/(h*2)
      for(let start=0;start<size;start+=h*2){
        for(let j=0;j<h;j++){
          const a=start+j,b=a+h,k=j*stride
          const re=c[k]*real[b]-s[k]*imag[b],im=c[k]*imag[b]+s[k]*real[b]
          real[b]=real[a]-re;real[a]+=re
          imag[b]=imag[a]-im;imag[a]+=im
        }
      }
    }
  }
  amplitude(i){return Math.sqrt(this.real[i]**2+this.imag[i]**2)}
}
root.Spectrum=Spectrum
})(globalThis);
