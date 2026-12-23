precision highp float;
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
            float aggregate=noise(pos.xy*14.8)+.41*noise(pos.xy*87.)-.705;
            c+=detail*(1.-.73*wet)*(.077*grit+.041*aggregate);
            vec2 patchUV=pos.xy-(pos.x>8.?vec2(26.85,-21.61):vec2(-7.7,-17.24));
            float edge=length(patchUV)+.097*aggregate;
            float repair=1.-smoothstep(1.082,1.143,edge);
            c*=mix(vec3(1.),vec3(.90,.923,.848)+.084*grit,repair);
            c+=.019*(1.-smoothstep(0.,.077,abs(edge-1.137)));
            damp*=1.-.25*repair;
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
        float haze=noise(pos.xy*1.57)*.65+noise(pos.xy*9.6)*.35;
        vec3 env=courtyard(pos,r,1.+haze);
        c=env*vec3(.51,.598,.67)+paint*vec3(.133,.178,.21);
        c+=.032*(noise(pos.xy*129.)-.5);
        alpha=.142+.124*haze+.418*glancing;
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
