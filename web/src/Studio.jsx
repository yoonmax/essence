import { useMemo, useRef, useEffect } from 'react'
import { Canvas, useFrame, useLoader, useThree } from '@react-three/fiber'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import {
  Color, DataTexture, EquirectangularReflectionMapping, HalfFloatType,
  RGBAFormat, DataUtils, MathUtils, MeshPhysicalMaterial, FrontSide, ShaderMaterial,
} from 'three'

// A warm scrim interrupted by narrow softboxes and black flags. The float
// panorama keeps the specular highlights brighter than the background.
function scrim() {
  const width = 512, height = 256
  const pixels = new Uint16Array(width * height * 4)
  const half = DataUtils.toHalfFloat
  const boxes = [
    [.84, .64, .054, .15, 8],
    [.09, .54, .02, .26, 13],
    [.39, .58, .013, .26, 16],
    [.63, .78, .17, .044, 10],
    [.49, .49, .017, .38, 4],
    [.24, .45, .088, .24, 1.8],
  ]
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const u = x / width, v = y / height
      let level = .015 + (v > .8 ? .6 : v < .33 ? .35 : 0)
      for (const [cx, cy, dx, dy, power] of boxes) {
        if (Math.abs(u - cx) < dx && Math.abs(v - cy) < dy) level += power
      }
      const i = (y * width + x) * 4
      pixels[i] = half(level)
      pixels[i + 1] = half(level * .87)
      pixels[i + 2] = half(level * .73)
      pixels[i + 3] = half(1)
    }
  }
  const map = new DataTexture(pixels, width, height, RGBAFormat, HalfFloatType)
  map.mapping = EquirectangularReflectionMapping
  map.needsUpdate = true
  return map
}

// The liquid sits in the opaque pass. Its own refraction of the illuminated
// scrim is therefore visible through Three's screen-space glass transmission.
function nectar() {
  return new ShaderMaterial({
    vertexShader: `
      varying vec3 n;
      varying vec3 p;
      void main(){
        n = normalize(normalMatrix * normal);
        p = (modelViewMatrix * vec4(position,1.)).xyz;
        gl_Position = projectionMatrix * vec4(p,1.);
      }
    `,
    fragmentShader: `
      varying vec3 n;
      varying vec3 p;
      void main(){
        vec3 N = normalize(n);
        vec3 V = normalize(-p);
        vec3 T = refract(-V,N,1./1.368);
        vec3 R = reflect(-V,N);
        float edge = 1.-max(0.,dot(N,V));
        float distanceTravelled = .7 + edge*.95;
        vec3 amber = exp(-vec3(.16,1.08,1.91) * distanceTravelled);
        float light = 1.2 + .38 * sin(T.y*8.-T.x*4.);
        light *= 1. - .82 * smoothstep(.49,.65,edge);
        light += .67 * smoothstep(.77,1.,edge);
        float glint = pow(max(0.,dot(R,normalize(vec3(-.84,.5,-.35)))),140.);
        vec3 color = amber * light + .88*glint + pow(edge,4.)*vec3(.39,.17,.07);
        gl_FragColor = vec4(color,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  })
}

function BottleModel({animate, ready, angle, target}) {
  const {scene} = useLoader(GLTFLoader, '/essence.glb')
  const invalidate = useThree(state => state.invalidate)
  const model = useRef(null)
  const environment = useMemo(scrim, [])
  const bottle = useMemo(() => {
    const object = scene.clone()
    const shell = new MeshPhysicalMaterial({
      color: new Color('#fffaf7'), side: FrontSide, ior: 1.515, transmission: 1,
      thickness: .135, roughness: .022, envMapIntensity: 1.12,
    })
    // Where no opaque object sits behind the glass, refract the studio
    // scrim instead of the renderer's unlit transparent clear colour.
    shell.onBeforeCompile = shader => {
      shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', `
        vec3 viewDir = normalize(vViewPosition);
        vec3 ray = refract(-viewDir, normal, 1./1.515);
        float rim = 1. - abs(dot(normal,viewDir));
        float bend = smoothstep(.125,.56,rim);
        vec3 reflected = reflect(-viewDir,normal);
        float band = abs(ray.x * 2. + ray.y * .37 - .05);
        float value = 1.32 + .46 * sin(9. * ray.y - 6. * ray.x);
        value *= 1. - bend * .996;
        value += 2.1 * smoothstep(.94,1.,rim);
        value *= 1. - .86 * smoothstep(.54,.565,band) * (1.-smoothstep(.59,.62,band));
        float shine = smoothstep(.44,.49,band) * (1.-smoothstep(.535,.56,band));
        value += 1.42 * shine;
        value += .9 * smoothstep(.5,.8,reflected.y);
        vec3 crystal = value * vec3(1.,.785,.64) + reflectedLight.indirectSpecular;
        // Warm reflection of the base through the thick heel.
        float heel = vViewPosition.y + .08*ray.y + .05*cos(3.*vViewPosition.x);
        crystal *= 1.-.82*smoothstep(1.43,1.49,heel)*(1.-smoothstep(1.49,1.56,heel));
        crystal += 1.4*smoothstep(1.51,1.56,heel)*(1.-smoothstep(1.56,1.60,heel));
        crystal *= vec3(1.,.88,.8);
        outgoingLight = mix(crystal, outgoingLight, smoothstep(.02,.85,material.transmissionAlpha));
        gl_FragColor = vec4(outgoingLight, 1.);
      `)
    }
    const liquid = nectar()
    object.traverse(node => {
      if (node.material?.name === 'Crystal') node.material = shell
      if (node.material?.name === 'Nectar') node.material = liquid
      // Surface lettering lies outside the glass and stays out of the refraction pass.
      if (node.material?.name === 'Ink') {
        node.material.transparent = true
        node.material.side = FrontSide
      }
    })
    return {object, shell, liquid}
  }, [scene])
  useEffect(() => {
    ready(true)
    return () => {
      bottle.shell.dispose()
      bottle.liquid.dispose()
      environment.dispose()
    }
  }, [bottle, environment, ready])
  useEffect(() => { invalidate() }, [angle, animate, invalidate])
  const elapsed = useRef(0)
  useFrame((state, dt) => {
    const delta = Math.min(dt, .045)
    if (animate) elapsed.current += delta
    const t = elapsed.current
    const y = target.current.rotation + angle * Math.PI / 5 + .13 * Math.sin(.48*t)
    model.current.rotation.y = MathUtils.damp(model.current.rotation.y, y, 10, delta)
    state.scene.environmentRotation.y = -.1 + .21 * Math.sin(.4*t) + .1 * Math.sin(model.current.rotation.y)
    if (animate || Math.abs(model.current.rotation.y - y) > .0005) invalidate()
  })
  return <>
    <primitive attach="environment" object={environment}/>
    <group ref={model} rotation={[.075, -.1, 0]}>
      <primitive object={bottle.object} position={[0, -1.75, 0]} />
    </group>
  </>
}

export default function Studio({fail, ...options}) {
  const target = useRef({rotation: -.1, x: 0, pointer: null})
  function begin(e) {
    if (!e.isPrimary || e.button !== 0) return
    e.currentTarget.setPointerCapture(e.pointerId)
    target.current.pointer = e.pointerId
    target.current.x = e.clientX
  }
  function move(e) {
    const drag = target.current
    if (drag.pointer !== e.pointerId) return
    drag.rotation += (e.clientX - drag.x) * Math.PI * 2 / e.currentTarget.offsetWidth
    drag.x = e.clientX
    drag.invalidate?.()
  }
  return <div className="studio" onPointerDown={begin} onPointerMove={move}
    onLostPointerCapture={() => {target.current.pointer = null}} role="img"
    aria-label="Interactive Essence bottle in glass, gold and onyx">
    <Canvas camera={{position: [0,0,10], fov: 26}} dpr={[1,1.6]} frameloop="demand"
      gl={{alpha: true, antialias: true, powerPreference: 'low-power'}}
      onCreated={({gl, invalidate}) => {
        target.current.invalidate = invalidate
        gl.domElement.addEventListener('webglcontextlost', () => fail(true), {once: true})
      }}>
      <BottleModel {...options} target={target}/>
    </Canvas>
  </div>
}
