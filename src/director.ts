import * as THREE from 'three'
import { Effects } from './effects'
import { Print } from './print'
import type { Band } from './sound'
import { place, smooth, type Feel, type FilmSet, type View } from './set'

export interface Stop {
  section: HTMLElement
  set: FilmSet
  shot: string
  /** Which sign of the road, in the car. */
  leg: number
  /** Who plays there. */
  band: Band
}

const INK = '#0c0b09'
const GOLD = '#f1c32d'
const mix = THREE.MathUtils.lerp
/** Milliseconds between two pictures, at least: the fast screens skip some, and all of them when nobody touches. */
const FULL = 10.5
const CALM = 26
/** How long the page keeps the full pace after a touch. */
const STIR = 2500
/** What a picture may have: over this, a sharp screen shows the same and pays the double. */
const PIXELS = 2.1e6

/** Shows the scene of the section that is on the screen, and cuts to the next one as the page moves. */
export class Director {
  private readonly renderer: THREE.WebGLRenderer
  private readonly print: Print
  private readonly camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100)
  private readonly ray = new THREE.Raycaster()
  private readonly loads = new Map<FilmSet, Promise<void>>()
  private readonly ready = new Set<FilmSet>()
  private readonly still = matchMedia('(prefers-reduced-motion: reduce)').matches
  private readonly pointer = new THREE.Vector2()
  private readonly eye = new THREE.Vector2()
  private readonly from = new THREE.Vector3()
  private readonly look = new THREE.Vector3()
  private readonly mouse = new THREE.Vector2(9, 9)
  private tops: number[] = []
  private ratio = Math.max(1, Math.min(devicePixelRatio, 1.5, Math.sqrt(PIXELS / (innerWidth * innerHeight))))
  private at = 0
  private jump = 0
  private last = 0
  private stirred = 0
  private aimed = true
  private slow = 0
  /** How slow it was before it got fewer pixels. */
  private before = 0
  private settled = false
  private tick = 0
  private lit?: FilmSet
  private readonly effects = new Effects()
  private kick = 0
  /** Who sings along: the beat of the tune, if it sounds. */
  beat: () => number | undefined = () => undefined
  /** Somebody touched the picture, in something or in nothing. */
  touched: (found: boolean) => void = () => {}
  /** Another scene is on the screen. */
  cut: (stop: Stop, last?: Stop) => void = () => {}
  heard: (feel: Feel) => void = () => {}
  private shown?: Stop

  constructor(private readonly canvas: HTMLCanvasElement, private readonly stops: Stop[]) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, depth: false, alpha: false, powerPreference: 'high-performance' })
    this.renderer.shadowMap.enabled = true
    this.renderer.shadowMap.autoUpdate = false
    this.renderer.shadowMap.type = THREE.PCFShadowMap
    this.renderer.outputColorSpace = THREE.LinearSRGBColorSpace
    this.print = new Print(this.renderer, this.ratio > 1 ? 2 : 4)
    new ResizeObserver(() => this.measure()).observe(canvas)
    for (const set of new Set(stops.map((stop) => stop.set))) set.feel = (feel) => this.feel(set, feel)
    this.measure()
    this.at = this.wanted()
    this.listen()
    requestAnimationFrame(this.turn)
  }

  private listen() {
    for (const name of ['pointermove', 'pointerdown', 'wheel', 'scroll', 'keydown', 'touchmove']) {
      addEventListener(name, () => {
        this.stirred = performance.now()
        this.aimed = true
      }, { passive: true })
    }
    let drag: { x: number; from: number } | undefined
    addEventListener('pointermove', (event) => {
      if (event.pointerType === 'mouse') {
        this.pointer.set((event.clientX / innerWidth) * 2 - 1, (event.clientY / innerHeight) * 2 - 1)
        this.mouse.set(this.pointer.x, -this.pointer.y)
        if ((event.target as Element).closest?.('a, button, dialog')) this.mouse.set(9, 9)
      } else if (drag) {
        // A finger pulls the view to the side; up and down, it moves the page.
        this.pointer.x = THREE.MathUtils.clamp(drag.from - ((event.clientX - drag.x) / innerWidth) * 2.4, -1, 1)
      }
    }, { passive: true })
    addEventListener('pointerdown', (event) => {
      if (event.pointerType !== 'mouse') drag = { x: event.clientX, from: this.pointer.x }
    }, { passive: true })
    for (const end of ['pointerup', 'pointercancel']) addEventListener(end, () => { drag = undefined }, { passive: true })
    document.querySelector('main')!.addEventListener('click', (event) => {
      if ((event.target as Element).closest('a, button')) return
      const found = this.find(new THREE.Vector2((event.clientX / innerWidth) * 2 - 1, 1 - (event.clientY / innerHeight) * 2))
      this.touched(found !== undefined)
      if (found) this.lit!.touch(found)
    })
    // Rings of dots, wherever the finger falls.
    addEventListener('click', (event) => {
      if (event.clientX || event.clientY) this.print.wave(event.clientX / innerWidth, 1 - event.clientY / this.canvas.clientHeight)
    })
  }

  private feel(set: FilmSet, feel: Feel) {
    this.heard(feel)
    if (set !== this.lit || this.still) return
    this.kick = Math.max(this.kick, feel.kick ?? 0)
    if (feel.at) this.effects.hit(set.scene, { ...feel, at: feel.at, word: feel.word?.[document.documentElement.lang === 'es' ? 1 : 0] }, this.camera)
  }

  private find(at: THREE.Vector2) {
    if (!this.lit) return undefined
    this.ray.setFromCamera(at, this.camera)
    // A fingertip around the ring is enough.
    return this.lit.pick(this.ray, at, this.camera, new THREE.Vector2(80 / innerWidth, 80 / innerHeight))
  }

  private measure() {
    const width = Math.round(this.canvas.clientWidth * this.ratio)
    const height = Math.round(this.canvas.clientHeight * this.ratio)
    this.renderer.setSize(width, height, false)
    this.print.resize(width, height)
    this.camera.aspect = width / Math.max(1, height)
    this.tops = this.stops.map(({ section }) => section.getBoundingClientRect().top + scrollY)
  }

  /** The place of the page, in stops. */
  private wanted() {
    const i = Math.max(0, this.tops.filter((top) => top <= scrollY + 1).length - 1)
    const next = this.tops[i + 1]
    return next === undefined ? i : i + (scrollY - this.tops[i]) / (next - this.tops[i])
  }

  private async load(i: number) {
    const stop = this.stops[i]
    if (!stop) return
    const { set } = stop
    if (!this.loads.has(set)) {
      this.loads.set(set, set.load().then(async () => {
        const sample = this.effects.sample()
        set.scene.add(sample)
        await this.renderer.compileAsync(set.scene, this.camera)
        sample.removeFromParent()
        sample.dispose()
        // Its pictures go to the card now, and not in the middle of the cut.
        set.scene.traverse((node) => {
          const map = ((node as THREE.Mesh).material as THREE.MeshBasicMaterial | undefined)?.map
          if (map instanceof THREE.CanvasTexture) this.renderer.initTexture(map)
        })
        this.ready.add(set)
        for (const each of this.stops) if (each.set === set) each.section.classList.add('live')
      }))
      // The still picture stays when a set does not come.
      this.loads.get(set)!.catch(console.error)
    }
    await this.loads.get(set)!.catch(() => {})
  }

  /** What is seen now: which stop, how far into the cut, and how far the camera left its mark. */
  private place() {
    const i = Math.min(this.stops.length - 1, Math.floor(this.at))
    const part = this.at - i
    const here = this.stops[i]
    const next = this.stops[i + 1]
    if (!next || part === 0) return { stop: here, leg: here.leg, cut: 0, gone: 0, veil: INK }
    if (next.set === here.set && next.shot === here.shot) {
      return { stop: part < 0.5 ? here : next, leg: mix(here.leg, next.leg, part), cut: 0, gone: 0, veil: INK }
    }
    const veil = i === 0 || i === this.stops.length - 2 ? GOLD : INK
    return part < 0.5
      ? { stop: here, leg: here.leg, cut: smooth(part, 0.14, 0.48), gone: part * 2, veil }
      : { stop: next, leg: next.leg, cut: 1 - smooth(part, 0.52, 0.86), gone: (part - 1) * 2, veil }
  }

  private readonly turn = (now: number) => {
    requestAnimationFrame(this.turn)
    const wanted = this.wanted()
    const sheet = document.querySelector('dialog[open]')
    const moving = this.at !== wanted || this.jump > 0 || this.effects.busy || this.lit?.lively || now - this.stirred < STIR
    const calm = !moving || sheet !== null
    if (now - this.last < (calm ? CALM : FULL)) return
    const gap = Math.min(0.1, (now - this.last) / 1000)
    this.last = now
    // On a phone, a sheet covers the whole picture.
    if (sheet && sheet.clientWidth >= innerWidth - 16) return
    // The menu may ask for a scene far away: cover, change, uncover.
    if (Math.abs(wanted - this.at) > 1.6) {
      this.jump = Math.min(1, this.jump + gap * 5)
      if (this.jump === 1) this.at = wanted
    } else {
      this.jump = Math.max(0, this.jump - gap * 3)
      this.at += (wanted - this.at) * (this.still ? 1 : 1 - Math.exp(-gap * 9))
      if (Math.abs(wanted - this.at) < 0.0005) this.at = wanted
    }
    const near = Math.round(this.at)
    void this.load(near).then(() => this.load(near + 1)).then(() => this.load(near - 1))
    this.print.step(gap)
    // At the full pace the shadows are drawn every other time.
    if (calm || this.tick % 2 === 0) this.renderer.shadowMap.needsUpdate = true
    this.shoot(now / 1000, gap)
    if (!calm) this.pace(gap)
  }

  private shoot(time: number, gap: number) {
    const { stop, leg, cut, gone, veil } = this.place()
    if (stop !== this.shown) {
      this.cut(stop, this.shown)
      this.shown = stop
    }
    if (!this.ready.has(stop.set)) return
    const { set } = stop
    const changed = this.lit !== set
    if (changed) {
      this.lit?.leave()
      this.lit = set
      this.renderer.shadowMap.needsUpdate = true
      this.tick = this.slow = 0
      this.pointer.x *= 0.2
    }
    this.eye.lerp(this.pointer, 1 - Math.exp(-gap * 5))
    this.aim(stop, gone, changed || this.still ? 1 : 1 - Math.exp(-gap * 3.2))
    const clock = this.still ? 0 : time
    const beat = this.beat()
    // With the band on, a head goes down on every second beat.
    const breath = beat === undefined || this.still ? Math.sin(clock * 1.5) : 1.8 * Math.cos(beat * Math.PI)
    set.play({ shot: stop.shot, time: clock, gap, eye: this.eye, leg, breath, beat })
    set.pulse(clock, this.camera.fov, this.camera.aspect < 1, beat)
    this.effects.step(gap, this.camera)
    this.tick += 1
    if (this.mouse.x < 2 && this.tick % (this.aimed ? 4 : 24) === 0) {
      this.aimed = false
      set.over = this.find(this.mouse)
      document.body.classList.toggle('can-touch', set.over !== undefined)
    }
    this.print.render(set.scene, this.camera, this.ratio, Math.max(cut, smooth(this.jump)), veil)
  }

  private aim(stop: Stop, gone: number, pull: number) {
    const shot = stop.set.shots[stop.shot]
    const view: View = this.camera.aspect < 1 ? { ...shot, ...shot.tall } : shot
    this.from.lerp(place(view.from), pull)
    this.look.lerp(place(view.look), pull)
    this.camera.fov += (view.lens - this.camera.fov) * pull
    const { position } = this.camera
    position.copy(this.from)
    const look = this.look.clone()
    const away = look.clone().sub(position)
    if (gone > 0 && shot.out) {
      position.lerp(place(shot.out.from), smooth(gone))
      look.lerp(place(shot.out.look), smooth(gone))
    } else {
      position.addScaledVector(away.clone().normalize(), gone * (shot.push ?? 0.6) * (gone < 0 ? 0.6 : 1))
    }
    // Look around.
    const [turn, shift] = shot.reach ?? [0.13, 0.12]
    const side = new THREE.Vector3(-away.z, 0, away.x).normalize()
    position.addScaledVector(side, this.eye.x * shift)
    position.y -= this.eye.y * shift * 0.35
    look.addScaledVector(side, this.eye.x * turn * away.length())
    look.y -= this.eye.y * turn * 0.4 * away.length()
    if (this.kick > 0.001) {
      this.kick *= 0.86
      const shake = this.kick * away.length() * 0.02
      position.x += (Math.random() - 0.5) * shake
      position.y += (Math.random() - 0.5) * shake
    }
    this.camera.lookAt(look)
    this.camera.updateProjectionMatrix()
    this.camera.updateMatrixWorld()
  }

  /** A device that cannot keep up gets fewer pixels, if that helps it. */
  private pace(gap: number) {
    this.slow = this.slow ? this.slow * 0.96 + gap * 0.04 : gap
    if (this.settled || this.tick < 90 || this.slow < 1 / 48) return
    if (this.before && this.slow > this.before * 0.93) {
      // The pixels were not the reason: a phone that saves battery, or a busy one.
      this.ratio += 0.25
      this.settled = true
    } else {
      this.before = this.slow
      this.ratio = Math.max(0.75, this.ratio - 0.25)
      this.settled = this.ratio === 0.75
    }
    this.tick = this.slow = 0
    this.measure()
  }
}
