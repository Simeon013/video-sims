// Moteur commun : lit une simulation precalculee et la rend image par image
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
const W=1080,H=1920;
export function base({fond=0x222233,fov=30,ombre=12,env=.55,lum=2.6,expo=1}={}){
  const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}); r.setSize(W,H); document.body.appendChild(r.domElement);
  r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap; r.toneMapping=THREE.NeutralToneMapping; r.toneMappingExposure=expo;
  const s=new THREE.Scene(); s.background=new THREE.Color(fond); const p=new THREE.PMREMGenerator(r); s.environment=p.fromScene(new RoomEnvironment(),.04).texture; s.environmentIntensity=env;
  const c=new THREE.PerspectiveCamera(fov,W/H,.1,300); const l=new THREE.DirectionalLight(0xfff4e6,lum); l.castShadow=true; l.shadow.mapSize.set(2048,2048); l.shadow.radius=5; l.shadow.bias=-.0004; l.shadow.normalBias=.02;
  Object.assign(l.shadow.camera,{left:-ombre,right:ombre,top:ombre,bottom:-ombre,near:1,far:80}); s.add(l,l.target); return {r,s,c,l};
}
export {THREE,RoundedBoxGeometry,W,H};
