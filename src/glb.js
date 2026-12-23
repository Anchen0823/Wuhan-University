import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'

// Unpack vertex streams off the input and animation thread. Use the
// built-in synchronous fallback on runtimes without worker support.
if(window.__WHU_LOCAL__&&typeof Worker==='function'&&MeshoptDecoder.useWorkers){
 try{MeshoptDecoder.useWorkers(Math.min(3,Math.max(1,Math.floor((navigator.hardwareConcurrency||4)/4))))}
 catch{MeshoptDecoder.useWorkers(0)}
}
export const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
