// Shared road coordinates in metres. Film and wet tracks should continue
// across the courtyard clip even when the map is still streaming.
export const wheelTracks=`
 float roadsideHash(vec2 p){
    vec3 a=fract(p.xyx*vec3(.102,.104,.097));
    a+=dot(a,a.yzx+31.32);
    return fract((a.x+a.z)*a.y);
 }
 float roadside(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(roadsideHash(i),roadsideHash(i+vec2(1.,0.)),f.x),
               mix(roadsideHash(i+vec2(0.,1.)),roadsideHash(i+1.),f.x),f.y);
 }
 float roadSnow(vec2 p){
    float dist=p.x-33.46-.103*sin(.34*p.y)-.068*sin(.773*p.y);
    float slim=abs(dist+.286-.00077*(p.y+21.)*(p.y+22.));
    float tyre=min(abs(abs(dist)-.762),abs(slim-.648));
    float ice=roadside(p*vec2(7.65,.127));
    float patchy=roadside(p*vec2(2.2,.328));
    float gravel=roadside(p*18.)-.5;
    float tyreMask=1.-smoothstep(.012,.139,tyre+.071*gravel+.03*patchy);
    float compact=1.-smoothstep(.76,2.55,abs(dist));
    float powder=.264+.22*ice+.35*patchy+.31*gravel+.258*roadside(p*.68);
    return smoothstep(.205,.982,powder-.39*compact-.355*tyreMask);
 }
`
