precision highp float;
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
