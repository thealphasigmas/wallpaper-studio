import { useEffect, useRef } from 'react'
import { createJupiterGlobe, progressToTurn } from './jupiter-globe.js'
import { sitePath } from './content.js'

const media = sitePath('/media/jupiter')
const cassini = 'https://science.nasa.gov/photojournal/cassinis-best-maps-of-jupiter-cylindrical-map/'
const clamp = value => Math.min(1, Math.max(0, value))

export function JupiterStory() {
  const storyRef = useRef(null)
  const viewRef = useRef(null)
  const canvasRef = useRef(null)

  useEffect(() => {
    const story = storyRef.current
    const view = viewRef.current
    const canvas = canvasRef.current
    const motion = window.matchMedia('(prefers-reduced-motion: reduce)')
    const context = canvas.getContext('2d')
    let target = 0
    let current = 0
    let renderedTurn = -1
    let frame = 0
    let lastTime = 0
    let texture = null
    let renderer = null
    let pixels = null
    let disposed = false

    function draw(time) {
      frame = 0
      const elapsed = lastTime ? Math.min(time - lastTime, 34) : 16
      lastTime = time
      const remaining = target - current
      current = motion.matches || Math.abs(remaining) < .0012
        ? target
        : current + remaining * (1 - Math.exp(-elapsed / 48))

      view.style.setProperty('--orbit-progress', current.toFixed(4))
      const turn = progressToTurn(current)
      if (renderer && Math.abs(turn - renderedTurn) > .00012) {
        renderer.draw(turn)
        context.putImageData(pixels, 0, 0)
        renderedTurn = turn
        view.dataset.globeReady = 'true'
      }
      if (current !== target) queue()
      else lastTime = 0
    }

    function queue() {
      if (!frame) frame = requestAnimationFrame(draw)
    }

    function measure() {
      const bounds = story.getBoundingClientRect()
      const stageHeight = view.offsetHeight
      const lead = Math.max(0, window.innerHeight - stageHeight)
      const travel = Math.max(1, story.offsetHeight - stageHeight + lead)
      target = motion.matches ? 0 : clamp((lead - bounds.top) / travel)
      queue()
    }

    function resizeGlobe() {
      if (!texture) return
      const multiplier = Math.min(window.devicePixelRatio, 1.2)
      const size = Math.max(320, Math.min(650, Math.round(canvas.clientWidth * multiplier / 32) * 32))
      if (renderer && canvas.width === size) return
      canvas.width = size
      canvas.height = size
      pixels = context.createImageData(size, size)
      renderer = createJupiterGlobe(size, texture.width, texture.height, texture.data, pixels.data)
      renderedTurn = -1
      queue()
    }

    const resize = new ResizeObserver(() => {
      measure()
      resizeGlobe()
    })
    story.dataset.interactive = 'true'
    resize.observe(view)
    window.addEventListener('scroll', measure, { passive: true })
    motion.addEventListener('change', measure)
    measure()

    if (context) {
      const cloudMap = new Image()
      cloudMap.src = `${media}/cassini-map.webp`
      cloudMap.decode().then(() => {
        if (disposed) return
        const source = document.createElement('canvas')
        source.width = cloudMap.naturalWidth
        source.height = cloudMap.naturalHeight
        const sourceContext = source.getContext('2d', { willReadFrequently: true })
        if (!sourceContext) return
        sourceContext.drawImage(cloudMap, 0, 0)
        texture = sourceContext.getImageData(0, 0, source.width, source.height)
        resizeGlobe()
      }).catch(() => {})
    }

    return () => {
      disposed = true
      if (frame) cancelAnimationFrame(frame)
      resize.disconnect()
      window.removeEventListener('scroll', measure)
      motion.removeEventListener('change', measure)
    }
  }, [])

  return (
    <section className="jupiter-story" ref={storyRef} aria-labelledby="home-title">
      <div className="jupiter-viewport" ref={viewRef}>
        <div className="jupiter-stars" aria-hidden="true" />
        <div className="jupiter-system" aria-hidden="true">
          <img className="jupiter-rings jupiter-rings-back" src={`${media}/rings-back.webp`} alt="" width="1560" height="858" draggable="false" />
          <img className="jupiter-poster" src={`${media}/jupiter-poster.webp`} alt="" width="1000" height="1000" fetchPriority="high" draggable="false" />
          <canvas className="jupiter-globe" ref={canvasRef} />
          <img className="jupiter-rings jupiter-rings-front" src={`${media}/rings-front.webp`} alt="" width="1560" height="858" draggable="false" />
        </div>
        <div className="jupiter-shade" aria-hidden="true" />

        <div className="shell hero-inner">
          <div className="hero-copy">
            <span className="eyebrow">INDEPENDENT WALLPAPER STUDIO</span>
            <h1 id="home-title">Beyond<br />the frame<span>.</span></h1>
            <p>We design cinematic wallpapers for desktop and mobile, from the first visual concept to the finished collection.</p>
            <a className="button button-hero" href="#work">Explore the studio</a>
          </div>
        </div>
        <div className="jupiter-caption shell">
          <div className="jupiter-caption-name">
            <span>Jupiter</span>
            <a href={cassini} target="_blank" rel="noreferrer">Cassini imagery · NASA/JPL/SSI</a>
          </div>
          <div className="jupiter-scroll" aria-hidden="true">
            <span className="jupiter-track" />
            <span>Scroll to rotate</span>
          </div>
        </div>
      </div>
    </section>
  )
}
