// The southern curve, competition track, practice courts and grass are
// painted on one plane. Use the same metre frame as the Blender layout.
export const sportsFinish=`
 vec2 yard=pos.xz-vec2(-411.,1107.);
 vec2 m=abs(yard);
 float curve=length(vec2(m.x,max(0.,m.y-42.195)));
 float infield=1.-smoothstep(34.4,34.6,max(m.x,m.y-18.9));
 float court=1.-smoothstep(8.1,8.2,max(m.x-6.66,abs(m.y-64.85)));
 float lane=smoothstep(36.24,36.48,curve)*(1.-smoothstep(46.45,46.76,curve));
 float clear=1.-smoothstep(.06,.31,length(fwidth(pos)));
 vec3 detail=texture2D(patina,mat2(.79,-.62,.62,.79)*yard*.168).rgb-.5;
 float quartz=texture2D(finish,yard*1.415+detail.xy*.039).r-.5;
 float haze=texture2D(patina,yard*.043).g-.5;
 float fleck=noise3(pos*121.7)-.5;
 float rubber=1.+.37*detail.g+.267*haze+clear*(.97*quartz+.576*fleck);
 float pile=texture2D(patina,yard*vec2(3.77,.84)).g-.5;
 float nap=1.+.382*detail.b+.278*haze+clear*(.88*pile+.621*fleck);
 float dry=smoothstep(.23,.49,detail.g+.481*haze);
 float pigment=1.-smoothstep(.3,.8,dot(diffuseColor.rgb,vec3(.29,.6,.11)));
 vec3 grass=mix(vec3(.752,.835,.78),vec3(1.101,.888,.766),dry)*nap;
 vec3 pavers=mix(vec3(.821,.841,.842),vec3(.769,.855,.94),court)*rubber;
 diffuseColor.rgb*=clamp(mix(vec3(.93),mix(pavers,grass,infield),pigment),.38,1.447);
 roughnessFactor=clamp(.692+.234*infield+.12*quartz+.065*detail.g,.45,1.);
 if(winter>.01){
  // Irregular traffic paths fan out from the stairs. The stripes below
  // the pitch remain faintly visible through compacted, wet snow.
  vec2 drift=texture2D(patina,yard*.093).rg-.5;
  vec2 st=yard+drift*.081;
  float a=texture2D(pressure,st/9.18).r;
  float b=texture2D(pressure,mat2(.361,.932,-.932,.361)*st/8.56+.147).r;
  float entrance=1.-smoothstep(.7,4.1,min(m.x,abs(m.x-32.2)));
  float stands=smoothstep(76.,86.,m.y);
  float play=.3+.48*court+.28*lane+.307*stands;
  float traffic=clamp(play+.33*entrance*stands+.322*haze+.18*drift.y,.12,1.);
  float tiny=texture2D(patina,st*1.34).g-.5;
  float pressureLevel=max(a,b*traffic)+.16*min(a,b)+.21*tiny;
  float shape=pressureLevel*(.4+.77*traffic)+.329*detail.g+.156*drift.x+.11*quartz;
  float crust=smoothstep(.207,.693,shape);
  float slush=smoothstep(.54,.91,shape+.24*detail.g);
  float e=1.-smoothstep(.02,.65,length(fwidth(pos)));
  vec3 powder=vec3(1.147,1.155,1.127)*(1.+.11*drift.y+.154*tiny+.062*quartz);
  vec3 base=mix(diffuseColor.rgb*.577,vec3(.134,.139,.131),.31);
  diffuseColor.rgb=mix(powder,base,clamp(.067+.65*crust+.46*slush+.07*traffic,0.,1.));
  vec2 ridge=vec2(dFdx(crust),dFdy(crust));
  normal=normalize(normal+vec3(.26*e*ridge,0.));
  roughnessFactor=mix(.881,.247,slush);
 }
`
