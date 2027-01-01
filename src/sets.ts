import * as THREE from 'three'
import { CALLS, type Call } from './calls'
import { Game } from './game'
import type { Noise } from './sound'
import { drawing, FilmSet, place, smooth, type Moment, type Place, type Shot } from './set'
import { percent, spoken } from './words'

/** Hens move their heads in jerks. */
/** Who says what at the table. */
const GUESTS: Record<string, { node: string; noise: Noise; word: [string, string]; colour: string }> = {
  bigpig: { node: 'pig_head', noise: 'pig', word: ['OINK!', '¡OINK!'], colour: '#e79a92' },
  pomo: { node: 'tomato_head', noise: 'tomato', word: ['SPLAT!', '¡CHOF!'], colour: '#d8392b' },
  clima: { node: 'cloud_head', noise: 'cloud', word: ['FSSS!', '¡FSSS!'], colour: '#e9eef0' },
  poke: { node: 'table', noise: 'poke', word: ['BEEP!', '¡BIP!'], colour: '#c2152f' },
}
const jerk = (time: number) => Math.round(Math.sin(time * 0.9) * 2) / 2

/** The breakfast, and the case on the counter: it opens the page and it closes the career. */
export class Apartment extends FilmSet {
  protected readonly model = 'apartment'
  readonly shots: Record<string, Shot> = {
    case: { from: [-0.42, 0.1, 1.44], look: [-0.42, 2.6, 1.3], lens: 33, tall: { from: [0.1, 0.05, 1.5], look: [0.1, 2.6, 1.12], lens: 46 }, out: { from: [0.1, 1.7, 1.6], look: [0.1, 2.02, 0.9], lens: 40 } },
    inside: { from: [-0.13, 1.56, 1.72], look: [-0.13, 2.0, 0.96], lens: 42, tall: { from: [0.1, 1.38, 2.2], look: [0.1, 1.87, 0.9], lens: 48 } },
    all: { from: [0.55, 1.1, 0.79], look: [-0.12, -2.6, 1.12], lens: 42, tall: { from: [0.36, 1.45, 0.92], look: [0.1, -2.6, 1.05], lens: 60 } },
    bigpig: { from: [-0.22, -1.8, 1.14], look: [-0.16, 0.6, 1.1], lens: 36, tall: { from: [-0.42, -2.3, 1.2], look: [-0.38, 0.6, 1.05], lens: 40 } },
    pomo: { from: [0, -0.95, 1.48], look: [-0.42, -2.62, 1.3], lens: 36, tall: { from: [-0.44, -0.6, 1.45], look: [-0.66, -2.62, 1.25], lens: 42 } },
    clima: { from: [0.55, -1.27, 1.09], look: [2.34, -0.9, 0.98], lens: 36, tall: { from: [0.3, -0.85, 1.1], look: [2.34, -0.72, 0.92], lens: 42 } },
    poke: { from: [-0.2, -1.42, 1.32], look: [-0.4, -0.8, 0.76], lens: 32, tall: { from: [-0.45, -1.65, 1.42], look: [-0.5, -0.82, 0.72], lens: 36 } },
  }
  /** The visitor may close the case. */
  open = true
  /** Tells who was touched at the table. */
  chosen: (who: string) => void = () => {}
  private opened = 0
  private glow!: THREE.PointLight
  private lamp!: THREE.PointLight
  private bag!: THREE.Mesh
  private readonly cards = new THREE.Group()
  private atTable = false
  private atDoor = false
  private rays!: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>

  protected dress() {
    this.sky('#f3ead2', '#3a3226', 1.15)
    this.spot('#fff0cf', 34, [2.3, 0.9, 2.6], [-0.35, -1.5, 0.7], 0.95, 9)
    this.lamp = this.bulb('#ffdca6', 9, [0.9, 2.75, 2.35])
    this.glow = this.bulb('#ffc94a', 0, [0.1, 2.05, 1.06], 3.2)
    this.rays = makeRays()
    this.scene.add(this.rays)
    const brand = drawing(256, 256, (pen) => {
      pen.fillStyle = '#c2152f'
      pen.beginPath()
      pen.ellipse(128, 128, 124, 92, -0.12, 0, 7)
      pen.fill()
      pen.font = '64px Slab'
      pen.textAlign = 'center'
      pen.fillStyle = '#f7efdc'
      pen.fillText('BIG', 128, 118)
      pen.fillText('PIG', 128, 178)
    })
    this.plate(brand, 0.1, 0.1, [-0.8, -0.785, 0.82])
    this.scene.add(this.cards)
    ;[['linkedin', 'LinkedIn', '#c2152f', '#f7efdc', -0.108, 0.09], ['github', 'GitHub', '#0c0b09', '#f1c32d', 0.108, -0.07]].forEach(([id, text, back, front, x, turn]) => {
      const card = this.plate(drawing(512, 300, (pen) => {
        pen.fillStyle = back as string
        pen.fillRect(0, 0, 512, 300)
        pen.strokeStyle = front as string
        pen.lineWidth = 8
        pen.strokeRect(20, 20, 472, 260)
        pen.fillStyle = front as string
        pen.font = '84px Slab'
        pen.textAlign = 'center'
        pen.fillText(text as string, 256, 180)
      }), 0.2, 0.117, [0.1 + (x as number), 2.0, 0.995], this.cards, true)
      card.rotation.set(-Math.PI / 2, 0, turn as number)
      card.name = `card_${id}`
    })
    const flip = () => {
      if (!this.atDoor) return
      this.open = !this.open
      const at = place([0.1, 1.83, 1.16])
      this.feel(this.open ? { noise: 'open', at, word: ['CLICK!', '¡CLIC!'], pieces: 26, size: 1.3, kick: 0.5 } : { noise: 'shut', at, word: ['CLACK!', '¡CLAC!'], pieces: 6, kick: 1 })
    }
    const sit = (who: string) => () => { if (this.atTable) this.chosen(who) }
    const deal = (id: string, url: string) => () => {
      this.feel({ noise: 'card', at: this.cards.getObjectByName(`card_${id}`)!.position.clone(), pieces: 20 })
      open(url, '_blank', 'noopener')
    }
    this.hot = {
      case: flip, case_lid: flip, case_glow: flip, wolf: flip,
      pig: sit('bigpig'), tomato: sit('pomo'), cloud: sit('clima'),
      card_linkedin: deal('linkedin', 'https://www.linkedin.com/in/sergio-de-iscar-valera/'),
      card_github: deal('github', 'https://github.com/SergioDeIscarValera'),
    }
    this.mark('case_lid', () => this.atDoor ? place([0.1, 1.83, 1.16]) : undefined)
    this.mark('pig', () => this.atTable ? this.spotOf('pig_head', [-0.1, 0.2, 0.42]) : undefined)
    this.mark('tomato', () => this.atTable ? this.spotOf('tomato_head', [0, 0, 0.42]) : undefined)
    this.bag = this.plate(brand, 0.17, 0.17, [-0.98, 1.895, 1.09])
  }

  /** A guest has been spoken to, at the table or from the buttons. */
  greet(who: string) {
    const { node, noise, word, colour } = GUESTS[who]
    this.feel({ noise, word, colour, at: node === 'table' ? place([-0.52, -0.86, 0.78]) : this.spotOf(node, [0, 0, 0.15]), pieces: 14, kick: 0.5 })
  }

  play({ shot, time, gap, eye, breath }: Moment) {
    const hero = shot === 'case' || shot === 'inside'
    if (shot === 'inside') {
      this.open = true
      this.opened = 1
    }
    this.atTable = !hero
    this.atDoor = shot === 'case'
    this.cards.visible = hero
    this.opened += ((hero && this.open ? 1 : 0) - this.opened) * (time ? 1 - Math.exp(-gap * 2.4) : 1)
    const opened = hero ? this.opened : 0
    const flicker = 1 + Math.sin(time * 9) * 0.03 + Math.sin(time * 23) * 0.02
    this.bag.visible = !hero // It would sit behind the name.
    this.node('case_lid').rotation.x = opened * 1.85
    this.glow.intensity = opened * 1.1 * flicker
    this.rays.material.uniforms.power.value = opened * 0.26 * flicker
    this.rays.visible = opened > 0.01
    this.lamp.intensity = 9 * (1 - opened * 0.5)
    const shiver = shot === 'all' || shot === 'bigpig' ? Math.sin(time * 31) * 0.008 : 0
    this.pose('hen_head', 0.03 * breath + eye.y * 0.1, -eye.x * 0.25 + jerk(time) * 0.07, jerk(time) * 0.03)
    this.pose('wolf_head', hero ? 0.4 - opened * 0.06 : 0.02 * breath, -eye.x * 0.08)
    this.pose('pig_head', shot === 'all' ? -0.16 : 0.02 * breath, (shot === 'bigpig' ? -0.32 : 0.05) + shiver)
    this.pose('tomato_head', 0.02 * breath, shot === 'pomo' ? -eye.x * 0.2 : 0.2, Math.sin(time * 0.8) * 0.04)
    this.pose('cloud_head', 0.03 * breath, shot === 'clima' ? -eye.x * 0.2 : 0, Math.sin(time * 0.6) * 0.05)
    this.pose('hen_arm_point', 0.02 * breath)
    this.pose('pig_arm', shot === 'bigpig' ? 0.03 * Math.sin(time * 1.1) : 0)
  }
}

/** The light that leaves the case: open sheets that fade as they rise. */
function makeRays() {
  const points: number[] = []
  const heights: number[] = []
  const base = [[-0.23, -0.15], [0.23, -0.15], [0.23, 0.15], [-0.23, 0.15]]
  base.forEach(([x, y], i) => {
    if (i === 0) return // The lid stands on that side; a sheet there would veil the wolf.
    const [u, v] = base[(i + 1) % 4]
    const quad: [Place, number][] = [[[x, y, 0], 1], [[u, v, 0], 1], [[u * 2.1, v * 2.4, 0.75], 0], [[x * 2.1, y * 2.4, 0.75], 0]]
    for (const k of [0, 1, 2, 0, 2, 3]) {
      points.push(...place(quad[k][0]).toArray())
      heights.push(quad[k][1])
    }
  })
  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(points, 3))
  geometry.setAttribute('low', new THREE.Float32BufferAttribute(heights, 1))
  const material = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { power: { value: 0 } },
    vertexShader: 'attribute float low; varying float near; void main() { near = low; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform float power; varying float near; void main() { gl_FragColor = vec4(vec3(1.0, 0.62, 0.10) * near * near * power, 1.0); }',
  })
  const rays = new THREE.Mesh(geometry, material)
  rays.position.copy(place([0.1, 1.99, 0.99]))
  return rays
}

const MESS = 11
const STAINS = 8
const SWEPT: [string, string][] = [['ZAP!', '¡ZAS!'], ['WHISK!', '¡FIU!'], ['PLINK!', '¡PLIN!']]
/** Each piece that leaves plays the next note of the tune: semitones from its long D. */
const TUNE = [-12, -9, -5, -6, -5, 0, -7, -4, 0, -1, 0]

/** Somebody else's kitchen, first thing in the morning. */
export class Kitchen extends FilmSet {
  protected readonly model = 'kitchen'
  readonly shots: Record<string, Shot> = {
    main: { from: [-0.78, -2.6, 1.46], look: [-0.86, 0.6, 1.3], lens: 33, tall: { from: [-0.46, -3.3, 1.5], look: [-0.46, 0.6, 1.16], lens: 39 } },
  }
  /** The three stains are for good: they need a yes. */
  allowed = false
  ask: () => void = () => {}
  tidied: (pieces: number) => void = () => {}
  private readonly gone: boolean[] = Array(MESS).fill(false)
  private readonly left: number[] = Array(MESS).fill(1)
  private nod = 0

  static readonly pieces = MESS

  clean(k: number) {
    if (this.gone[k]) return
    const at = this.spotOf(`mess_${k}`, [0, -0.05, 0.03])
    if (k >= STAINS && !this.allowed) {
      this.feel({ noise: 'ask', at, word: ['MAY I?', '¿PUEDO?'], pieces: 0 })
      return this.ask()
    }
    this.gone[k] = true
    this.nod = 1
    const clean = this.gone.filter(Boolean).length
    this.feel({ noise: 'note', steps: TUNE[clean - 1], at, word: SWEPT[k % 3], colour: k < STAINS ? '#efe7d6' : '#c2152f', pieces: 16, kick: 0.3 })
    if (k >= STAINS) this.feel({ noise: 'wipe' })
    if (clean === MESS) setTimeout(() => this.feel({ noise: 'clean', at: this.spotOf('wolf_head', [0.1, -0.3, 0.1]), word: ['CLEAN!', '¡LIMPIO!'], pieces: 26, size: 2, kick: 1.2 }), 450)
    this.tidied(clean)
  }

  restart() {
    this.gone.fill(false)
    this.allowed = false
    this.tidied(0)
  }

  protected dress() {
    this.sky('#f7efd8', '#4a4030', 1.25)
    this.spot('#fff2d2', 40, [-1.6, -2.6, 2.5], [-0.2, 0.6, 1.0], 0.95)
    this.bulb('#dff0ff', 5, [0.8, 1.2, 1.9], 4)
    for (let k = 0; k < MESS; k++) this.hot[`mess_${k}`] = () => this.clean(k)
    this.mark(() => `mess_${this.gone.indexOf(false)}`, () => {
      const next = this.gone.indexOf(false)
      return next < 0 ? undefined : this.spotOf(`mess_${next}`, next < STAINS ? [0, 0, 0.06] : [0, -0.03, 0])
    })
  }

  play({ time, gap, eye, breath }: Moment) {
    const sip = smooth(Math.sin(time * 0.45), 0.82, 0.98)
    this.nod = Math.max(0, this.nod - gap * 2.2)
    this.pose('wolf_head', 0.02 * breath - sip * 0.1 + 0.16 * Math.sin(this.nod * Math.PI), eye.x * 0.3)
    this.pose('wolf_arm_mug', -sip * 0.42 + 0.01 * breath)
    // Half past eight, and the clock is right about the hour only.
    this.pose('clock_hour', 0, 0, -Math.PI * 2 * (8.5 / 12))
    this.pose('clock_minute', 0, 0, -Math.PI - time * 0.1)
    for (let k = 0; k < MESS; k++) {
      const wanted = this.gone[k] ? 0 : 1
      this.left[k] += (wanted - this.left[k]) * (time ? 1 - Math.exp(-gap * 9) : 1)
      const node = this.node(`mess_${k}`)
      node.visible = this.left[k] > 0.02
      node.scale.setScalar(Math.max(0.01, this.left[k]))
    }
  }
}

/** The twist contest. The band is on when the music is. */
export class Diner extends FilmSet {
  protected readonly model = 'twist'
  readonly shots: Record<string, Shot> = {
    main: { from: [-0.5, -4.7, 1.02], look: [-0.55, 1.4, 1.32], lens: 34, tall: { from: [0, -5.6, 1.1], look: [0, 1.4, 1.35], lens: 38 } },
  }
  /** Turns the music on or off, and tells which. */
  toggle: () => boolean = () => false
  private going = 0
  get lively() {
    return this.going > 0.05
  }
  private neon!: THREE.PointLight

  protected dress() {
    this.sky('#b9c4ea', '#2a1a1a', 0.85)
    this.spot('#fff0cf', 90, [-1.2, -4.5, 4.2], [0, 0.4, 0.9], 0.7)
    this.bulb('#ffcf96', 14, [0, 5.4, 2.4], 7)
    this.neon = this.bulb('#4f7dff', 12, [0, 2.0, 3.6], 8)
    for (const name of ['metronome', 'metronome_arm', 'hen', 'wolf']) this.hot[name] = () => this.strike()
    this.mark('metronome', () => this.going < 0.1 ? this.spotOf('metronome', [0, -0.4, 0.95]) : undefined)
  }

  strike() {
    const on = this.toggle()
    this.feel({ at: this.spotOf('metronome', [0, -0.4, 0.8]), word: on ? ['HIT IT!', '¡DALE!'] : ['SHH!', '¡CHIST!'], pieces: 20, kick: 0.6 })
  }

  play({ time, gap, eye, beat: heard }: Moment) {
    this.going += ((heard === undefined ? 0 : 1) - this.going) * (1 - Math.exp(-gap * 5))
    const beat = heard ?? time * 1.8
    const swing = Math.sin(beat * Math.PI)
    const much = 0.12 + this.going * 0.88
    const dance = (name: string, side: number) => {
      const twist = Math.sin(beat * Math.PI + (side > 0 ? 0.6 : 0))
      this.pose(name, 0.05 * much * Math.sin(beat * Math.PI * 0.5), 0.5 * twist * much, 0.07 * twist * much * side, -0.03 * Math.abs(swing) * much)
      this.pose(`${name}_head`, 0.12 * much * Math.abs(swing), -0.32 * twist * much - eye.x * 0.15, 0.05 * twist * much)
      // The fists go up to the chin and no further: higher, they would cross the face.
      this.pose(`${name}_arm_left`, (0.04 + 0.36 * twist) * much, 0.12 * twist)
      this.pose(`${name}_arm_right`, (0.04 - 0.36 * twist) * much, 0.12 * twist)
    }
    dance('hen', -1)
    dance('wolf', 1)
    this.pose('metronome_arm', 0, 0, 0.36 * Math.sin(beat * Math.PI) * (time ? 1 : 0.6))
    this.neon.intensity = 10 + this.going * 9 * Math.exp(-(beat % 1) * 3)
  }
}

/** The one thing that was kept safe for years. */
export class Speech extends FilmSet {
  protected readonly model = 'console'
  readonly game = new Game()
  readonly shots: Record<string, Shot> = {
    main: { from: [-0.22, -1.95, 1.18], look: [-0.26, 0.4, 1.1], lens: 38, tall: { from: [0.09, -3.0, 1.2], look: [0.09, 0.4, 0.98], lens: 48 } },
  }

  protected dress() {
    this.sky('#f6dfae', '#4a3420', 1.05)
    this.spot('#ffe3ac', 34, [-1.4, -1.7, 2.3], [0, 0.6, 0.9], 0.9)
    this.bulb('#ffcf8a', 8, [1.4, 2.6, 2.0])
    const gadget = this.node('gadget')
    const screen = (offset: Place) => this.spotOf('gadget', offset)
    this.game.told = (event) => {
      if (event === 'jump') this.feel({ noise: 'jump', at: screen([0.02, -0.06, 0.08]), pieces: 8, size: 0.6 })
      if (event === 'coin') this.feel({ noise: 'coin', at: screen([-0.1, -0.06, 0.16]), pieces: 5, size: 0.5 })
      if (event === 'hurt') this.feel({ noise: 'hurt', at: screen([-0.08, -0.06, 0.08]), word: ['OUCH!', '¡AY!'], colour: '#c2152f', pieces: 14, kick: 0.6 })
      if (event === 'reload') this.feel({ noise: 'reload', at: screen([0, -0.06, 0.1]), word: ['0.07 s', '0,07 s'], pieces: 20, kick: 0.4 })
    }
    this.hot.gadget = () => this.game.jump()
    this.hot.hen = () => { this.game.reload() }
    this.mark('gadget', () => this.game.touched ? undefined : this.spotOf('gadget', [0.13, -0.04, -0.07]))
    this.plate(this.game.top, 0.256, 0.152, [0, -0.0235, 0.118], gadget, true)
    this.plate(this.game.bottom, 0.176, 0.132, [0, -0.0275, -0.1], gadget, true)
  }

  play({ time, gap, eye, breath }: Moment) {
    this.game.step(gap)
    this.pose('hen_head', 0.03 * breath + eye.y * 0.08, 0.5 + eye.x * 0.22 + jerk(time) * 0.06, jerk(time) * 0.03)
    this.pose('hen_arm_give', 0.015 * breath)
    this.pose('gadget', -0.1 + eye.y * 0.12, eye.x * 0.3, 0, 0.004 * breath)
  }
}

/** Seen from the boot of the car. */
export class Trunk extends FilmSet {
  protected readonly model = 'trunk'
  private roll = 0
  get lively() {
    return this.roll > 0
  }
  readonly shots: Record<string, Shot> = {
    main: { from: [0.05, -0.12, 0.62], look: [0.1, 1.5, 1.95], lens: 52, tall: { from: [0.06, -0.3, 0.55], look: [0.08, 1.5, 1.95], lens: 66 } },
  }

  protected dress() {
    this.scene.background = new THREE.Color('#4d83c4')
    this.sky('#dfeaff', '#6b5a48', 1.5)
    this.spot('#fff4da', 60, [2.6, -1.8, 4.6], [0, 1.4, 1.4], 0.8)
    this.hot.drone = () => {
      if (this.roll > 0) return
      this.roll = 1
      this.feel({ noise: 'roll', at: this.spotOf('drone', [0, -0.3, -0.1]), word: ['WHOOSH!', '¡FIUUU!'], pieces: 14, size: 0.8 })
    }
    this.mark('drone', () => this.roll > 0 ? undefined : this.spotOf('drone'))
  }

  play({ time, gap, eye, breath }: Moment) {
    this.roll = Math.max(0, this.roll - gap * 0.9)
    this.pose('wolf_head', 0.02 * breath, eye.x * 0.15)
    this.pose('hen_head', 0.02 * breath, eye.x * 0.25 + jerk(time) * 0.07, jerk(time) * 0.03)
    this.pose('hen_arm_pad', 0.03 * Math.sin(time * 2.1))
    // The drone goes where the pointer goes.
    this.pose('drone', 0.06 * Math.sin(time * 1.1) + eye.y * 0.2, 0.12 * Math.sin(time * 0.5), -eye.x * 0.35 + 0.05 * Math.sin(time * 0.8) + smooth(this.roll) * Math.PI * 4, 0.05 * Math.sin(time * 1.6))
    const drone = this.node('drone')
    drone.position.x += eye.x * 0.55 + 0.05 * Math.sin(time * 0.7)
    drone.position.y -= eye.y * 0.25
    for (let k = 0; k < 4; k++) this.pose(`prop_${k}`, 0, time * (k % 3 ? 38 : -38) + k)
  }
}

export const LEGS = 6
const ROAD = 40

/** The back seat. Each sign of the road is a place he worked at. */
export class Car extends FilmSet {
  protected readonly model = 'car'
  readonly shots: Record<string, Shot> = {
    main: { from: [0, -0.42, 1.24], look: [0, 4, 1.62], lens: 44, push: 0.3, reach: [0.42, 0.08], tall: { from: [0, -0.62, 1.24], look: [0, 4, 1.45], lens: 58 } },
  }
  private readonly signs: { still: THREE.Texture; film: THREE.VideoTexture; video: HTMLVideoElement; face: THREE.MeshBasicMaterial }[] = []

  constructor(private readonly art: string[]) {
    super()
  }

  protected dress() {
    this.scene.background = new THREE.Color('#dcc48c')
    this.scene.fog = new THREE.Fog('#dcc48c', 34, 90)
    this.sky('#fff0cf', '#5a4632', 1.5)
    const sun = this.spot('#ffe7b0', 60, [-3.5, 5.5, 5.5], [0.2, 0.6, 0.8], 0.7)
    sun.shadow.camera.near = 1
    sun.shadow.mapSize.set(2048, 2048)
    sun.shadow.normalBias = 0.09
    this.bulb('#ffe9c0', 420, [-6, 2, 14], 80)
    const honk = () => {
      this.honk = 1
      this.feel({ noise: 'horn', at: this.spotOf('wheel', [0.1, 0, 0.12]), word: ['HONK!', '¡MEEEC!'], pieces: 10, kick: 0.8 })
    }
    for (const name of ['wheel', 'hen', 'wolf', ...this.art.map((_, k) => `sign_${k}`)]) this.hot[name] = honk
    this.mark('wheel', () => this.honk > 0 ? undefined : this.spotOf('wheel', [0.16, -0.02, 0.1]))
    // Each sign carries a film of its card, and a still for a browser that does not let it play.
    this.art.forEach((url, k) => {
      const still = new THREE.TextureLoader().load(`${url}.webp`)
      const video = Object.assign(document.createElement('video'), { muted: true, loop: true, playsInline: true, preload: 'none' })
      const film = new THREE.VideoTexture(video)
      for (const texture of [still, film]) {
        texture.colorSpace = THREE.SRGBColorSpace
        texture.anisotropy = 4
      }
      const face = this.plate(still, 6.1, 4.0, [0, -0.09, 2.85], this.node(`sign_${k}`), true).material as THREE.MeshBasicMaterial
      face.transparent = false
      this.signs.push({ still, film, video, face })
    })
  }

  /** They answer to who calls from behind. */
  private honk = 0
  private passed = -1

  /** Only the sign that is read plays: a film that waits takes as much memory as one that moves. */
  private roll(k: number, away: number) {
    const { still, film, video, face } = this.signs[k]
    const loaded = video.hasAttribute('src')
    if (away < 0.6 && video.paused) {
      if (!loaded) video.src = `${this.art[k]}.mp4`
      void video.play().catch(() => {})
    } else if (away > 0.9 && loaded) {
      video.pause()
      video.removeAttribute('src')
      video.load()
      film.dispose()
    }
    if (away > 2.5) still.dispose()
    const map = video.readyState > 2 && video.currentTime > 0 ? film : still
    if (face.map === map) return
    face.map = map
    face.needsUpdate = true // A film is decoded in the shader, and a still is not.
  }

  /** The road never stops. */
  get lively() {
    return true
  }

  leave() {
    super.leave()
    this.passed = -1
    this.signs.forEach((_, k) => this.roll(k, Infinity))
  }

  play({ time, gap, eye, leg, breath }: Moment) {
    // One sign more goes over the roof.
    const next = Math.round(leg)
    if (this.passed >= 0 && next !== this.passed) this.feel({ noise: 'sign', kick: 0.8 })
    this.passed = next
    this.honk = Math.max(0, this.honk - gap * 2)
    const travel = time * 7 + leg * ROAD
    this.signs.forEach((_, k) => {
      const away = 14 + (k - leg) * ROAD
      const node = this.node(`sign_${k}`)
      node.visible = away > -2 && away < 88
      node.position.z = -(away + Math.sin(time * 0.35) * 0.5)
      // It hangs low to be read, and climbs over the car as it comes.
      node.position.y = Math.max(0, 13 - away) * 0.4 - 0.55
      this.roll(k, time > 0 ? Math.abs(k - leg) : 1)
    })
    const pass = (name: string, k: number, gap: number, period: number) => {
      this.node(name).position.z = -((((k * gap - travel) % period) + period) % period) + 6
    }
    for (let k = 0; k < 10; k++) pass(`palm_${k}`, k, 11, 110)
    for (let k = 0; k < 8; k++) pass(`house_${k}`, k, 14, 112)
    this.node('lines').position.z = travel % 7
    const bump = Math.sin(time * 11) * 0.003 + Math.sin(time * 2.3) * 0.004
    // They talk: one turns to the other, then to the road.
    const talk = smooth(Math.sin(time * 0.55), 0.1, 0.5)
    const answer = smooth(Math.sin(time * 0.55 + 2.4), 0.2, 0.6)
    this.pose('hen_head', 0.02 * Math.sin(time * 5) * talk + 0.025 * breath, -0.78 * talk + jerk(time) * 0.05, 0, bump)
    this.pose('wolf_head', 0.02 * Math.sin(time * 4) * answer + 0.025 * breath, 0.78 * answer, 0, -bump)
    this.pose('wheel', 0.12 * Math.sin(this.honk * Math.PI), 0, 0.05 * Math.sin(time * 0.9) - eye.x * 0.2)
  }
}

export interface Tool { name: string; path: string; colour: string }

/** The labels of the tools, in one picture. */
const CELL = 160
const COLUMNS = 8

/** The pawnshop. What he works with, on the shelves. */
export class Shop extends FilmSet {
  protected readonly model = 'shop'
  readonly shots: Record<string, Shot> = {
    main: { from: [0, -3.5, 1.7], look: [0, 1.4, 1.42], lens: 37, push: 1.1, reach: [0.12, 0.4], tall: { from: [0, -2.9, 1.7], look: [0, 1.4, 1.36], lens: 44 } },
  }
  /** Tells which tool is in the hand. */
  named: (tool?: Tool) => void = () => {}
  private held = -1
  private readonly out: number[] = []
  private readonly batches: THREE.BatchedMesh[] = []

  constructor(private readonly tools: () => Promise<Tool[]>) {
    super()
  }

  /** Puts the box and the label of a tool where its node is. */
  private lay(k: number) {
    const node = this.node(`tool_${k}`)
    node.updateMatrix()
    for (const each of this.batches) each.setMatrixAt(k, node.matrix)
  }

  async load() {
    const [tools] = await Promise.all([this.tools(), super.load()])
    // Forty boxes and forty labels, drawn as two things.
    const box = (k: number) => {
      const node = this.node(`tool_${k}`)
      return (node instanceof THREE.Mesh ? node : node.children[0]) as THREE.Mesh<THREE.BufferGeometry, THREE.Material>
    }
    const { geometry, material } = box(0)
    const label = new THREE.PlaneGeometry(0.3, 0.3).translate(0, 0, 0.108)
    const sheet = drawing(CELL * COLUMNS, CELL * Math.ceil(tools.length / COLUMNS), (pen) => {
      pen.fillStyle = '#151411'
      pen.fillRect(0, 0, pen.canvas.width, pen.canvas.height)
      tools.forEach((tool, k) => {
        pen.setTransform(4, 0, 0, 4, (k % COLUMNS) * CELL + 32, Math.floor(k / COLUMNS) * CELL + 26)
        pen.fillStyle = tool.colour
        pen.fill(new Path2D(tool.path))
      })
    })
    const batch = (each: THREE.BufferGeometry, ink: THREE.Material) => {
      const made = new THREE.BatchedMesh(tools.length, each.attributes.position.count * tools.length, each.index!.count * tools.length, ink)
      made.frustumCulled = made.perObjectFrustumCulled = made.sortObjects = false
      made.userData.names = tools.map((_, k) => `tool_${k}`)
      this.scene.add(made)
      this.batches.push(made)
      return made
    }
    const boxes = batch(geometry, material)
    boxes.castShadow = boxes.receiveShadow = true
    const labels = batch(label, new THREE.MeshBasicMaterial({ map: sheet }))
    tools.forEach((tool, k) => {
      boxes.addInstance(boxes.addGeometry(box(k).geometry))
      const cut = label.clone()
      const { uv } = cut.attributes
      const rows = Math.ceil(tools.length / COLUMNS)
      for (let i = 0; i < uv.count; i++) uv.setXY(i, ((k % COLUMNS) + uv.getX(i)) / COLUMNS, 1 - (Math.floor(k / COLUMNS) + 1 - uv.getY(i)) / rows)
      labels.addInstance(labels.addGeometry(cut))
      this.node(`tool_${k}`).removeFromParent()
      this.lay(k)
      this.out.push(0)
      this.hot[`tool_${k}`] = () => {
        this.held = this.held === k ? -1 : k
        const at = this.spotOf(`tool_${k}`, [0, -0.2, 0])
        this.feel(this.held < 0 ? { noise: 'back', at, pieces: 6 } : { noise: 'take', steps: [0, 2, 4, -3, -5][k % 5], at, word: ['CLING!', '¡CLIN!'], colour: tool.colour === '#000000' ? '#f1c32d' : tool.colour, pieces: 16, kick: 0.3 })
        this.named(this.held < 0 ? undefined : tool)
      }
    })
  }

  protected dress() {
    this.sky('#e8dfb8', '#2a2218', 0.75)
    this.spot('#ffe9bd', 46, [-1.4, -2.4, 3.1], [0.1, 1.5, 1.3], 0.85)
    this.bulb('#67f08a', 5, [2.1, 0.6, 2.7], 4)
    this.bulb('#ff4a5e', 4, [-2.4, -0.4, 2.8], 4)
    const neon = drawing(320, 320, (pen) => {
      pen.lineWidth = 10
      pen.strokeStyle = '#ff4a5e'
      pen.strokeRect(12, 12, 296, 296)
      pen.fillStyle = '#67f08a'
      pen.textAlign = 'center'
      pen.font = '66px Slab'
      ;['TOOLS', 'TO', 'LOAN'].forEach((line, i) => pen.fillText(line, 160, 102 + i * 76))
    })
    this.plate(neon, 0.7, 0.7, [2.5, 0.95, 2.05], this.scene, true)
  }

  play({ time, gap, eye }: Moment) {
    this.out.forEach((_, k) => {
      const wanted = this.held === k ? 1 : this.over === `tool_${k}` ? 0.22 : 0
      this.out[k] += (wanted - this.out[k]) * (time ? 1 - Math.exp(-gap * 8) : 1)
      const near = this.out[k]
      if (near < 0.001 && wanted === 0) {
        if (near === 0) return
        this.out[k] = 0
      }
      const node = this.node(`tool_${k}`)
      this.pose(`tool_${k}`, 0, near * (Math.sin(time * 1.3) * 0.35 + eye.x * 0.3))
      // The one that is taken comes to the middle of the shop.
      const go = smooth(this.out[k], 0.22, 1)
      node.position.lerp(place([eye.x * 0.3, -1.25, 1.72]), go * 0.98)
      node.position.z += this.out[k] * 0.3 * (1 - go)
      this.lay(k)
    })
  }
}

/** What he can say, with the noise and the word of each one. */
const SAYS = [
  { noise: 'yes', label: ['YES', 'SÍ'], word: ['YES!', '¡SÍ!'], colour: '#f1c32d' },
  { noise: 'no', label: ['NO', 'NO'], word: ['NO!', '¡NO!'], colour: '#c2152f' },
  { noise: 'ask', label: ['?', '?'], word: ['?', '?'], colour: '#efe7d6' },
] as const
/** Seconds: the phone rings, he thinks, he answers and the picture rests. */
const RINGS = 0.75
const ANSWERS = 1.35
const RESTS = 2.6

/** The boss by the pool. He picks up the phone, hears a question and says one word. */
export class Balcony extends FilmSet {
  protected readonly model = 'balcony'
  readonly shots: Record<string, Shot> = {
    main: { from: [-0.1, -2.6, 1.28], look: [-0.2, 0.4, 1.13], lens: 32, push: 0.4, reach: [0.05, 0.1], tall: { from: [0.17, -3.4, 1.36], look: [0.15, 0.4, 0.96], lens: 46 } },
  }
  /** Tells the page what he was asked, and what he said once he says it. */
  told: (call: Call, answer?: number) => void = () => {}
  private call = -1
  private since = Infinity
  private heard = 0
  private neigh = 0
  private screen!: THREE.CanvasTexture
  private drawn = ''
  get lively() {
    return this.since < RESTS || this.neigh > 0
  }

  /** The option he is most sure of, in the language of the page. */
  private get answer() {
    const shares = CALLS[this.call].shares[spoken()]
    return shares.indexOf(Math.max(...shares))
  }

  ask() {
    if (this.since < ANSWERS) return
    this.call = (this.call + 1) % CALLS.length
    this.since = 0
    this.feel({ noise: 'ring', at: this.spotOf('phone', [0, -0.05, 0.1]), word: ['RING!', '¡RING!'], pieces: 10, size: 0.8, kick: 0.4 })
    this.told(CALLS[this.call])
  }

  protected dress() {
    this.scene.background = new THREE.Color('#bcd0d6')
    this.sky('#eaf3f6', '#7a6a4c', 1.35)
    this.spot('#fff0c8', 60, [-2.6, -3.2, 3.9], [0.1, 0.2, 0.9], 0.75, 12)
    this.bulb('#fff0d0', 260, [-6, 4, 12], 70)
    this.screen = drawing(480, 250)
    this.plate(this.screen, 0.43, 0.224, [0, -0.1315, 0.135], this.node('machine'), true)
    for (const name of ['phone', 'machine']) this.hot[name] = () => this.ask()
    this.hot.horse = () => {
      if (this.since < RESTS || this.neigh > 0) return
      this.neigh = 1
      this.feel({ noise: 'whinny', at: this.spotOf('horse_head', [0.3, -0.45, 0.12]), word: ['NEIGH!', '¡IIIH!'], pieces: 12, kick: 0.5 })
    }
    this.mark('phone', () => this.since < RESTS ? undefined : this.spotOf('phone', [-0.03, -0.05, 0.03]))
  }

  /** The machine: the calls so far, and a bar for each thing he could say. */
  private show(grown: number) {
    const shares = this.call < 0 ? [0, 0, 0] : CALLS[this.call].shares[spoken()]
    const said = this.call >= 0 && grown === 1
    const state = `${this.call} ${this.heard} ${grown.toFixed(2)} ${spoken()}`
    if (state === this.drawn) return
    this.drawn = state
    const pen = (this.screen.image as HTMLCanvasElement).getContext('2d')!
    pen.fillStyle = '#0c0b09'
    pen.fillRect(0, 0, 480, 250)
    pen.textBaseline = 'middle'
    pen.textAlign = 'left'
    pen.font = '30px Slab'
    pen.fillStyle = '#f1c32d'
    pen.fillText('JUAN-NANO', 18, 30)
    pen.textAlign = 'right'
    pen.font = '700 32px Mono'
    pen.fillStyle = '#ff4a5e'
    pen.fillText(String(this.heard).padStart(2, '0'), 462, 31)
    SAYS.forEach(({ label }, k) => {
      const y = 88 + k * 62
      const won = said && k === this.answer
      pen.beginPath()
      pen.roundRect(18, y - 24, 92, 48, 24)
      pen.fillStyle = won ? '#f1c32d' : '#2b2924'
      pen.fill()
      pen.textAlign = 'center'
      pen.font = '700 30px Mono'
      pen.fillStyle = won ? '#0c0b09' : '#efe7d6'
      pen.fillText(label[spoken()], 64, y + 2)
      pen.fillStyle = '#2b2924'
      pen.fillRect(128, y - 11, 222, 22)
      pen.fillStyle = won ? '#f1c32d' : '#b98f1c'
      pen.fillRect(128, y - 11, 2.22 * shares[k] * grown, 22)
      if (!said) return
      pen.textAlign = 'right'
      pen.font = '700 27px Mono'
      pen.fillStyle = won ? '#efe7d6' : '#a49e91'
      pen.fillText(percent(shares[k]), 466, y + 2)
    })
    this.screen.needsUpdate = true
  }

  play({ gap, eye, breath }: Moment) {
    this.neigh = Math.max(0, this.neigh - gap * 1.1)
    const before = this.since
    this.since += gap
    if (before < ANSWERS && this.since >= ANSWERS) {
      const { noise, word, colour } = SAYS[this.answer]
      this.heard += 1
      this.feel({ noise, word: [...word], colour, at: this.spotOf('horse_head', [0.3, -0.45, 0.12]), pieces: 18, size: 1.1, kick: 0.7 })
      this.told(CALLS[this.call], this.answer)
    }
    this.show(smooth(this.since, RINGS, ANSWERS))
    const ringing = this.since < RINGS ? Math.sin(this.since * 90) * 0.05 : 0
    const said = smooth(this.since, ANSWERS, ANSWERS + 0.08) * (1 - smooth(this.since, ANSWERS + 0.8, ANSWERS + 1.1))
    const swing = said * Math.sin((this.since - ANSWERS) * 15)
    const how = this.call < 0 ? -1 : this.answer
    const listens = smooth(this.since, 0.2, RINGS) * (1 - smooth(this.since, ANSWERS, ANSWERS + 0.2))
    // Yes goes up and down, no goes from side to side, and a doubt leans the head.
    this.pose('horse_head', 0.02 * breath + 0.05 * listens + (how === 0 ? 0.17 * swing : 0) - 0.3 * Math.sin(this.neigh * Math.PI), 0.5 + eye.x * 0.14 + (how === 1 ? 0.24 * swing : 0), 0.05 * listens + (how === 2 ? 0.2 * said : 0) + 0.05 * Math.sin(this.neigh * 34) * this.neigh)
    this.pose('horse_arm_phone', 0.01 * breath)
    this.pose('phone', 0, ringing, ringing)
  }
}
