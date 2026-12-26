import { lazy, Suspense, useState, useRef, useEffect, useLayoutEffect, Component } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource/cormorant-garamond/latin-300.css'
import '@fontsource/cormorant-garamond/latin-400-italic.css'
import '@fontsource/jost/latin-400.css'
import './styles.css'

const Studio = lazy(() => import('./Studio'))
const links = [['#materials', 'Materials'], ['#bottle', 'The bottle'], ['#stills', 'Stills'], ['#process', 'Process']]
const materials = [
  { title: 'Silk', name: 'silk', time: 5, words: 'A breath of air lifts the silk. The fold lingers as the air goes still.' },
  { title: 'Amber', name: 'liquid', time: 11, words: 'A single drop turns the world upside down.' },
  { title: 'Glass', name: 'glass', time: 18, words: 'A line of light traces the shoulder of the bottle.' },
]
const stills = [
  ['reveal', 'The reveal', 'Essence surrounded by billowing silk'],
  ['glass', 'Cut glass', 'A detail of the curved glass and the fragrance within'],
  ['liquid', 'In suspension', 'Suspended droplets of amber liquid'],
  ['silk', 'Undercurrent', 'Light on the folds of pale silk'],
  ['hero', 'Essence', 'The complete glass bottle on its plinth'],
]
const makeTime = (time) => '00:' + String(time).padStart(2, '0')
const reduced = window.matchMedia('(prefers-reduced-motion: reduce)')

function useVisible(ref, margin = '0px') {
  const [visible, setVisible] = useState(false)
  useEffect(() => {
    const threshold = 0.001
    const observer = new IntersectionObserver(([entry]) => {
      setVisible(entry.isIntersecting && entry.intersectionRatio >= threshold)
    }, {rootMargin: margin, threshold})
    observer.observe(ref.current)
    return () => observer.disconnect()
  }, [ref, margin])
  return visible
}

function Loop({name, still = name, animate, hero = false}) {
  const ref = useRef(null)
  const visible = useVisible(ref)
  const [loaded, setLoaded] = useState(false)
  useEffect(() => {
    const video = ref.current
    if (animate && visible) {
      if (!video.src) video.src = '/' + name + '.mp4'
      video.play().catch(() => {})
    } else video.pause()
  }, [animate, visible, name])
  return <>
    <img alt="" src={'/' + still + '.jpg'} loading={hero ? 'eager' : 'lazy'} fetchPriority={hero ? 'high' : 'auto'} />
    <video ref={ref} muted playsInline loop tabIndex={-1} aria-hidden="true"
      className={loaded ? 'playing' : ''} onPlaying={() => setLoaded(true)} />
  </>
}

function Mark() {
  return <a className="mark" href="#home" aria-label="Essence home"><img alt="" src="/mark.svg"/></a>
}

function Arrow({angle=0}) {
  return <svg style={{transform: 'rotate(' + angle + 'deg)'}} width="28" height="28" viewBox="0 0 28 28" fill="none" stroke="currentColor" aria-hidden="true">
    <path d="M2 14h23m-6-6 6 6-6 6"/>
  </svg>
}

function Play() {
  return <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M6 3.7 16 10 6 16.3Z"/></svg>
}

function Watch({play, time=0}) {
  return <button className="watch micro" onClick={() => play(time)}>
    <span className="circle"><Play/></span>
    {time ? 'Play from' : 'Watch film'}
    <span className="duration">{makeTime(time || 38)}</span>
  </button>
}

function Motion({motion, toggle}) {
  const label = motion ? 'Pause motion' : 'Resume motion'
  return <button className="motion" aria-label={label} title={label} onClick={toggle}>
    {motion ? <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.6" aria-hidden="true"><path d="M7.5 4v12m5-12v12"/></svg> : <Play/>}
  </button>
}

function Header({menu}) {
  return <header>
    <Mark/>
    <nav>{links.map(([href, name]) => <a className="micro" href={href} key={href}>{name}</a>)}</nav>
    <button className="open-menu" aria-label="Open menu" onClick={menu}><span/><span/></button>
  </header>
}

function Hero({play, menu, motion, toggle, animate}) {
  return <section className="hero" id="home">
    <div className="hero-image"><Loop name="bottle" still="hero" animate={animate} hero/></div>
    <Header menu={menu}/>
    <div className="intro">
      <h1>Essence</h1>
      <p>The intangible, made tangible.</p>
      <Watch play={play}/>
    </div>
    <div className="lower">
      <a className="scroll micro" href="#materials"><Arrow angle={90}/>Scroll to explore</a>
      <Motion motion={motion} toggle={toggle}/>
    </div>
  </section>
}

function Materials({animate, play, motion, toggle}) {
  const section = useRef(null)
  const [scene, setScene] = useState(0)
  useEffect(() => {
    const node = section.current
    function update() {
      const {top, height} = node.getBoundingClientRect()
      const progress = Math.max(0, Math.min(1, -top / (height - node.firstChild.offsetHeight)))
      setScene(Math.min(2, Math.floor(progress * 3)))
      node.style.setProperty('--progress', progress)
    }
    update()
    window.addEventListener('scroll', update, {passive: true})
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [])
  function select(index) {
    const node = section.current
    const range = node.offsetHeight - node.firstChild.offsetHeight
    window.scrollTo({top: node.offsetTop + range * (index ? (index + 0.5) / 3 : 0)})
  }
  return <section ref={section} className="materials" id="materials" aria-label="Material studies">
    <div className="reel">
      {materials.map(({name, title, words, time}, index) =>
        <article className={'study' + (scene === index ? ' active' : '')} key={name} inert={scene !== index}>
          <div className="study-image">
            {name === 'glass' ? <img src="/glass.jpg" alt="" loading="lazy"/> :
              <Loop name={name} animate={animate && scene === index}/>}
          </div>
          <div className="study-caption">
            <h2>{title}</h2>
            <p>{words}</p>
            <Watch play={play} time={time}/>
          </div>
        </article>)}
      <div className="lower">
        <div className="chapters">
          {materials.map(({title}, i) =>
            <button key={title} className="micro" aria-current={scene === i} onClick={() => select(i)}>{title}</button>)}
        </div>
        <Motion motion={motion} toggle={toggle}/>
      </div>
    </div>
  </section>
}

class Boundary extends Component {
  state = {error: false}
  static getDerivedStateFromError() { return {error: true} }
  componentDidCatch() { this.props.fail() }
  render() { return this.state.error ? null : this.props.children }
}

function Bottle({animate, open}) {
  const stage = useRef(null)
  const near = useVisible(stage, '450px')
  const visible = useVisible(stage)
  const [load, setLoad] = useState(false)
  const manual = navigator.connection?.saveData || navigator.deviceMemory <= 2
  const [failed, setFailed] = useState(false)
  const [ready, setReady] = useState(false)
  const [angle, setAngle] = useState(0)
  useEffect(() => {
    if (near && !load && !failed) {
      const gl = document.createElement('canvas').getContext('webgl2')
      if (!gl) { setFailed(true); return }
      gl.getExtension('WEBGL_lose_context')?.loseContext()
      if (!manual) setLoad(true)
    }
  }, [near, load, failed, manual])
  return <section className="bottle" id="bottle">
    <div className="bottle-copy">
      <h2>The bottle</h2>
      <p>An off-centre arch of fluted glass holds the amber liquid. A band of gold meets a cap of polished onyx.</p>
    </div>
    <div ref={stage} className={'stage' + (ready && !failed ? ' ready' : '')}>
      {(failed || (manual && !ready)) && <img loading="lazy" src="/hero.jpg" alt="Essence bottle"/>}
      {load && !failed && <Boundary fail={() => setFailed(true)}>
        <Suspense fallback={null}><Studio animate={animate && visible} ready={setReady} fail={setFailed} angle={angle}/></Suspense>
      </Boundary>}
    </div>
    <div className="rotate">
      {failed ? <button className="micro" onClick={() => open(4)}>View still</button> :
        !load ? <button className="micro" onClick={() => setLoad(true)}>View in 3D</button> :
        ready ? <>
          <button aria-label="Rotate left" onClick={() => setAngle(a => a - 1)}><Arrow angle={180}/></button>
          <span className="micro">Drag to rotate</span>
          <button aria-label="Rotate right" onClick={() => setAngle(a => a + 1)}><Arrow/></button>
        </> : <span className="micro">Loading 3D</span>}
    </div>
  </section>
}

function Stills({open}) {
  return <section className="stills" id="stills">
    <h2>Selected stills</h2>
    <div className="gallery">
      {stills.map(([name, title, description], i) =>
        <button key={name} onClick={() => open(i)} aria-label={'Enlarge ' + title}>
          <figure>
            <div className="print"><img src={'/' + name + '.jpg'} alt={description} loading="lazy"/></div>
            <figcaption>{title}</figcaption>
          </figure>
        </button>)}
    </div>
  </section>
}

const notes = [
  ['Glass & liquid', 'The bottle began as a series of curved profiles in Blender. Python drew the fluted shell and the liquid inside it as separate surfaces. Light changes direction at each boundary, tracing the thickness of the glass.'],
  ['Silk & motion', 'Waves travelling across a fine mesh lift the silk into folds. Changing their speed and amplitude lets one fold slip under the next as the camera passes through.'],
  ['Picture & sound', 'Remotion brings the rendered sequences, lettering and original score onto one timeline. The rustle of silk gives way to water, then a soft ring of glass.'],
]

function Process({play}) {
  return <section className="process" id="process">
    <div><h2>Behind the film</h2><Watch play={play}/></div>
    <div className="notes">{notes.map(([title, copy]) =>
      <details key={title}><summary>{title}</summary><p>{copy}</p></details>)}</div>
  </section>
}

function Viewer({panel, setPanel, close}) {
  const dialog = useRef(null)
  const film = useRef(null)
  const [error, setError] = useState(false)
  const next = delta => setPanel(({still}) => ({still: (still + delta + stills.length) % stills.length}))
  useLayoutEffect(() => {
    const node = dialog.current
    node.showModal()
    if (film.current) {
      film.current.currentTime = panel.film
      film.current.play().catch(() => {})
    }
    return () => node.close()
  }, [])
  function keys(event) {
    if ('still' in panel) {
      if (event.key === 'ArrowLeft') next(-1)
      if (event.key === 'ArrowRight') next(1)
    }
  }
  const label = panel.menu ? 'Menu' : 'film' in panel ? 'Essence film' : 'Selected still'
  return <dialog ref={dialog} onCancel={close} aria-label={label} onKeyDown={keys}
    className={panel.menu ? 'menu' : 'viewer'} onClick={e => { if (e.target === dialog.current) close() }}>
    <button className="close" aria-label="Close" onClick={close}>
      <svg width="28" height="28" viewBox="0 0 28 28" fill="none" stroke="currentColor" aria-hidden="true"><path d="m5 5 18 18M5 23 23 5"/></svg>
    </button>
    {panel.menu && <nav>{links.map(([href, name]) => <a key={href} href={href} onClick={close}>{name}</a>)}</nav>}
    {'film' in panel && (error ? <a href="/essence.mp4" download>Download the film</a> :
      <video src="/essence.mp4" playsInline controls ref={film} onError={() => setError(true)}/>)}
    {'still' in panel && <>
      <img src={'/' + stills[panel.still][0] + '.jpg'} alt={stills[panel.still][2]}/>
      <div className="paging">
        <button aria-label="Previous still" onClick={() => next(-1)}><Arrow angle={180}/></button>
        <p aria-live="polite">{stills[panel.still][1]}</p>
        <button aria-label="Next still" onClick={() => next(1)}><Arrow/></button>
      </div>
    </>}
  </dialog>
}

function App() {
  const [panel, setPanel] = useState(null)
  const [motion, setMotion] = useState(!reduced.matches && !navigator.connection?.saveData)
  const [visible, setVisible] = useState(!document.hidden)
  useEffect(() => {
    const change = () => setMotion(!reduced.matches)
    const tab = () => setVisible(!document.hidden)
    reduced.addEventListener('change', change)
    document.addEventListener('visibilitychange', tab)
    return () => {
      reduced.removeEventListener('change', change)
      document.removeEventListener('visibilitychange', tab)
    }
  }, [])
  const play = film => setPanel({film})
  const open = still => setPanel({still})
  const animate = motion && !panel && visible
  const options = {play, motion, toggle: () => setMotion(!motion), animate}
  return <>
    <main>
      <Hero {...options} menu={() => setPanel({menu: true})}/>
      <Materials {...options}/>
      <Bottle animate={animate} open={open}/>
      <Stills open={open}/>
      <Process play={play}/>
    </main>
    <footer><Mark/><a className="micro" href="#home">Back to top <Arrow angle={-90}/></a></footer>
    {panel && <Viewer panel={panel} setPanel={setPanel} close={() => setPanel(null)}/>}
  </>
}

createRoot(document.getElementById('root')).render(<App/>)
