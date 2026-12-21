// Build from the pinned Three.js dependency. Browser runs a bundled, self-hosted ES module.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
const stage = document.getElementById("ka-stage");
const canvas = document.getElementById("ka-scene");
const home = document.querySelector("[data-motion-home]");
if (stage && canvas && home) {
  try {initScene();} catch (error) {
    // Keep the optimized 3D still image visible if WebGL is unavailable.
    console.info("Kaizen 3D scene unavailable; using still image.",error.message);
  }
}
function initScene() {
  const renderer = new THREE.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:"low-power"});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1,1.5));
  renderer.setClearColor(0x000000,0);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35,1,.1,100);
  camera.position.set(4.5,3.3,9.4);
  camera.lookAt(0,0,0);

  // A procedural studio environment provides realistic metallic reflections, with no external textures.
  const pmrem = new THREE.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  const environment = pmrem.fromScene(room,.045);
  scene.environment = environment.texture;
  scene.environmentIntensity = 1.05;
  room.dispose();
  pmrem.dispose();

  scene.add(new THREE.HemisphereLight(0xcbfaff,0x122232,1.8));
  const key = new THREE.DirectionalLight(0xffe2ad,3.0);
  key.position.set(-4,7,5);scene.add(key);
  const rim = new THREE.DirectionalLight(0x89d8ec,2.4);
  rim.position.set(4,2,-4);scene.add(rim);
  const fill = new THREE.DirectionalLight(0xe5e4ff,.8);
  fill.position.set(-6,-2,-4);scene.add(fill);

  const sculpture = new THREE.Group();
  scene.add(sculpture);
  const material = (color,metalness,roughness,clearcoat=.15) => new THREE.MeshPhysicalMaterial({color,metalness,roughness,clearcoat,clearcoatRoughness:.22});
  const gold = material(0xe6b861,.86,.25,.4);
  const brushedGold = material(0xab7939,.83,.38,.2);
  const darkBlue = material(0x16394f,.62,.36,.4);
  const teal = material(0x68c0b6,.48,.27,.65);
  const edgeMaterial = material(0xbfe4db,.64,.23,.4);
  const navyDetails = material(0x0d273c,.45,.44);
  const thinGold = new THREE.MeshStandardMaterial({color:0xe5b866,metalness:.75,roughness:.3,emissive:0x704b0e,emissiveIntensity:.2});
  const thinTeal = new THREE.MeshStandardMaterial({color:0x83d9d3,metalness:.32,roughness:.27,emissive:0x2e7d75,emissiveIntensity:.35});

  // Three physically modeled floating chip layers. Each has bevels, a contrasting edge and pins.
  const layers = [];
  const plate = (y,size,topColor,edgeColor,angle) => {
    const group = new THREE.Group();
    const body = new THREE.Mesh(new RoundedBoxGeometry(size,.22,size,4,.09),topColor);
    group.add(body);
    const trim = new THREE.Mesh(new RoundedBoxGeometry(size+.045,.052,size+.045,3,.024),edgeColor);
    trim.position.y=-.08;group.add(trim);
    const face = new THREE.Mesh(new RoundedBoxGeometry(size*.78,.028,size*.78,3,.012),topColor);
    face.position.y=.126;group.add(face);
    const pinGeo = new RoundedBoxGeometry(.075,.055,.28,2,.018);
    for(let i=0;i<7;i++){
      for(const sign of [-1,1]){
        const pin = new THREE.Mesh(pinGeo,edgeColor);
        pin.position.set((i-3)*size*.109,-.025,sign*(size/2+.06));group.add(pin);
      }
    }
    for(const sign of [-1,1]){
      const detail = new THREE.Mesh(new RoundedBoxGeometry(.34,.035,.075,2,.015),navyDetails);
      detail.position.set(sign*size*.27,.145,-size*.26);group.add(detail);
    }
    group.position.y=y;group.rotation.y=angle;sculpture.add(group);layers.push({group,y});
  };
  plate(-1.54,2.40,darkBlue,edgeMaterial,.15);
  plate(-1.08,2.15,brushedGold,gold,.32);
  plate(-.62,1.92,teal,edgeMaterial,.48);

  // The continuous learning sculpture: a brushed-metal, true 3D torus knot.
  const knotGroup = new THREE.Group();
  const knot = new THREE.Mesh(new THREE.TorusKnotGeometry(.75,.215,176,24,2,3),gold);
  knot.rotation.set(.48,-.33,.24);
  knotGroup.add(knot);
  knotGroup.position.y=.84;sculpture.add(knotGroup);

  const orbitGroup = new THREE.Group();
  orbitGroup.position.y=.6;orbitGroup.rotation.set(.72,.12,.15);sculpture.add(orbitGroup);
  const orbit = new THREE.Mesh(new THREE.TorusGeometry(1.66,.014,8,132),thinTeal);
  orbitGroup.add(orbit);
  const orbit2 = new THREE.Mesh(new THREE.TorusGeometry(1.87,.01,8,132),thinGold);
  orbit2.rotation.set(.56,.81,.1);orbitGroup.add(orbit2);
  const satellite = new THREE.Mesh(new THREE.SphereGeometry(.135,24,16),gold);orbitGroup.add(satellite);
  const satellite2 = new THREE.Mesh(new THREE.SphereGeometry(.09,20,16),teal);orbitGroup.add(satellite2);
  const flecks = new THREE.Group();sculpture.add(flecks);
  for(let i=0;i<18;i++){
    const a=i*2.39996323;
    const y=-1.35+(i/17)*3;
    const radius=1.65+(i%4)*.13;
    const s = new THREE.Mesh(new THREE.SphereGeometry(i%5===0?.042:.022,8,6),i%3===0?thinGold:thinTeal);
    s.position.set(Math.cos(a)*radius,y,Math.sin(a)*radius);flecks.add(s);
  }

  let paused=home.classList.contains("ka-motion-paused")||window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let visible=true, frame=0,last=0,elapsed=0,drag=null,dragYaw=0,dragPitch=0,autoYaw=-.4;
  let currentYaw=autoYaw,currentPitch=0;
  function resize() {
    const w=stage.clientWidth,h=stage.clientHeight;
    if(!w||!h)return;
    renderer.setSize(w,h,false);camera.aspect=w/h;
    // Keep the whole sculpture in the mobile viewport, including orbit rings.
    camera.zoom = Math.min(1.12,Math.max(.72,.87*camera.aspect+.22));
    camera.updateProjectionMatrix();
    renderFrame();
  }
  function renderFrame() {
    sculpture.rotation.y=currentYaw;
    sculpture.rotation.x=currentPitch;
    const breathe=Math.sin(elapsed*.9);
    layers.forEach(({group,y},i)=>{group.position.y=y+Math.sin(elapsed*1.15+i*.74)*.055;});
    knotGroup.position.y=.84+breathe*.105;
    knot.rotation.y=-.33+elapsed*.31;
    knot.rotation.z=.24+Math.sin(elapsed*.5)*.12;
    orbitGroup.rotation.z=.15+elapsed*.13;
    satellite.position.set(Math.cos(elapsed*.66)*1.66,Math.sin(elapsed*.66)*1.66,0);
    satellite2.position.set(Math.cos(-elapsed*.43+2.1)*1.87,Math.sin(-elapsed*.43+2.1)*1.87,.14);
    flecks.rotation.y=elapsed*.08;
    renderer.render(scene,camera);
  }
  function loop(now) {
    frame=0;
    if(paused||!visible||document.hidden)return;
    if(last&&now-last<25){frame=requestAnimationFrame(loop);return;}
    const dt=last?Math.min((now-last)/1000,.05):0;last=now;elapsed+=dt;
    autoYaw+=dt*.17;
    currentYaw+=(autoYaw+dragYaw-currentYaw)*.11;
    currentPitch+=(dragPitch-currentPitch)*.11;
    renderFrame();
    frame=requestAnimationFrame(loop);
  }
  function sync(){
    if(frame){cancelAnimationFrame(frame);frame=0;}
    last=0;
    if(!paused&&visible&&!document.hidden)frame=requestAnimationFrame(loop);
    else renderFrame();
  }
  canvas.addEventListener("pointerdown",e=>{
    if(e.button!==0&&e.pointerType==="mouse")return;
    drag={id:e.pointerId,x:e.clientX,y:e.clientY};
    try{canvas.setPointerCapture(e.pointerId);}catch{}
  });
  canvas.addEventListener("pointermove",e=>{
    if(!drag||drag.id!==e.pointerId)return;
    dragYaw+=(e.clientX-drag.x)*.012;
    dragPitch=THREE.MathUtils.clamp(dragPitch+(e.clientY-drag.y)*.007,-.5,.5);
    drag.x=e.clientX;drag.y=e.clientY;
    if(paused){currentYaw=autoYaw+dragYaw;currentPitch=dragPitch;renderFrame();}
  });
  const stop=e=>{if(drag?.id===e.pointerId)drag=null;};
  ["pointerup","pointercancel","lostpointercapture"].forEach(name=>canvas.addEventListener(name,stop));
  home.addEventListener("ka-motion-change",e=>{paused=e.detail.paused;sync();});
  document.addEventListener("visibilitychange",sync);
  if("IntersectionObserver" in window)new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;sync();},{rootMargin:"100px"}).observe(stage);
  if("ResizeObserver" in window)new ResizeObserver(resize).observe(stage);else window.addEventListener("resize",resize);
  canvas.addEventListener("webglcontextlost",e=>{e.preventDefault();if(frame)cancelAnimationFrame(frame);frame=0;visible=false;stage.classList.remove("ka-scene-ready");document.getElementById("ka-scene-help").hidden=true;});
  resize();
  stage.classList.add("ka-scene-ready");
  document.getElementById("ka-scene-help").hidden=false;
  sync();
}
