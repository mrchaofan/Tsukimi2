import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

const get=id=>document.getElementById(id)
const status=get('status'), stage=get('stage'), buttons=[...document.querySelectorAll('button[data-view]')]
function fail(e){
  status.hidden=false
  status.textContent='无法显示模型，请使用支持 WebGL 2 的浏览器打开。'
  status.setAttribute('aria-busy','false')
  console.error(e)
}
function unpack(){
  const tag=get('binary'), text=tag.textContent.trim()
  tag.remove()
  if(Uint8Array.fromBase64) return Uint8Array.fromBase64(text).buffer
  const bytes=new Uint8Array(3*text.length/4-(text.endsWith('==')?2:text.endsWith('=')?1:0))
  for(let pos=0,offset=0;pos<text.length;pos+=1048576){
    const slice=atob(text.slice(pos,pos+1048576))
    for(let n=0;n<slice.length;n++) bytes[offset++]=slice.charCodeAt(n)
  }
  return bytes.buffer
}
function lights(scene){
  scene.add(new T.HemisphereLight(0xfffaf9,0xd2c5cc,1.04))
  const origin=new T.Object3D()
  origin.position.set(0,.86,0)
  scene.add(origin)
  function lamp(color,intensity,x,y,z){
    const l=new T.DirectionalLight(color,intensity)
    l.target=origin
    l.position.set(x,y,z)
    scene.add(l)
    return l
  }
  const key=lamp(0xfff3e8,1.66,-1.9,3.15,3.15)
  key.castShadow=true
  key.shadow.mapSize.setScalar(2048)
  key.shadow.normalBias=.0011
  key.shadow.bias=-.00013
  Object.assign(key.shadow.camera,{left:-.62,right:.62,bottom:-1,top:1,near:1.1,far:7.4})
  key.shadow.camera.updateProjectionMatrix()
  lamp(0xe3ebff,.83,2.7,2.2,1.9)
  lamp(0xf5f4ff,1.85,1.6,2.6,-2.35)
  lamp(0xffefde,.61,-1.55,1.1,-2)
  const w=192,h=96,pixels=new Float32Array(w*h*4)
  const box=(x,y,rx,ry)=>Math.exp(-((x/rx)**6+(y/ry)**6))
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
    const x=i/w,y=j/h
    const p=.14+.35*y+3*box(x-.69,y-.61,.067,.13)+2.4*box(x-.29,y-.57,.047,.18)+2.8*box(x-.93,y-.82,.17,.09)
    pixels.set([p,p,p,1],4*(j*w+i))
  }
  const map=new T.DataTexture(pixels,w,h,T.RGBAFormat,T.FloatType)
  map.mapping=T.EquirectangularReflectionMapping
  map.needsUpdate=true
  scene.environment=map
  scene.environmentIntensity=.32
}
function ground(scene,minY){
  const tex=document.createElement('canvas')
  tex.width=256;tex.height=256
  const ctx=tex.getContext('2d')
  const rg=ctx.createRadialGradient(128,128,0,128,128,126)
  for(let [r,a] of [[0,.38],[.22,.24],[.52,.11],[1,0]])rg.addColorStop(r,'rgba(45,37,46,'+a+')')
  ctx.fillStyle=rg;ctx.fillRect(0,0,256,256)
  const s=new T.Mesh(new T.PlaneGeometry(.84,.64),new T.MeshBasicMaterial({map:new T.CanvasTexture(tex),depthWrite:false,transparent:true,toneMapped:false}))
  s.rotation.x=-Math.PI/2
  s.position.set(.014,minY-.0007,-.04)
  scene.add(s)
}
async function main(){
  const renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'})
  renderer.setClearColor(0,0)
  renderer.shadowMap.enabled=true
  renderer.shadowMap.autoUpdate=false
  renderer.shadowMap.needsUpdate=true
  renderer.shadowMap.type=T.PCFSoftShadowMap
  renderer.toneMapping=T.NeutralToneMapping
  renderer.toneMappingExposure=1.04
  stage.appendChild(renderer.domElement)
  const scene=new T.Scene(), camera=new T.OrthographicCamera(-1,1,1,-1,.015,20)
  lights(scene)
  const payload=await new GLTFLoader().parseAsync(unpack(),'')
  const model=payload.scene
  scene.add(model)
  model.traverse(obj=>{
    if(!obj.isMesh)return
    obj.castShadow=!obj.material?.transparent&&!/浮丝|空气刘海|鬓角|睫/.test(obj.name)
    obj.receiveShadow=true
    // Some exporters omit the fabric sheen weight, leaving only a white tint.
    for(const m of Array.isArray(obj.material)?obj.material:[obj.material]){
      if(m?.sheen===1 && m.sheenColor?.r>.98 && m.sheenColor.g>.98 && m.sheenColor.b>.98){
        m.sheenColor.multiplyScalar(/Silk|Garnet|Ivory/.test(m.name)?.16:.078)
      }
    }
  })
  const bounds=new T.Box3().setFromObject(model), center=bounds.getCenter(new T.Vector3())
  const span=bounds.getSize(new T.Vector3()),height=span.y
  ground(scene,bounds.min.y)
  const radius=3.5,fullPolar=Math.PI/2-.019
  camera.position.setFromSphericalCoords(radius,fullPolar,0).add(center)
  const orbit=new OrbitControls(camera,renderer.domElement)
  orbit.target.copy(center)
  orbit.enableDamping=false
  orbit.zoomToCursor=true
  orbit.minZoom=.40
  orbit.maxZoom=24
  orbit.zoomSpeed=.84
  orbit.rotateSpeed=.72
  orbit.autoRotateSpeed=1.15
  orbit.update()
  let preset='front',anim=null,raf=0,prev=0,faceZoom=5.3
  function draw(){
    if(!raf)raf=requestAnimationFrame(frame)
  }
  function frame(t){
    raf=0
    if(anim){
      const v=Math.min(1,(t-anim.t)/460),k=v*v*(3-2*v)
      const delta=anim.end.clone().sub(anim.start).multiplyScalar(k)
      orbit.target.copy(anim.start).add(delta)
      camera.zoom=T.MathUtils.lerp(anim.zoom,anim.finalZoom,k)
      camera.position.setFromSphericalCoords(radius,T.MathUtils.lerp(anim.polar,anim.finalPolar,k),anim.azimuth+k*anim.arc).add(orbit.target)
      camera.updateProjectionMatrix()
      orbit.update()
      if(v>=1) anim=null
    }else if(orbit.autoRotate)orbit.update(Math.min(.05,(t-prev)*.001))
    renderer.render(scene,camera)
    prev=t
    if(anim||orbit.autoRotate)draw()
  }
  function activate(name){
    preset=name
    for(let b of buttons)b.setAttribute('aria-pressed',String(name===b.dataset.view))
  }
  function resize(){
    const w=stage.clientWidth,h=stage.clientHeight
    if(!w||!h)return
    renderer.setPixelRatio(Math.min(2,Math.max(window.devicePixelRatio||1,1.7),Math.sqrt(6200000/(w*h))))
    renderer.setSize(w,h,false)
    const nav=document.querySelector('nav').getBoundingClientRect()
    const bottom=nav.left>stage.getBoundingClientRect().left+w*.8?Math.max(12,.046*h):h-nav.top+Math.max(14,.028*h)
    const top=Math.max(w<560&&!document.body.classList.contains('compare')?74:16,.046*h)
    const frameH=Math.max(height*h/Math.max(1,h-top-bottom),1.17*Math.max(span.x,span.z)*h/w)
    camera.top=frameH*.5
    camera.bottom=-camera.top
    camera.left=-frameH*w/(2*h)
    camera.right=-camera.left
    camera.setViewOffset(w,h,0,(bottom-top)*.5,w,h)
    faceZoom=Math.min(4.66,.15*frameH*w/(height*.024*h))
    if(preset==='face'&&!anim)camera.zoom=faceZoom
    camera.updateProjectionMatrix()
    draw()
  }
  function spin(value){
    orbit.autoRotate=value
    get('spin').setAttribute('aria-pressed',String(value))
    if(value){anim=null;activate('');draw()}
  }
  function choose(name){
    spin(false)
    activate(name)
    const angle={front:0,side:Math.PI/2,back:Math.PI,face:0}[name],azimuth=orbit.getAzimuthalAngle()
    const diff=angle-azimuth
    let arc=Math.atan2(Math.sin(diff),Math.cos(diff))
    if(Math.abs(arc+Math.PI)<.00001)arc=Math.PI
    const target=center.clone()
    if(name==='face')target.set(center.x,bounds.min.y+.932*height,center.z+.024*height)
    anim={t:performance.now()-(matchMedia('(prefers-reduced-motion: reduce)').matches?500:0),azimuth,arc,
      start:orbit.target.clone(),end:target,polar:orbit.getPolarAngle(),finalPolar:name==='face'?Math.PI/2:fullPolar,zoom:camera.zoom,finalZoom:name==='face'?faceZoom:1}
    draw()
  }
  orbit.addEventListener('change',()=>{if(!anim&&!orbit.autoRotate)draw()})
  orbit.addEventListener('start',()=>{anim=null;activate('');spin(false)})
  for(let b of buttons)b.onclick=()=>choose(b.dataset.view)
  const grey=new T.MeshStandardMaterial({color:0xbbb7b4,roughness:.69,side:T.DoubleSide})
  const saved=new Map()
  model.traverse(o=>{if(o.isMesh)saved.set(o,o.material)})
  get('clay').onclick=()=>{
    const active=get('clay').getAttribute('aria-pressed')!=='true'
    get('clay').setAttribute('aria-pressed',String(active))
    for(let [o,m] of saved)o.material=active?grey:m
    renderer.shadowMap.needsUpdate=true
    draw()
  }
  get('ref').onclick=()=>{
    const active=document.body.classList.toggle('compare')
    get('reference').hidden=!active
    get('ref').setAttribute('aria-pressed',String(active))
    resize()
  }
  get('home').onclick=()=>choose('front')
  get('spin').onclick=()=>spin(!orbit.autoRotate)
  window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey)return
    if('1234'.includes(e.key)&&e.key.length===1)choose(buttons[Number(e.key)-1].dataset.view)
    if(e.key==='Escape'||e.key==='Home')choose('front')
  })
  window.addEventListener('resize',resize)
  resize()
  renderer.render(scene,camera)
  status.hidden=true
  status.setAttribute('aria-busy','false')
  for(let b of document.querySelectorAll('button'))b.disabled=false
  renderer.domElement.addEventListener('webglcontextrestored',()=>{renderer.shadowMap.needsUpdate=true;draw()})
}
main().catch(fail)
