(function(root){
'use strict'
const quad=`#version 300 es
out vec2 uv;
void main(){
  vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
  uv=p;gl_Position=vec4(p*2.-1.,0.,1.);
}`
const post=`#version 300 es
precision highp float;
in vec2 uv;
out vec4 col;
uniform sampler2D source;
uniform float time;
void main(){
  vec3 base=textureLod(source,uv,0.).rgb;
  vec3 bloom=vec3(0.);
  for(int i=2;i<=7;i++){
    float s=float(i);
    vec2 b=vec2(exp2(s)/vec2(textureSize(source,0)))*.52;
    vec3 q=textureLod(source,uv+b,s).rgb+textureLod(source,uv-b,s).rgb+
      textureLod(source,uv+vec2(-b.x,b.y),s).rgb+textureLod(source,uv+vec2(b.x,-b.y),s).rgb;
    bloom+=max(q*.25-vec3(.017,.022,.027),0.)*.108;
  }
  vec3 rgb=base+bloom*.39;
  rgb=1.-exp(-rgb*1.11);
  float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))))-.5;
  col=vec4(pow(max(rgb,0.),vec3(.54))+grain*.012,1.);
}`
class Lens{
  constructor(canvas){
    const gl=this.gl=canvas.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:true})
    if(!gl)throw Error('This edition needs WebGL 2.')
    this.canvas=canvas
    this.hdr=!!gl.getExtension('EXT_color_buffer_float')
    gl.getExtension('OES_texture_float_linear')
    this.locations=new Map()
    this.tissue=this.compile(Tissue.vertex,Tissue.fragment)
    this.post=this.compile(quad,post)
    this.water=this.compile(quad,Deep.water)
    this.dust=this.compile(Deep.dust,Deep.mote)
    this.vao=gl.createVertexArray()
    gl.bindVertexArray(this.vao)
    const indices=[]
    for(let v=0;v<32;v++)for(let u=0;u<192;u++){
      let i=193*v+u
      indices.push(i,i+1,i+193,i+1,i+194,i+193)
    }
    this.count=indices.length
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer())
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(indices),gl.STATIC_DRAW)
    gl.bindVertexArray(null)
    this.fb=gl.createFramebuffer()
  }
  compile(v,f){
    const gl=this.gl,program=gl.createProgram()
    for(const [type,src] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){
      const shader=gl.createShader(type);gl.shaderSource(shader,src);gl.compileShader(shader)
      if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader))
      gl.attachShader(program,shader);gl.deleteShader(shader)
    }
    gl.linkProgram(program)
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
    const loc={}
    for(let i=0;i<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);i++){
      let key=gl.getActiveUniform(program,i).name
      loc[key.replace('[0]','')]=gl.getUniformLocation(program,key)
    }
    this.locations.set(program,loc)
    return program
  }
  use(program){
    this.gl.useProgram(program);return this.locations.get(program)
  }
  resize(w,h){
    const gl=this.gl
    if(this.w===w&&this.h===h)return
    this.canvas.width=this.w=w;this.canvas.height=this.h=h
    gl.viewport(0,0,w,h)
    if(this.tex)gl.deleteTexture(this.tex)
    this.tex=gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D,this.tex)
    gl.texStorage2D(gl.TEXTURE_2D,Math.min(8,Math.floor(Math.log2(Math.max(w,h)))+1),this.hdr?gl.RGBA16F:gl.RGBA8,w,h)
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)
    gl.bindFramebuffer(gl.FRAMEBUFFER,this.fb)
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.tex,0)
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('The color target is unavailable.')
  }
  begin(time,travel=[0,0]){
    const gl=this.gl
    this.time=time
    gl.bindFramebuffer(gl.FRAMEBUFFER,this.fb)
    gl.disable(gl.BLEND)
    for(const shader of [this.water,this.dust]){
      const u=this.use(shader)
      gl.uniform1f(u.t,time);gl.uniform2fv(u.travel,travel);gl.uniform2f(u.res,this.w,this.h)
      if(shader===this.water)gl.drawArrays(gl.TRIANGLES,0,3)
      else{gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.drawArrays(gl.POINTS,0,2100)}
    }
    gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
  }
  body(points,len,phase,gene,warm,born=1,signal=0,traits=[.42,.38,.52]){
    const gl=this.gl,U=this.use(this.tissue)
    gl.bindVertexArray(this.vao)
    gl.uniform2fv(U.spine,points.flat())
    gl.uniform3fv(U.traits,traits)
    gl.uniform2f(U.resolution,this.w,this.h)
    for(const [k,x] of Object.entries({lengthPx:len,phase,gene,warm,born,signal,time:this.time}))gl.uniform1f(U[k],x)
    for(let layer of [10,0,1,2,3,5,6,7,8,4,9]){
      gl.uniform1i(U.layer,layer)
      gl.drawElementsInstanced(gl.TRIANGLES,this.count,gl.UNSIGNED_SHORT,0,layer===10?17:1)
    }
    gl.bindVertexArray(null)
  }
  end(){
    const gl=this.gl
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.disable(gl.BLEND)
    gl.bindTexture(gl.TEXTURE_2D,this.tex)
    gl.generateMipmap(gl.TEXTURE_2D)
    this.use(this.post)
    gl.drawArrays(gl.TRIANGLES,0,3)
  }
}
Lens.quad=quad
root.Lens=Lens
})(globalThis);
