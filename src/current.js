// Incompressible-looking dye for visualization only. Propulsion is computed
// by the independent local drag law. Fixed in world coordinates.
(function(root){
'use strict'
const evolve=`#version 300 es
precision highp float;
in vec2 uv;
out vec4 frag;
uniform sampler2D flow;
uniform sampler2D pressure;
uniform int pass;
uniform float h,dx,age,power;
uniform vec2 hit,shift;
uniform vec4 taps[8];
uniform vec2 radius;
uniform float song[2];
vec4 get(vec2 d){return texture(flow,uv+d*dx);}
float p(vec2 d){return texture(pressure,uv+d*dx).r;}
const vec2 X=vec2(1,0),Y=vec2(0,1);
void main(){
  if(pass==0){
    vec2 q=uv+shift;
    vec2 v=texture(flow,q).xy;
    vec2 mid=texture(flow,q-h*.5*v).xy;
    vec4 next=texture(flow,q-h*mid)*vec4(.985,.985,.978,.978);
    for(int i=0;i<8;i++){
      vec4 tap=taps[i];
      if(tap.x<0.)continue;
      float size=radius[i/4],u=float(i%4);
      vec2 d=uv-tap.xy;
      float s=dot(d,d)/(size*size);
      float speed=length(tap.zw);
      float force=exp(-s*1.9);
      next.xy+=tap.zw*force*.18;
      float w=exp(-s*7.)*min(1.,speed*13.)*(.22+u*.055)*power;
      if(i<4)next.z+=w;else next.w+=w;
    }
    if(age>0.&&age<1.87){
      vec2 d=uv-hit;
      float r=length(d);
      float circle=exp(-pow(abs((r-.112*age)/.009),2.))*exp(-age*1.7);
      next.xy+=d/(r+.001)*circle*.026;
      next.zw+=vec2(.48,.29)*circle;
    }
    float edge=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
    frag=clamp(next,vec4(-.36,-.36,0.,0.),vec4(.36,.36,4.,4.))*smoothstep(0.,.025,edge);
  }else if(pass==1){
    vec2 d=get(X).xy-get(-X).xy,b=get(Y).xy-get(-Y).xy;
    frag=vec4(0.,.5*(d.x+b.y),.5*(d.y-b.x),1.);
  }else if(pass==2){
    vec4 m=get(vec2(0));
    frag=vec4((get(X).r+get(-X).r+get(Y).r+get(-Y).r-m.g)*.25,m.gba);
  }else{
    vec4 f=get(vec2(0));
    vec2 grad=vec2(p(X)-p(-X),p(Y)-p(-Y))*.5;
    vec3 o=texture(pressure,uv).rgb;
    vec2 eta=abs(vec2(texture(pressure,uv+X*dx).b,texture(pressure,uv+Y*dx).b))
      -abs(vec2(texture(pressure,uv-X*dx).b,texture(pressure,uv-Y*dx).b));
    vec2 spin=.29*o.b*vec2(eta.y,-eta.x)/max(length(eta),.0001);
    frag=vec4((f.xy-grad+spin)*.984,f.zw);
  }
}`
const scatter=`#version 300 es
precision highp float;
uniform sampler2D flow;
uniform vec2 scale,offset;
uniform float dx,roll;
in vec2 uv;
out vec4 col;
void main(){
  float cr=cos(roll),s=sin(roll);
  vec2 at=offset+mat2(cr,-s,s,cr)*((uv-vec2(.5,.535))*scale);
  vec4 f=texture(flow,at);
  vec2 x=vec2(dx,0),y=x.yx;
  vec2 g=abs(texture(flow,at+x).zw-texture(flow,at-x).zw)+abs(texture(flow,at+y).zw-texture(flow,at-y).zw);
  vec2 v=.075*f.zw+.115*g;
  vec3 c=vec3(.042,.62,1.)*v.x+vec3(1.,.244,.055)*v.y;
  c+=vec3(.26,.3,.29)*pow(min(v.x,v.y),.8);
  col=vec4(c,1.);
}`
class Current{
  constructor(lens,n=512){
    this.lens=lens;this.n=n
    const gl=this.gl=lens.gl
    this.update=lens.compile(Lens.quad,evolve)
    this.scatter=lens.compile(Lens.quad,scatter)
    this.surfaces=[]
    for(let i=0;i<4;i++){
      const tex=gl.createTexture(),fb=gl.createFramebuffer()
      gl.bindTexture(gl.TEXTURE_2D,tex)
      gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA16F,n,n)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
      gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex,0)
      this.surfaces.push({fb,tex})
    }
    this.reset()
  }
  reset(){
    const gl=this.gl
    for(const {fb} of this.surfaces){
      gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT)
    }
    this.previous=null;this.origin=[0,0];this.steps=0
  }
  step(pair){
    const {gl,n,lens}=this,h=1/30,side=7
    const U=lens.use(this.update)
    gl.viewport(0,0,n,n);gl.disable(gl.BLEND)
    const taps=[],now=[]
    let center=[0,1].map(j=>Math.round((pair.kids[0].pos[j]+pair.kids[1].pos[j])*.5*n/side)*side/n)
    gl.uniform2fv(U.shift,center.map((x,j)=>(x-this.origin[j])/side))
    this.origin=center
    for(const k of pair.kids){
      const ps=k.points()
      for(const j of [9,15,20,24]){
        const last=this.previous?.[now.length]||ps[j]
        now.push(ps[j])
        taps.push(...ps[j].map((x,i)=>(x-center[i])/side+.5),...ps[j].map((x,i)=>(x-last[i])/(h*side)))
      }
    }
    this.previous=now
    gl.uniform4fv(U.taps,taps)
    gl.uniform2fv(U.radius,pair.kids.map(k=>.015*k.size))
    gl.uniform1f(U.dx,1/n);gl.uniform1f(U.h,h)
    gl.uniform1f(U.power,pair.grow)
    gl.uniform1f(U.age,pair.contact?pair.time-pair.contact:-1)
    if(pair.contact)gl.uniform2fv(U.hit,pair.meeting.map((x,i)=>.5+(x-center[i])/side))
    gl.uniform1i(U.flow,0);gl.uniform1i(U.pressure,1)
    const draw=(pass,src,dst,other=src)=>{
      gl.uniform1i(U.pass,pass)
      gl.bindFramebuffer(gl.FRAMEBUFFER,this.surfaces[dst].fb)
      gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,this.surfaces[other].tex)
      gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this.surfaces[src].tex)
      gl.drawArrays(gl.TRIANGLES,0,3)
    }
    draw(0,0,1)
    draw(1,1,2)
    for(let i=0;i<6;i++)draw(2,2+i%2,3-i%2)
    draw(3,1,0,2)
    gl.viewport(0,0,lens.w,lens.h)
    this.steps++
  }
  draw(view,dpr,roll){
    const {gl,lens}=this,U=lens.use(this.scatter)
    gl.uniform1f(U.roll,roll)
    gl.uniform2f(U.scale,lens.w/(view[2]*7*dpr),lens.h/(view[2]*7*dpr))
    gl.uniform2fv(U.offset,this.origin.map((x,i)=>.5+(view[i]-x)/7))
    gl.uniform1f(U.dx,1/this.n)
    gl.bindTexture(gl.TEXTURE_2D,this.surfaces[0].tex)
    gl.blendFunc(gl.ONE,gl.ONE)
    gl.drawArrays(gl.TRIANGLES,0,3)
    gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
  }
}
root.Current=Current
})(globalThis);
