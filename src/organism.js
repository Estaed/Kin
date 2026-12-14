// Parametric surfaces attached to a continuous spine. One mesh is instanced
// for translucent membranes, cilia, circulatory organs and the glass hull.
globalThis.Tissue={
vertex:`#version 300 es
precision highp float;
uniform vec2 spine[25];
uniform vec3 traits;
uniform vec2 resolution;
uniform float lengthPx, time, phase, born, gene;
uniform int layer;
out vec2 st;
out vec3 world;
flat out int kind;
out float shade;
const float PI=3.14159265;
float bell(float x){return exp(-x*x);}
vec2 path(float x){
  float s=clamp(x*24.,0.,23.999);
  int i=int(s);
  float a=fract(s);
  vec2 b=spine[i],c=spine[i+1];
  vec2 p=i>0?spine[i-1]:2.*b-c;
  vec2 q=i<23?spine[i+2]:2.*c-b;
  return mix(b,c,a)+.5*a*(1.-a)*mix(2.*b-p-c,2.*c-b-q,a)
    +min(x*24.,0.)*(spine[1]-spine[0])+max(x*24.-24.,0.)*(spine[24]-spine[23]);
}
float radius(float u){
  float body=.059*bell((u-.215)/.265)+.011*(1.-u)+.009;
  return body*mix(.81,1.31,traits.x)*sqrt(clamp(1.-pow(max(0.,1.-u/.133),2.),0.,1.))*(1.-smoothstep(.91,1.01,u));
}
void main(){
  int id=gl_VertexID;
  float u=float(id%193)/192.,v=float(id/193)/32.;
  st=vec2(u,v);kind=layer;shade=1.;
  float s=u,y=0.,z=0.,side=(layer%2==0?1.:-1.);
  float clock=time*.94+gene*6.28;
  float f=2.*v-1.,arc=sin(PI*u);
  if(layer<=1){
    // Long forked tail, folded back on itself.
    s=.705+u*(.29+.225*v+.105*sin(PI*v)+(.009+.022*traits.y)*sin((12.+16.*traits.y)*v+clock)+.057*(1.-traits.z))+.026*sin(11.*u+phase)*u*v;
    float w=pow(u,.84)*(.112+.117*traits.x+.038*sin(3.*u+clock));
    y=side*(.009+w*(.05+v))*(1.-.043*sin(PI*9.*v+clock)*u);
    y+=.065*u*u*sin(clock*1.4-6.*u);
    z=w*(.24*sin(PI*v*2.+phase*1.3)+.36*cos(u*3.-clock));
    shade=.8+.2*side;
  }else if(layer<=3){
    // Dorsal and ventral sails.
    float fl=pow(max(0.,arc),.8);
    s=.118+u*.787+v*fl*.14;
    y=side*(radius(s)*.64+v*fl*(.057+.097*traits.z+.041*sin(PI*2.*u+.6)+(.015+.024*traits.y)*sin((11.+20.*traits.y)*u-clock))*(.9+.1*side));
    z=.025*fl*sin(11.*u+clock+3.*v)+.022*v;
  }else if(layer<=5){
    // Paired flowing pectorals. Membrane runs between branching rays.
    s=.192+.115*v+u*(.128+v*.157+.077*sin(PI*v)+.079*sin(clock+u*2.));
    float fan=pow(u,.71)*(.78+.22*sin(clock+.8*side))*(.69+.68*traits.x);
    y=side*(.023+fan*(.252-.156*v+(.009+.031*traits.y)*sin((9.+10.*traits.z)*v+clock))+.041*sin(u*PI));
    z=side*.041+fan*(.116*sin(v*3.+phase*.5-1.));
    shade=.96+.1*side;
  }else if(layer==6||layer==7||layer==8){
    float a=f*1.5707963,rad=radius(s);
    float profile=layer==6?1.:layer==7?.54:1.;
    y=sin(a)*rad*profile;
    z=cos(a)*rad*profile*(layer==6?-1.:1.);
    if(layer==7)y+=.005*sin(16.*u-phase);
  }else if(layer==9){
    s=.071+.048*u;
    y=.011+.048*(v-.5);
    z=.067;
  }else{
    float k=float(gl_InstanceID),j=fract(k*.618);
    side=mod(k,2.)==0.?1.:-1.;
    float tail=step(7.5,k);
    s=mix(.12+u*(.3+.52*j),.65+u*(.49+.237*j),tail);
    float a=clock*(1.+j*.38)-u*(4.+j*5.)+k*3.;
    y=side*(mix(.02,.008,tail)+pow(u,.83)*(.075+.136*j)+.056*sin(a)*u)+f*max(1.05/lengthPx,.00065+.0007*(1.-u));
    z=.064*cos(a)*u;
    shade=.5+j*.4;
  }
  vec2 center=path(s),dir=normalize(path(s+.012)-path(s-.012)+vec2(1.e-7));
  float roll=.18*sin(6.5*s-phase)+.12*sin(.7*clock+s*4.);
  float lateral=y*cos(roll)-z*sin(roll);
  vec2 pos=center+vec2(dir.y,-dir.x)*lateral*lengthPx*born;
  world=vec3(pos/lengthPx,z*born);
  gl_Position=vec4(pos/resolution*2.-1.,0.,1.);
}`,
fragment:`#version 300 es
precision highp float;
in vec2 st;
in vec3 world;
flat in int kind;
in float shade;
uniform float time,phase,born,gene,warm,signal,lengthPx;
uniform vec3 traits;
out vec4 color;
const float PI=3.14159265;
float hash(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float bell(float x){return exp(-x*x);}
float lines(float a,float width){
  float w=max(fwidth(a),.0001),d=abs(fract(a+.5)-.5);
  return (1.-smoothstep(width*.35,width+w*.58,d))*min(1.,width*1.7/w);
}
float edge(float a){return bell(a/max(.007,1.1*fwidth(a)));}
void main(){
  float u=st.x,v=st.y,f=v*2.-1.,a=f*PI*.5;
  vec3 norm=normalize(cross(dFdx(world),dFdy(world)));
  if(norm.z<0.)norm=-norm;
  vec3 L=normalize(vec3(-.4,.72,.6));
  float lum=clamp(dot(norm,L)*.6+.55,.0,1.);
  float sheen=pow(max(0.,dot(reflect(-L,norm),vec3(0,0,1))),14.);
  float rim=pow(1.-abs(norm.z),2.);
  float wave=sin(phase-u*6.+gene)*.5+.5;
  vec3 ice=mix(vec3(.019,.63,1.),vec3(1.,.22,.039),warm);
  vec3 white=mix(vec3(.86,1.,1.),vec3(1.,.87,.56),warm);
  vec3 opal=mix(vec3(.12,.15,.8),vec3(.95,.15,.23),warm);
  vec3 amber=mix(vec3(1.,.345,.074),vec3(1.,.78,.31),warm);
  vec3 ink=mix(vec3(.008,.036,.077),vec3(.066,.018,.036),warm);
  vec3 pearl=.52+.48*cos(vec3(0.,2.1,4.2)+3.5*norm.z+1.6*sin(u*8.+time*.8)+.86*f+4.*gene);
  vec3 c=vec3(0.);
  float opacity=1.;
  if(kind<6){
    float vein=(kind<2?v*37.:kind<4?u*51.:v*31.)*(.75+.63*traits.y);
    float reach=kind==2||kind==3?v:u;
    float wash=sin(reach*11.+vein*.42+phase*.7)*.5+.5;
    float primary=lines(vein+.15*sin(vein*1.4+reach*5.),.063);
    float branch=lines(vein*3.+.5*sin(vein*2.+reach*13.)+.2*wash,.055);
    float grain=hash(floor(vec2(vein*12.,reach*360.)));
    float r=pow(max(0.,sin(PI*reach)),.6);
    float hem=edge(1.-reach)+.42*edge(1.-v)+.25*edge(v);
    float spots=lines(vein*.34,.14)*bell((reach-.81-.05*wash)*44.);
    vec3 tissue=mix(ice,opal,.15+.66*wash);
    c=(tissue*(.32+lum*.55)+.16*pearl)*(.24+.62*primary+.38*branch+.20*grain+.47*wash);
    c+=white*(.032+primary*.54+reach*.11)+(.25*white+ice)*rim;
    c+=white*sheen*.82+hem*(white+.6*ice)+spots*amber*2.6;
    opacity=(.11+.19*r+.22*primary+.15*wash+.18*rim+.44*hem+.15*spots)*(.55+.45*reach)*shade;
    if(kind>=4)opacity*=.93;
  }else if(kind==6){
    c=ink*(.75+.65*wave)+ice*.075*rim;
    opacity=.84;
  }else if(kind==7){
    float ladder=24.*u+.38*cos(a*2.);
    float ribs=lines(ladder,.06);
    float bones=bell(f*8.)+ribs*bell(f*1.45);
    float cell=bell((fract(ladder)-.5)*3.5)*bell((abs(f)-.38)*6.);
    float heart=bell((u-.232)*23.)*bell((f+.19)*1.87)*(.65+.35*sin(phase*2.));
    float bolt=bell((u-fract(time*.55))*13.);
    c=ice*(.1+cell*.89+bolt*cell*4.)+white*bones*(.42+wave)+amber*(heart*3.+.42*cell);
    c+=white*bell(f*20.)*2.*bolt;
    opacity=.87*smoothstep(.055,.15,u);
  }else if(kind==8){
    float band=(u+.016*pow(abs(f),1.5))*32.;
    float lat=sin(a);
    float scale=lines(band+.24*cos(19.*lat),.038)*.6+lines(lat*6.+.1*cos(u*18.),.037);
    float fleck=hash(floor(vec2(band,lat*6.)));
    float shine=bell((f-.42)*8.)*smoothstep(.05,.22,u);
    float dots=lines(band,.15)*bell((f+.32)*18.);
    float comb=lines(u*90.,.084)*bell((abs(f)-.62)*17.);
    float rib=lines(band,.04)*smoothstep(.36,.96,abs(f));
    float head=1.-smoothstep(.095,.225,u);
    float gill=lines((u-.042*cos(f*2.))*51.,.064)*bell((u-.16)*33.)*bell(f*2.);
    vec3 glass=mix(ice,pearl,.31+.35*wave);
    c=mix(ink,glass,lum*.56+.16*scale+.09*fleck);
    c+=white*(1.45*sheen+.36*shine+rim+.6*gill)+glass*(rim+rib+.18*scale);
    c+=ice*comb*(1.+2.*wave)+mix(amber,white,wave)*dots*(1.4+signal)*smoothstep(.13,.24,u);
    c+=head*glass*(.09+.36*lum);
    opacity=.22+.5*head+.23*scale+.25*lum+.55*rim+.65*sheen+.48*dots+.4*comb;
  }else if(kind==9){
    vec2 p=(st-.5)*2.;
    float r=length(p);
    if(r>1.)discard;
    c=ink*.4+white*(.002+.9*bell((r-.9)*23.))+amber*(1.3+.5*cos(atan(p.y,p.x)*42.))*bell((r-.66)*8.);
    c+=white*(3.1*bell(length(p-vec2(.23,.28))*6.)+1.7*bell(length(p+vec2(.21,.37))*14.));
    opacity=1.-smoothstep(.9,1.,r);
  }else{
    float spot=bell((u-.976)*92.);
    c=mix(ice,white,wave)+amber*spot*3.;
    opacity=min(1.,lengthPx/520.)*(.25+.4*sin(u*19.+phase)*sin(u*19.+phase)+spot)*shade*(1.-abs(f));
  }
  float pulse=bell((u-.18)*7.)*signal;
  c+=ice*pulse*.72;
  c*=mix(vec3(.75,1.,1.),vec3(1.,.84,.78),warm);
  if(kind<6)c*=mix(vec3(.63,.93,1.),vec3(1.,.61,.65),warm);
  color=vec4(c,clamp(opacity*born,0.,1.));
}`
};
