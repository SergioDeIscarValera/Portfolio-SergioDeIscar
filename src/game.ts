import type * as THREE from 'three'
import { drawing } from './set'

const INKS: Record<string, string> = { r: '#c2152f', g: '#f1c32d', k: '#0c0b09', w: '#efe7d6', b: '#8a6f1a', p: '#e8a0a0' }

/** Who runs: the picture changes while the game goes on. */
const HEROES: Record<string, string[]> = {
  hen: [
    '....rr......',
    '...rrrr.....',
    '...ggggg....',
    '..ggggkgg...',
    '..gggggggww.',
    'g.ggggggr...',
    'gggggggrr...',
    'ggggggggg...',
    '.gggggggg...',
    '..gggggg....',
  ],
  wolf: [
    '...g...g....',
    '...gg.gg....',
    '...ggggg....',
    '...gkggkg...',
    '...gggggggk.',
    'b...ggggg...',
    'bb..rkr.....',
    '.kkkkkkkk...',
    '..kkkkkkk...',
    '..kkkkkk....',
  ],
  pig: [
    '...pp..pp...',
    '...pppppp...',
    '...pkppkp...',
    '...ppppppp..',
    '...pprrrrp..',
    'p.ppppppp...',
    '.pppppppp...',
    '..ppppppp...',
    '..ppppppp...',
    '..pppppp....',
  ],
}
const NAMES = Object.keys(HEROES)
const WIDE = 200
const HIGH = 120
const FLOOR = 98
const BUG = ['k.k.k', '.rrr.', 'krkrk', '.rrr.', 'k.k.k']

/** The runner on the gold console. It plays by itself until somebody touches it. */
export class Game {
  readonly top: THREE.CanvasTexture
  readonly bottom: THREE.CanvasTexture
  score = 0
  private readonly pen: CanvasRenderingContext2D
  private readonly log: CanvasRenderingContext2D
  private hero = 0
  private lines = ['host connected']
  private bars: number[] = Array(36).fill(8)
  private bugs = [140, 230, 330]
  private height = 0
  private speed = 0
  private run = 0
  private fall = 0
  private flash = 0
  /** Seconds that the visitor keeps the console after a jump; then it plays by itself again. */
  private hold = 0
  private due = 0
  get touched() {
    return this.hold > 0
  }
  /** Tells what happens in the match, once somebody plays it. */
  told: (event: 'jump' | 'coin' | 'hurt' | 'reload') => void = () => {}

  constructor() {
    this.top = drawing(WIDE, HIGH)
    this.bottom = drawing(320, 240)
    this.top.magFilter = 1003 // NearestFilter: the pixels stay square.
    this.pen = (this.top.image as HTMLCanvasElement).getContext('2d')!
    this.log = (this.bottom.image as HTMLCanvasElement).getContext('2d')!
  }

  jump() {
    this.hold = 5
    if (this.height < 1) this.told('jump')
    this.leap()
  }

  /** New code in the running game: the score and the place stay. */
  reload() {
    this.hero = (this.hero + 1) % NAMES.length
    this.flash = 1
    this.told('reload')
    this.say('reload game.elf  0.07 s')
    return NAMES[this.hero]
  }

  say(line: string) {
    this.lines = [...this.lines, line].slice(-5)
  }

  step(gap: number) {
    this.hold = Math.max(0, this.hold - gap)
    this.run += gap * 62
    this.speed -= gap * 430
    this.height = Math.max(0, this.height + this.speed * gap)
    if (this.height === 0) this.speed = 0
    this.fall = Math.max(0, this.fall - gap)
    this.flash = Math.max(0, this.flash - gap * 5)
    this.bugs = this.bugs.map((x) => {
      const next = x - gap * 62
      if (next > -10) {
        if (!this.touched && next < 52 && next > 40) this.leap()
        if (Math.abs(next - 32) < 8 && this.height < 7 && this.fall === 0) {
          this.fall = 0.9
          this.score = 0
          if (this.touched) this.told('hurt')
        }
        return next
      }
      this.score += 1
      if (this.touched) this.told('coin')
      return Math.max(...this.bugs) + 72 + Math.random() * 60
    })
    // The little screens change thirty times a second, as many as the console would.
    this.due -= gap
    if (this.due > 0.002) return
    this.due = 1 / 30
    this.bars = [...this.bars.slice(1), 7 + Math.random() * 5 + (this.flash > 0.7 ? 15 : 0)]
    this.paint()
  }

  private leap() {
    if (this.height < 1) this.speed = 142
  }

  private stamp(rows: string[], x: number, y: number, dot = 2) {
    rows.forEach((row, j) => [...row].forEach((ink, i) => {
      if (ink === '.') return
      this.pen.fillStyle = INKS[ink]
      this.pen.fillRect(Math.round(x) + i * dot, Math.round(y) + j * dot, dot, dot)
    }))
  }

  private paint() {
    const { pen, log } = this
    pen.fillStyle = this.flash > 0.8 ? '#efe7d6' : '#2e5f86'
    pen.fillRect(0, 0, WIDE, HIGH)
    pen.fillStyle = '#f1c32d'
    pen.fillRect(158, 14, 16, 16)
    pen.fillStyle = '#3f7ba8'
    for (let k = 0; k < 6; k++) pen.fillRect(((k * 47 - this.run * 0.3) % 280 + 280) % 280 - 40, 62 - (k % 3) * 11, 34, 60)
    pen.fillStyle = '#5c8a3c'
    pen.fillRect(0, FLOOR, WIDE, HIGH)
    pen.fillStyle = '#3e6127'
    for (let k = 0; k < 12; k++) pen.fillRect(((k * 20 - this.run) % 240 + 240) % 240 - 20, FLOOR + 6, 9, 3)
    for (const x of this.bugs) this.stamp(BUG, x, FLOOR - 10)
    if (this.fall === 0 || Math.floor(this.fall * 12) % 2) {
      const y = FLOOR - 24 - this.height
      this.stamp(HEROES[NAMES[this.hero]], 20, y)
      pen.fillStyle = '#c2152f'
      const stride = this.height > 0 ? 0 : Math.floor(this.run / 7) % 2 ? 3 : -3
      pen.fillRect(30 + stride, y + 20, 2, 4)
      pen.fillRect(34 - stride, y + 20, 2, 4)
    }
    pen.font = '16px Mono'
    pen.fillStyle = '#efe7d6'
    pen.fillText(String(this.score).padStart(3, '0'), 8, 20)

    log.fillStyle = '#0c0b09'
    log.fillRect(0, 0, 320, 240)
    this.bars.forEach((value, i) => {
      log.fillStyle = value > 16 ? '#c2152f' : '#f1c32d'
      log.fillRect(12 + i * 8.3, 108 - value * 4, 6, value * 4)
    })
    log.fillStyle = '#ff5a6e'
    log.fillRect(8, 40, 304, 2)
    log.font = '600 19px Mono'
    this.lines.forEach((line, i) => {
      log.fillStyle = i === this.lines.length - 1 ? '#f1c32d' : '#a49e91'
      log.fillText(line, 12, 138 + i * 23)
    })
    this.top.needsUpdate = this.bottom.needsUpdate = true
  }
}
