// Reversible advection on a 16-bit torus. The picture is an initial condition,
// never fetched during the return. Integer shears invert without rounding loss.
(function(root){
'use strict'
const shear=`#version 300 es
precision highp float;
precision highp int;
precision highp isampler2D;
uniform isampler2D state;
uniform int frame,signum;
layout(location=0) out ivec2 nextPoint;
int push(int y,int n){
  float t=float(y)*.0000958738,s=float(n);
  return int((sin(t*2.+s*.124)+.57*sin(t*5.-s*.09)+.31*cos(t*11.+s*.064))*360.);
}
void main(){
  ivec2 p=texelFetch(state,ivec2(gl_FragCoord.xy),0).rg;
  if(signum==1){
    p.x=(p.x+push(p.y,frame))&65535;
    p.y=(p.y+push(p.x,frame+31))&65535;
  }else{
    p.y=(p.y-push(p.x,frame+31))&65535;
    p.x=(p.x-push(p.y,frame))&65535;
  }
  nextPoint=p;
}`
const sparks=`#version 300 es
precision highp float;
precision highp isampler2D;
uniform isampler2D state;
uniform float t,strength,cut;
uniform vec2 scale;
out vec3 tint;
void main(){
  int id=gl_VertexID;
  ivec2 loc=ivec2(id&255,id>>8);
  vec2 p=vec2(texelFetch(state,loc,0).rg)/65536.-.5;
  float u=float(id)/32768.,k=fract(float(id)*.618033);
  float phase=sin(5.*t+k*42.+u*12.);
  float pulse=pow(max(0.,phase),9.);
  float a=.71+.21*sin(6.283*k+13.*u);
  tint=mix(vec3(.16,.78,1.),vec3(1.,.4,.10),smoothstep(cut-.009,cut+.009,u));
  tint=mix(tint,vec3(1.),.61*pulse);
  float edge=1.-smoothstep(.42,.5,max(abs(p.x),abs(p.y)));
  tint*=strength*edge*(.22+.85*pulse)*(.35+.65*k)*a;
  gl_Position=vec4(p*scale+vec2(0.,.095),0.,1.);
  gl_PointSize=1.8+2.6*pulse;
}`
const spark=`#version 300 es
precision highp float;
in vec3 tint;
out vec4 outputColor;
void main(){vec2 q=gl_PointCoord-.5;outputColor=vec4(tint*exp(-13.*dot(q,q)),1.);}`
class After{
  constructor(lens){
    const gl=this.gl=lens.gl
    this.lens=lens
    this.kernel=lens.compile(Lens.quad,shear)
    this.light=lens.compile(sparks,spark)
    this.maps=[0,1].map(()=>{
      const fb=gl.createFramebuffer(),tex=gl.createTexture()
      gl.bindTexture(gl.TEXTURE_2D,tex)
      gl.texStorage2D(gl.TEXTURE_2D,1,gl.RG32I,256,128)
      for(const f of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,f,gl.NEAREST)
      gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex,0)
      return {fb,tex}
    })
  }
  listen(channels){
    this.reader=channels?Overtone.cloud(channels):null
    this.visible=false;this.cells=0;this.level=0;this.index=0
  }
  seed(cloud){
    if(!cloud)return
    this.visible=true;this.cells=cloud.cells
    this.aspect=cloud.aspect;this.cut=cloud.cut
    const gl=this.gl
    gl.bindTexture(gl.TEXTURE_2D,this.maps[0].tex)
    gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,256,128,gl.RG_INTEGER,gl.INT,cloud.pos)
  }
  advance(to){
    const gl=this.gl,U=this.lens.use(this.kernel)
    gl.disable(gl.BLEND);gl.viewport(0,0,256,128)
    while(this.level!==to){
      const backward=this.level>to
      if(backward)this.level--
      gl.uniform1i(U.frame,this.level)
      gl.uniform1i(U.signum,backward?-1:1)
      gl.bindTexture(gl.TEXTURE_2D,this.maps[this.index].tex)
      this.index^=1
      gl.bindFramebuffer(gl.FRAMEBUFFER,this.maps[this.index].fb)
      gl.drawArrays(gl.TRIANGLES,0,3)
      if(!backward)this.level++
    }
    gl.viewport(0,0,this.lens.w,this.lens.h)
  }
  tick(pair){
    if(this.reader){
      const chunk=this.reader.next()
      if(chunk.done){this.reader=null;this.seed(chunk.value)}
    }
    if(!this.visible)return
    const age=pair.time-pair.contact
    if(!pair.contact){
      if(this.level<180)this.advance(Math.min(180,this.level+2))
      return
    }
    if(age<5.5){
      const x=Tide.smooth((age-.06)/2.35),y=Tide.smooth((age-3.45)/1.9)
      this.advance(Math.round(180*(1-x+y)))
    }
  }
  draw(age){
    if(!this.visible||age<0||age>5.4)return
    const {gl,lens}=this,U=lens.use(this.light)
    const side=Math.min(lens.w*.73/Math.max(.48,this.aspect[0]),lens.h*.46/Math.max(.44,this.aspect[1]))
    gl.uniform2f(U.scale,2*side/lens.w,2*side/lens.h)
    gl.uniform1f(U.strength,Tide.smooth(age/.5)*Tide.smooth((5.4-age)/1.47)*(.42+.67*this.level/180))
    gl.uniform1f(U.t,age);gl.uniform1f(U.cut,this.cut)
    gl.bindTexture(gl.TEXTURE_2D,this.maps[this.index].tex)
    gl.blendFunc(gl.ONE,gl.ONE);gl.drawArrays(gl.POINTS,0,32768)
    gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
  }
}
root.After=After
})(globalThis);
