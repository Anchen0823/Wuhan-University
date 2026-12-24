// Road coordinates come from the exact centreline used by the mesh builder.
// x is crossfall distance and y is the distance along a particular strip.
// A zero UV denotes other uses of the paving material across the campus.
export const slush=`
 if(laneCoord.x>.001&&facingUp>.74){
   float band=floor(laneCoord.y*4.);
   vec2 road=vec2(laneCoord.x*8.-4.,fract(laneCoord.y*4.)*192.-.5);
   float w=road.x;
   float d=road.y;
   bool onFoot=band>2.5;
   bool parking=abs(band-2.)<.5;
   bool two=abs(band-1.)<.5;
   float halfSpan=onFoot?1.645:(band<.5?2.438:3.33);
   float shoulder=halfSpan-abs(w);
   float glaze=smoothstep(.084,.716,shoulder);
   vec2 debris=texture2D(patina,road*vec2(.57,.218)).rg-.5;
   vec2 grainField=texture2D(patina,road*vec2(2.46,.171)+.217).rg-.5;
   float sand=texture2D(finish,road*vec2(2.53,.72)+.223).g-.5;
   float noiseSum=sand*.293+debris.g*.343+.45*grainField.r+.17*(soil-.5);
   float drift=.126*sin(d*.246)+.064*sin(d*.495)+.16*debris.r+.04*sand;
   float offset=two?1.385:0.;
   float wheel=abs(abs(w-offset-drift)-.768);
   float returnWheel=abs(abs(w+offset+.14+drift*.656)-.681);
   float rut=min(wheel,returnWheel);
   float laneFloor=onFoot?0.:1.-smoothstep(.116,.29,rut+.04*noiseSum);
   float water=laneFloor*smoothstep(-.427,.362,debris.r+grainField.g+.184);
   vec3 dryRoad=diffuseColor.rgb;
   diffuseColor.rgb*=.856+.144*glaze+.058*noiseSum-.086*water;
   roughnessFactor=mix(roughnessFactor,.514,.38*water);
   if(winter>.01){
     vec2 grid=road+debris*.054+grainField*.017;
     float march=texture2D(pressure,grid/9.18).r;
     float scuff=texture2D(pressure,mat2(.779,.627,-.627,.779)*grid/8.72+.371).r;
     float steps=max(march,scuff*.91);
     float edge=smoothstep(1.02,1.64,abs(w)-.174*debris.g);
     float nearCars=parking?smoothstep(.83,1.667,abs(w)):.0;
     float bootLane=onFoot?.93-.32*edge:.26+.48*edge+.25*nearCars;
     float compressed=smoothstep(.174,.813,steps+.142*noiseSum)*bootLane;
     float plough=1.-smoothstep(.039,.431,shoulder+.114*debris.r);
     float fine=1.-smoothstep(.018,.088,length(fwidth(road)));
     float tread=sin((d+.57*abs(rut-.065))*93.)+cos((d-.69*rut)*94.);
     float hairline=sin(rut*156.4+.25*sand);
     float stripe=1.-smoothstep(.022,.134,rut+.023*sand);
     float wear=onFoot?0.:laneFloor*(.577+.37*stripe+.094*grainField.g+
                fine*(.062*tread+.052*hairline));
     float roadLoad=onFoot?.83:(parking?.377:.429);
     roadLoad+=.384*edge+.245*plough+.172*nearCars;
     roadLoad+=.725*noiseSum+.046*fine*(luma-.5);
     roadLoad-=.634*wear+.59*compressed;
     float ice=smoothstep(.008,.329,roadLoad);
     float blanket=smoothstep(.284,1.05,roadLoad);
     float grit=clamp(.191*soil+.195*grainField.g+.16*sand+.144*debris.g,-.3,.3);
     vec3 clay=vec3(.301,.237,.204)*(.93+grit);
     vec3 frozen=vec3(.966,1.,1.053)*(1.+.213*debris.r+.092*grainField.g+.143*sand);
     vec3 roadBed=mix(dryRoad*.87,clay,.14);
     vec3 soilIce=mix(roadBed,clay,.585+.276*grit);
     vec3 slush=mix(roadBed,soilIce,ice);
     slush=mix(slush,frozen,blanket);
     float nearGate=0.;
     if(pos.x< -958.&&band<.5){
       vec2 apron=(inCourt*vec4(pos,1.)).xy;
       nearGate=(1.-smoothstep(2.26,3.15,abs(apron.x-33.46)))*
                 (1.-smoothstep(16.,23.,abs(apron.y+19.5)));
       vec3 linked=mix(dryRoad,vec3(.89,.913,.947)*(.84+.33*luma),roadSnow(apron));
       slush=mix(slush,linked,nearGate);
     }
     float ridges=(blanket-.4*compressed-.47*wear)*(1.-nearGate);
     normal=normalize(normal+vec3(.31*micro*vec2(dFdx(ridges),dFdy(ridges)),0.));
     roughnessFactor=mix(.285,.854,clamp(.16+blanket+.24*ice-.227*wear,0.,1.));
     diffuseColor.rgb=slush;
   }
 }`
