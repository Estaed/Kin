globalThis.Deep={
water:`#version 300 es
precision highp float;
uniform float t;
uniform vec2 res,travel;
in vec2 uv;
out vec4 col;
float hash(vec2 p){
  vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);
}
float value(vec2 p){
  vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
float surface(vec2 x){
  vec2 p=x*vec2(2.8,6.);
  return .55*value(p+vec2(t*.16,0.))+.29*value(p*2.7-vec2(.14,.31)*t)+.16*value(p*8.+vec2(.12,.08)*t);
}
void main(){
  vec2 q=(uv-.5)*res/res.y;
  float y=1.-uv.y;
  float x=q.x+.23-travel.x*.018;
  float frame=exp(-1.45*dot(q,q));
  float d=max(.03,y+.55);
  float phi=x/d-.22;
  float fog=surface(vec2(q*.58+travel*.017))-.45;
  float shaft=0.,caustic=0.;
  for(int i=0;i<5;i++){
    float z=float(i)*.29+.015;
    float n=surface(vec2(phi*3.1+.012*sin(5.*y+t*.19),z-.02*t));
    shaft+=pow(n,3.5)*.47;
    caustic+=pow(max(0.,1.-abs(n-.5)*4.),8.)*.13;
  }
  float cone=exp(-1.88*phi*phi-4.15*y);
  float incident=cone*(.11+.83*shaft+.076*caustic+.23*fog);
  vec3 rgb=vec3(.00064,.0022,.0061)*(.72+.45*frame)+
    vec3(.0008,.009,.014)*frame*(.83+fog*1.6)+vec3(.042,.218,.29)*max(0.,incident);
  // Distant scattered light beneath the surface.
  float ripple=surface(vec2(x*2.,.42/(y+.061)));
  rgb+=vec3(.14,.43,.45)*pow(ripple,4.)*exp(-21.*y-3.*phi*phi);
  rgb+=vec3(.01,.029,.038)*pow(max(0.,fog),2.)*frame;
  col=vec4(rgb,1.);
}`,
dust:`#version 300 es
precision highp float;
uniform float t;
uniform vec2 res,travel;
out vec3 tint;
out float defocus;
float rnd(float x){return fract(sin(x*12.9898+70.)*43758.5453);}
void main(){
  float k=float(gl_VertexID)+.5;
  float a=rnd(k),b=rnd(k+3.89),c=rnd(k-1.92),depth=pow(c,3.);
  vec2 p=vec2(a,b)*vec2(2.5,1.)+vec2(.018*sin(t*.14+46.*b)+t*.007,.013*cos(t*.21+k)+t*.009)*(depth+.14);
  p-=travel*vec2(.18,.105)*(.05+depth);
  p=(fract(p+.5)-.5)*1.11;
  gl_Position=vec4(p*2.,0.,1.);
  defocus=pow(abs(depth-.28),4.)*3.;
  gl_PointSize=max(1.15,(.75+depth*3.+18.*defocus)*res.y/940.);
  tint=mix(vec3(.4,.87,1.),vec3(1.,.75,.42),step(.91,a))*(.045+.15*rnd(3.3*k))*
    (.65+.35*sin(t*.93+79.*c))*(.75+.8*p.y);
}`,
mote:`#version 300 es
precision highp float;
in vec3 tint;
in float defocus;
out vec4 col;
void main(){
  float r=length(gl_PointCoord-.5)*2.;
  float v=exp(-5.*r*r)+.24*defocus*exp(-42.*pow(r-.72,2.));
  col=vec4(tint*v/(1.+defocus*13.),1.);
}`
};
