import{w as D,l as B,p as H,d as Q,i as X}from"./index-CJy-Pl9R.js";import{i as P,p as E,K as Z,au as G,M as O,aI as $,V as _,W as ee,B as j,m as L,_ as ne,k as q,aJ as te,an as oe,G as re,aB as ae,f as se}from"./three-zjjTGl6n.js";const{clamp:F,radToDeg:ie}=E;function N(n,t){return!(n<-28.72||n>28.89||t<-28.61||t>-10.39||t>-15.96&&t<-11.28&&(n>-27.93&&n<-20.19||n>-15.1&&n<8.11||n>15.6&&n<28.22)||t<-22.95&&t>-26.78&&n>-15.1&&n<6.74||t<-26.79&&(n>14.25&&n<23.08||n<-23.5&&n>-25.6)||t>-12.43&&n>27.32||n<-23.6&&n>-25.9&&t<-24.85&&t>-26.96||(Math.abs(n-11.39)<2.1||Math.abs(n+17.84)<2.1)&&(t>-11.3||t<-27.79))}function ce({grade:n,camera:t}){function h(i,u){const r=F(i+30,0,59.999),c=F(u+30,0,19.999),e=Math.floor(r),l=Math.floor(c),a=f=>n[f][e]*(1-r+e)+n[f][e+1]*(r-e);return a(l)*(1-c+l)+a(l+1)*(c-l)}function b(i,u){const r=B(new P(i,0,u));return r.z=h(r.x,r.y),D(r).y}function d(i,u,r,c){const e=B(i),l=B(i.clone().add(r)),a=Math.max(1,Math.ceil(r.length()/.105)),f=(l.x-e.x)/a,v=(l.y-e.y)/a,g=F(e.z-h(e.x,e.y),1.48,2.03);for(let k=0;k<a;k++){if(e.x+f>28.89&&e.y>-20.85&&e.y<-16.63){c();return}N(e.x+f,e.y)&&(e.x+=f),N(e.x,e.y+v)&&(e.y+=v)}e.z=h(e.x,e.y)+g;const m=D(e);u.add(m.clone().sub(i)),i.copy(m)}function s(i,u){const r=h(7,-16.56)+1.76,[c,e,l,a,f,v]=i===3?[7,-16.56,r,Math.atan2(6.82,-5.217),Math.atan2(5.83-r,8.59),.69]:t[["01","08","05"][i]],g=new P(c,e,l),m=g.clone().addScaledVector(new P(Math.cos(a)*Math.cos(f),Math.sin(a)*Math.cos(f),Math.sin(f)),16);return[...D(g).toArray(),...D(m).toArray(),Math.min(93,ie(v)*Math.max(1,1.24/u)**.687)]}return{ground:b,move:d,pose:s}}function le(n){const t=new DataView(n).getUint32(0,!0),h=JSON.parse(new TextDecoder().decode(new Uint8Array(n,4,t))),b=t+7&-4;function d({n:s,k:i,s:u,a:r,b:c,off:e}){let l=b+e;function a(p,w){const x=new p(n,l,w);return l=l+x.byteLength+3&-4,x}const f=a(Uint16Array,s*3),v=a(Uint8Array,s*3),g=a(Uint8Array,s*2),m=a(u===2?Int16Array:Int32Array,i),k=new Float32Array(3*s),V=new Uint8Array(3*s),R=new Uint8Array(2*s),I=s>65535?new Uint32Array(i):new Uint16Array(i);for(let p=0;p<3;p++){let w=0;for(let x=0;x<s;x++)w=w+f[s*p+x]&65535,k[3*x+p]=r[p]+c[p]*(w/65535),V[3*x+p]=v[s*p+x],p<2&&(R[2*x+p]=g[s*p+x])}for(let p=0,w=0;p<i;p++){if(w+=m[p],w<0||w>=s)throw Error("Invalid courtyard geometry");I[p]=w}return{position:k,color:V,light:R,indices:I}}return{meta:h,decode:d}}const pe=`precision highp float;
precision highp int;
in vec3 position;
in vec3 pigment;
in vec2 visibility;
#ifdef GROVE
in mat4 instanceMatrix;
#endif
uniform mat4 projectionMatrix,modelViewMatrix;
uniform vec3 eye;
uniform mat3 axes;
uniform vec2 viewport;
uniform int kind;
uniform bool reflected;
out vec3 pos;
out vec3 paint;
out vec2 light;
void main(){
    if(kind<0){
        vec2 p=vec2(gl_VertexID==1 ? 3.:-1.,gl_VertexID==2?3.:-1.);
        gl_Position=vec4(p,1.,1.);
        pos=eye+axes*vec3(p*viewport,1.);
        paint=vec3(0);light=vec2(1);
    }else{
        #ifdef GROVE
        pos=(instanceMatrix*vec4(position,1.)).xyz;
        #else
        pos=position;
        #endif
        vec3 vertex=pos;
        if(reflected){
            // Least-squares fit of the grade across the paved quadrangle.
            const vec3 n=vec3(.0012964,.044045,.999028);
            vertex-=2.*(dot(pos,n)+.30474)*n;
        }
        gl_Position=projectionMatrix*modelViewMatrix*vec4(vertex,1.);
        paint=pigment;light=visibility;
    }
}
`,ue=`precision highp float;
precision highp int;
uniform vec3 eye,sun;
uniform int kind;
uniform sampler2D sky,probe,north,south,ground,film,mirror;
uniform bool reflected;
uniform bool usePlane;
uniform bool linearTarget;
// The baked maps are display values. Convert only when rendering into
// the main campus composer's linear target, never into the mirror map.
vec3 display(vec3 c){
    if(!linearTarget)return c;
    return mix(pow(max((c+.055)/1.055,vec3(0)),vec3(2.4)),c/12.92,lessThan(c,vec3(.04045)));
}
uniform vec2 canvasSize;
in vec3 pos;
in vec3 paint;
in vec2 light;
out vec4 outColor;
const float PI=3.14159265359;
vec2 spherical(vec3 d){
    return vec2(.5-atan(d.y,d.x)/(2.*PI),.5-asin(clamp(d.z,-1.,1.))/PI);
}
vec3 skyAt(vec3 d){return textureLod(sky,spherical(d),0.).rgb;}
vec3 courtyard(vec3 p,vec3 d,float blur){
    // Box-projected local reflection. Rays leaving the court use a separate sky.
    vec3 q=max((vec3(-30.,-29.52,.32)-p)/(d+1e-6),(vec3(30.,-9.6,23.1)-p)/(d+1e-6));
    float k=max(0.,min(min(q.x,q.y),q.z));
    vec3 r=p+d*k;
    vec3 sampleColor=textureLod(probe,spherical(normalize(r-vec3(.3,-19.5,2.245))),blur).rgb;
    if(r.z>23.06&&d.z>0.)sampleColor=skyAt(d);
    return sampleColor;
}
float hash(vec2 p){
    vec3 p3=fract(p.xyx*vec3(.1031,.103,.0973));
    p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
void main(){
    vec3 v=normalize(pos-eye);
    if(kind<0){outColor=vec4(display(skyAt(v)),1.);return;}
    vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
    if(reflected){
        n=-n;
        if(dot(pos,vec3(.001298,.044088,1.))+.305<-.087)discard;
    }
    float incidence=max(0.,dot(n,sun));
    float glancing=pow(1.-clamp(dot(-v,n),0.,1.),4.0);
    vec3 r=reflect(v,n);
    float fresnel=.055+.91*glancing;
    float skyview=.455+.145*n.z+.061*abs(n.x);
    float visible=light.x;
    float lit=sqrt(max(0.,incidence))*visible;
    vec3 illumination=(vec3(.95,1.,1.045)*skyview)*(.55+.45*light.y)+vec3(.84,.741,.628)*lit;
    vec3 c=paint*illumination;
    float alpha=1.;
    float dist=length(pos-eye);
    if(kind==1){
        vec2 uv=vec2(.5+pos.x/64.,.5-(pos.y+19.5)/24.);
        if(all(greaterThan(uv,vec2(.012)))&&all(lessThan(uv,vec2(.988)))){
            c=texture(ground,uv).rgb;
            float damp=clamp(texture(film,uv).r*1.137,0.,1.);
            float wet=smoothstep(.47,.965,damp);
            float grit=noise(pos.xy*42.)-.5;
            float detail=1.-smoothstep(2.,15.,dist);
            c+=detail*(1.-.73*wet)*(.078*grit+.032*(noise(pos.xy*12.)-.5));
            if(damp>.02){
                vec3 w=normalize(mix(n,vec3(0,0,1),.62)+vec3(grit,.5-noise(pos.yx*24.),0.)*(.046-.036*wet));
                vec3 ref=reflect(v,w);
                vec2 ripples=vec2(grit,.5-noise(pos.yx*23.))*(.008-.0066*wet);
                vec2 coord=gl_FragCoord.xy/canvasSize+ripples;
                vec3 spec=usePlane?texture(mirror,coord).rgb:vec3(0.);
                float edgeFade=smoothstep(0.,.026,min(min(coord.x,1.-coord.x),min(coord.y,1.-coord.y)));
                vec3 mirrorColor=mix(courtyard(pos,ref,3.7-2.8*wet),spec,float(usePlane)*.91*edgeFade);
                float edge=pow(1.-abs(dot(w,v)),4.);
                float amount=(.222+.681*edge)*damp*(.13+.87*wet);
                c=mix(c,mirrorColor,amount);
                float flash=max(0.,dot(ref,sun));
                c+=vec3(1.,.823,.582)*(.15+.85*damp)*smoothstep(.29,.5,c.r)*pow(flash,36.)*.44;
            }
        }
        if(abs(n.z)<.37)c*=.42;
        vec2 cap=pos.xy-(pos.x>8.?vec2(20.49,-21.19):vec2(-5.13,-24.3));
        float radius=length(cap);
        if(radius<.35){
            float grille=1.-smoothstep(.008,.012,abs(mod(cap.y+.0345,.069)-.0345));
            float slots=grille*(1.-smoothstep(.196,.218,abs(cap.x)))*(1.-step(.159,abs(cap.y)));
            c=mix(vec3(.319,.329,.321),vec3(.148,.154,.158),max(slots,step(.30,radius)));
            c+=.073*noise(pos.xy*93.);
            c*=.64+.36*max(n.z,0.);
        }
    }else if(kind==2||kind==3||kind==4||kind==5){
        bool isN=kind==2||kind==4;
        vec2 uv=vec2(.5+(isN?1.:-1.)*pos.x/60.,.5-(pos.z-11.5)/24.);
        vec3 plate=isN ? texture(north,uv).rgb:texture(south,uv).rgb;
        if(kind==4||kind==5)c=plate*(.93+.07*abs(n.y));
        else if(abs(n.y)>.93&&pos.y>-30.1&&pos.y< -9.1&&pos.z<23.6){
            c=plate;
            c+=(noise(pos.xz*59.)-.5)*.032*(1.-smoothstep(2.,10.,dist));
        }else{
            c*=.75;
        }
    }else if(kind==6){
        // Separate sash panes backed by real pleated drapery.
        vec3 p=clamp(pos,vec3(-29.7,-29.46,.49),vec3(29.7,-9.68,22.9));
        vec3 env=courtyard(p,r,1.32);
        c=env*vec3(.83,.956,1.)+vec3(.016,.028,.032);
        alpha=.216+.638*glancing;
    }else if(kind==7){
        vec3 env=courtyard(pos,r,1.7);
        c=env*.48+paint*vec3(.085,.13,.145);
        alpha=.32+.5*glancing;
    }else if(kind==8){
        c=paint*vec3(.149,.182,.21);
    }else if(kind==9){
        float wall=pos.y<-25.?.31:.98;
        c*=.79;
        c+=vec3(.061,.084,.105)*wall*(.6+.47*glancing);
        c+=skyAt(normalize(r+vec3(0,0,.32)))*(.08+.201*glancing);
        if(pos.z<3.88&&abs(pos.x)<25.&&pos.y>-29.56&&pos.y< -9.55){
            vec3 rp=clamp(pos,vec3(-29.7,-29.42,.48),vec3(29.7,-9.69,22.9));
            vec3 reflection=courtyard(rp,r,.94+noise(pos.xz*1.76));
            c=c*.33+reflection*vec3(.32,.392,.41)*(.882+.18*noise(pos.xz*vec2(38.,.56)));
        }
        if(pos.x>42.){
            c+=vec3(.048,.062,.066)+.13*smoothstep(10.,50.,pos.z);
        }
    }else if(kind==10){
        float level=smoothstep(1.,8.5,pos.z);
        float sunward=.18+.82*abs(dot(n,sun));
        float bright=smoothstep(-37.,-25.,pos.x);
        float cover=.26+.24*noise(pos.xy*1.24)+.46*level;
        float ambient=smoothstep(-51.,-32.,pos.x);
        c=paint*vec3(.974,.974,.714)*(.18+.74*sunward+.41*level)*cover*(.43+.57*ambient);
        c+=vec3(.09,.079,.032)*pow(sunward,3.)*level;
        c+=vec3(.19,.151,.089)*pow(abs(dot(r,sun)),18.);
    }else if(kind==11){
        c=paint*(.17+.23*abs(n.z)+.64*max(0.,dot(n,sun)))*(.42+.58*smoothstep(-49.,-31.,pos.x));
    }else if(kind==12){
        c=paint*(.41+.26*smoothstep(-29.,-19.,pos.y));
    }else if(kind==13){
        float bounce=pow(max(dot(sun,r),0.),32.);
        c+=vec3(1.,.93,.75)*(.136*visible*bounce+.045*glancing);
        c=c*.986/(1.+.564*max(c-.74,0.));
        if(pos.z>3.&&(pos.y> -11.||pos.y< -28.)&&abs(pos.x)<29.)c*=.957;
    }else if(kind==14){
        c=paint*.89;
    }else if(kind==15){
        c=paint*vec3(.6,.647,.681)*(.81+noise(pos.xy*4.)*.238);
    }
    if(pos.x< -31.&&kind!=10){
        float ambient=.55+.40*smoothstep(1.,12.,pos.z);
        c*=ambient;
        if(pos.z<1.7&&pos.x< -32.2)c*=.37;
    }
    float haze=smoothstep(12.,110.,dist)*.113;
    outColor=vec4(display(mix(c,vec3(.661,.733,.812),haze)),alpha);
}
`;var fe={arrival:{url:"./c4/arrival.webp?v=f07ca6818223",bytes:29736},courtyard:{url:"./c4/courtyard.webp?v=b4779fe9f6a9",bytes:237926},daylight:{url:"./c4/daylight.webp?v=58fc05b5e729",bytes:273788},"film-lite":{url:"./c4/film-lite.webp?v=60e412795728",bytes:32668},film:{url:"./c4/film.webp?v=d46850b07acb",bytes:101216},full:{url:"./c4/full.bin?v=0256147d42d4",bytes:1089390},"ground-lite":{url:"./c4/ground-lite.webp?v=78140fd60370",bytes:85018},ground:{url:"./c4/ground.webp?v=a1d734b3d809",bytes:347740},lite:{url:"./c4/lite.bin?v=94f73af3dec5",bytes:684958},"north-lite":{url:"./c4/north-lite.webp?v=a59cb78b9e77",bytes:72252},north:{url:"./c4/north.webp?v=b4f12e2e8acb",bytes:237934},original:{url:"./c4/original.webp?v=47232b96e7e9",bytes:224424},"probe-lite":{url:"./c4/probe-lite.webp?v=0e8fef938b27",bytes:41532},probe:{url:"./c4/probe.webp?v=2230790870a5",bytes:157190},shelter:{url:"./c4/shelter.webp?v=78fb4e0f8382",bytes:223576},sky:{url:"./c4/sky.webp?v=f1cab9d0d450",bytes:27422},"south-lite":{url:"./c4/south-lite.webp?v=42ae9f016645",bytes:41734},south:{url:"./c4/south.webp?v=f264814582dc",bytes:132666},windows:{url:"./c4/windows.webp?v=c461f5f10a3c",bytes:133846}};const W=fe,de={Ground:1,North:2,South:3,DrapeN:4,DrapeS:5,Pane:6,Showcase:7,Interior:8,Glazing:9,Leaves:10,Bark:11,Litter:12,Enamel:13,Aluminium:13,Pipe:13,Cycle:13,Metalwork:13,Type:14,Bitumen:15,Meadow:15};async function ve(n){const t=new Blob([n]).stream().pipeThrough(new DecompressionStream("gzip"));return le(await new Response(t).arrayBuffer())}async function me(n,t,h){const b=new Blob([n],{type:"image/webp"}),d=new Image;d.src=URL.createObjectURL(b);try{await d.decode()}finally{URL.revokeObjectURL(d.src)}const s=new ae(d);return s.flipY=!1,s.anisotropy=h,(t==="probe"||t==="sky")&&(s.wrapS=se),s.needsUpdate=!0,s}async function ye(n,t,h){const b=["ground","north","south","probe","sky","film"],d=[n?"lite":"full",...b.map(c=>n&&c!=="sky"?c+"-lite":c)],s=d.reduce((c,e)=>c+W[e].bytes,0),i=d.map(()=>0),[u,...r]=await Promise.all(d.map(async(c,e)=>{const l=await Q(W[c],a=>{i[e]=Math.max(i[e],a),h(4+84*i.reduce((f,v)=>f+v,0)/s)});return e===0?ve(l):me(l,b[e-1],t)}));return{...u,textures:Object.fromEntries(b.map((c,e)=>[c,{value:r[e]}]))}}async function be(n,t,h,b){if(typeof DecompressionStream!="function")throw Error("gzip unavailable");const{meta:d,decode:s,textures:i}=await ye(h,Math.min(h?2:8,t.capabilities.getMaxAnisotropy()),b),u=new Z,r=new G,c=new G;for(const o of[r,c])o.matrix.copy(H),o.matrixAutoUpdate=!1,u.add(o);const e=new O,l=new P,a=new $,f=new _,v=new _,g=h?null:new ee(1,1),m={...i,eye:{value:l},axes:{value:a},canvasSize:{value:v},viewport:{value:f},sun:{value:new P().fromArray(d.sun)},mirror:{value:null},reflected:{value:!1},usePlane:{value:!1},linearTarget:{value:!1}},k=new Map;function V(o,z=!1){const S=o+(z?100:0);if(k.has(S))return k.get(S);const C=o===6||o===7,T=new te({glslVersion:re,vertexShader:pe,fragmentShader:ue,defines:z?{GROVE:1}:{},uniforms:{...m,kind:{value:o}},transparent:C,depthWrite:o>=0&&!C,depthTest:o>=0,side:oe,forceSinglePass:!0});return k.set(S,T),T}const R=[];for(const o of d.parts){const{position:z,color:S,light:C,indices:T}=s(o),A=new j;A.setAttribute("position",new L(z,3)),A.setAttribute("pigment",new L(S,3,!0)),A.setAttribute("visibility",new L(C,2,!0)),A.setIndex(new L(T,1));const M=de[o.m]||0,y=V(M,o.i.length>0),U=o.i.length?new ne(A,y,o.i.length):new q(A,y);o.i.forEach((K,Y)=>U.setMatrixAt(Y,new O().set(...K,0,0,0,1))),U.name="C4 / "+o.m,U.renderOrder=M,U.castShadow=o.core&&["North","South","Paint","Reveal","Metalwork"].includes(o.m),([1,12,15].includes(M)||o.m==="Chisel"||o.m==="Paving")&&R.push(U),(o.core?r:c).add(U)}const I=new j;I.setAttribute("position",new L(new Float32Array(9),3));const p=new q(I,V(-1));p.frustumCulled=!1,p.renderOrder=-1e3,u.add(p);const w=new P(.0012964,.044045,.999028).normalize(),x=new P;function J(o,z,S,C){const T=z?u:n;if(r.parent!==T&&T.add(r),r.visible=z||S,!r.visible)return;o.updateMatrixWorld(),e.multiplyMatrices(X,o.matrixWorld),l.setFromMatrixPosition(e),a.setFromMatrix4(e);for(let M=6;M<9;M++)a.elements[M]*=-1;const A=Math.tan(E.degToRad(o.fov*.5));if(f.set(A*o.aspect,A),t.getDrawingBufferSize(v),m.linearTarget.value=!z&&C,m.usePlane.value=!1,!!z){if(g&&a.elements[8]<Math.sin(E.degToRad(o.fov*.5))){const M=Math.min(.51,920/Math.max(v.x,v.y));g.setSize(Math.max(1,Math.floor(v.x*M)),Math.max(1,Math.floor(v.y*M))),m.mirror.value=null,m.reflected.value=!0,l.addScaledVector(w,-2*(l.dot(w)+.30474));for(let y=0;y<9;y+=3)x.fromArray(a.elements,y).reflect(w).toArray(a.elements,y);for(const y of R)y.visible=!1;t.setRenderTarget(g),t.render(u,o),t.setRenderTarget(null);for(const y of R)y.visible=!0;m.reflected.value=!1,m.mirror.value=g.texture,m.usePlane.value=!0,l.setFromMatrixPosition(e),a.setFromMatrix4(e);for(let y=6;y<9;y++)a.elements[y]*=-1}t.render(u,o)}}return{update:J,walker:ce(d)}}export{be as loadCourt};
