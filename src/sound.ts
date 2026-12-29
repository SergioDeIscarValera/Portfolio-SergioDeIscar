import index from './tapes.json'

export type Band = keyof typeof index.tapes
export type Noise = keyof typeof index.touches

const BEAT = 60 / 160
/** Each take has four bars, and a little more at each end. */
const TAKE = 16 * BEAT
const EDGE = 0.15
/** How long two takes sound together where they meet. They say the same there. */
const SEAM = 0.02
/** Seconds left of a take when the next one is made ready. */
const AHEAD = 2.5
/** Touches that stay ready. */
const KEPT = 10

/** Half of a sine: two bands that cross keep the loudness of one. */
const RISE = Float32Array.from({ length: 32 }, (_, i) => Math.sin((i / 31) * (Math.PI / 2)))

async function download(name: string) {
  const file = await fetch(`./sound/${name}.mp3`)
  if (!file.ok) throw new Error(`No sound "${name}": ${file.status}`)
  return file.arrayBuffer()
}

/**
 * A band that plays round and round from its takes. Decoded, a minute of music takes some twenty megabytes,
 * so only the take that sounds and the next one are.
 */
class Reel {
  private readonly out: GainNode
  private readonly sources = new Set<AudioBufferSourceNode>()
  private readonly ends: number[]
  private timer = 0
  private stopped = false

  constructor(private readonly context: AudioContext, to: AudioNode, readonly band: Band, private readonly tape: ArrayBuffer) {
    this.out = new GainNode(context, { gain: 0 })
    this.out.connect(to)
    this.ends = index.tapes[band]
  }

  private take(n: number) {
    const k = n % this.ends.length
    return this.context.decodeAudioData(this.tape.slice(k ? this.ends[k - 1] : 0, this.ends[k]))
  }

  /** Enters the tune that began at `began`, wherever it goes. Gives that beginning, which is now for the first band. */
  async start(began: number | undefined) {
    const { context } = this
    const place = () => Math.max(0, context.currentTime + 0.03 - (began ?? Infinity))
    let n = Math.floor(place() / TAKE)
    let buffer = await this.take(n)
    if (Math.floor(place() / TAKE) !== n) buffer = await this.take(n = Math.floor(place() / TAKE))
    if (this.stopped) return
    const now = context.currentTime + 0.03
    const origin = began === undefined ? now : Math.max(began, now - place())
    this.lay(buffer, origin + n * TAKE, Math.max(now, origin))
    this.out.gain.setValueCurveAtTime(RISE, Math.max(now, origin), began === undefined ? 0.02 : 0.7)
    this.follow(origin, n + 1)
    return origin
  }

  /** Puts a take at its time, or from the middle when that time has passed. */
  private lay(buffer: AudioBuffer, at: number, from = at - SEAM / 2) {
    const source = new AudioBufferSourceNode(this.context, { buffer })
    const seam = new GainNode(this.context, { gain: from >= at ? 1 : 0 })
    source.connect(seam).connect(this.out)
    if (from < at) seam.gain.setValueAtTime(0, from).linearRampToValueAtTime(1, from + SEAM)
    const end = at + TAKE - SEAM / 2
    seam.gain.setValueAtTime(1, end).linearRampToValueAtTime(0, end + SEAM)
    source.start(from, EDGE + from - at, end + SEAM - from)
    this.sources.add(source)
    source.onended = () => {
      this.sources.delete(source)
      seam.disconnect()
    }
  }

  private follow(origin: number, n: number) {
    const at = origin + n * TAKE
    const wait = () => {
      const left = at - this.context.currentTime
      this.timer = setTimeout(async () => {
        if (this.stopped) return
        // Suspended, the clock of the music stands still and this one does not.
        if (at - this.context.currentTime > AHEAD + 0.5) return wait()
        const buffer = await this.take(n)
        if (this.stopped) return
        const now = this.context.currentTime + 0.01
        if (now < at + TAKE - 0.5) this.lay(buffer, at, Math.max(now, at - SEAM / 2))
        this.follow(origin, n + 1)
      }, Math.max(0, left - AHEAD) * 1000)
    }
    wait()
  }

  stop(long: number) {
    this.stopped = true
    clearTimeout(this.timer)
    const { gain } = this.out
    const level = gain.value
    const now = this.context.currentTime
    gain.cancelScheduledValues(0)
    gain.setValueCurveAtTime(RISE.map((_, i) => RISE[RISE.length - 1 - i] * level), now, long)
    for (const source of this.sources) source.stop(now + long)
  }
}

/**
 * One tune, played by a band in each scene. All of them keep the same bars, so when the scene changes
 * the new band takes the song where the last one leaves it.
 */
export class Sound {
  on = false
  changed: (on: boolean) => void = () => {}
  private context?: AudioContext
  private music!: GainNode
  private touches!: GainNode
  private packed?: Promise<ArrayBuffer>
  private readonly noises = new Map<Noise, Promise<AudioBuffer>>()
  private playing?: Reel
  private wanted: Band = 'house'
  private began?: number
  private later = 0
  private rest = 0

  constructor() {
    document.addEventListener('visibilitychange', () => {
      if (!this.context || !this.on) return
      void (document.hidden ? this.context.suspend() : this.context.resume())
    })
  }

  /** Whoever silenced the page the last time finds it silent. */
  get refused() {
    try {
      return localStorage.getItem('sound') === 'off'
    } catch {
      return false
    }
  }

  /** Brings the touches before the first one, so that it is answered at once. */
  warm() {
    this.packed ??= download('touches')
    this.packed.catch(() => { this.packed = undefined })
    return this.packed
  }

  /** Has to be called from a touch or a key: browsers let nothing sound before that. */
  turn(on: boolean) {
    if (on === this.on) return
    this.on = on
    this.changed(on)
    try {
      localStorage.setItem('sound', on ? 'on' : 'off')
    } catch {
      // Private windows may refuse storage; the choice then lasts one visit.
    }
    if (on) {
      clearTimeout(this.rest)
      void this.open().resume()
      this.play('on')
      void this.follow()
    } else {
      this.play('off')
      this.playing?.stop(0.25)
      this.playing = this.began = undefined
      // Silence costs nothing once the last touch has sounded.
      this.rest = setTimeout(() => void this.context?.suspend(), 1500)
    }
  }

  /** The band of the scene that is on the screen. */
  band(name: Band) {
    if (name === this.wanted) return
    this.wanted = name
    // Whoever crosses a scene without stopping does not call its band.
    clearTimeout(this.later)
    this.later = setTimeout(() => { if (this.on) void this.follow() }, 160)
  }

  /** Beats since the tune began, or nothing when it is silent. */
  get beat() {
    if (!this.on || this.began === undefined || !this.context) return undefined
    const late = this.context.outputLatency || this.context.baseLatency || 0
    return Math.max(0, this.context.currentTime - late - this.began) / BEAT
  }

  /** `steps` moves it by semitones; `loud` is a share of how it was recorded. */
  play(name: Noise, steps = 0, loud = 1) {
    const { context } = this
    if (!context || (!this.on && name !== 'off')) return
    const asked = context.currentTime
    this.noise(name).then((buffer) => {
      if (context.currentTime - asked > 0.45) return // Too late to be the answer to that touch.
      const source = new AudioBufferSourceNode(context, { buffer, playbackRate: 2 ** (steps / 12) })
      source.connect(new GainNode(context, { gain: loud })).connect(this.touches)
      source.start(0, EDGE, index.touches[name][1])
    }, console.error)
  }

  private noise(name: Noise) {
    const names = Object.keys(index.touches) as Noise[]
    const before = names[names.indexOf(name) - 1]
    const found = this.noises.get(name)
      ?? this.warm().then((all) => this.context!.decodeAudioData(all.slice(before ? index.touches[before][0] : 0, index.touches[name][0])))
    this.noises.delete(name)
    this.noises.set(name, found) // The last one asked for is the last one forgotten.
    found.catch(() => this.noises.delete(name))
    for (const old of [...this.noises.keys()].slice(0, -KEPT)) this.noises.delete(old)
    return found
  }

  private open() {
    if (this.context) return this.context
    const context = new AudioContext({ latencyHint: 'interactive' })
    // When a touch and the whole band meet, nothing breaks.
    const limit = new DynamicsCompressorNode(context, { threshold: -5, ratio: 12, attack: 0.002, release: 0.15, knee: 3 })
    limit.connect(context.destination)
    this.music = new GainNode(context, { gain: 0.55 })
    this.touches = new GainNode(context, { gain: 0.9 })
    this.music.connect(limit)
    this.touches.connect(limit)
    return (this.context = context)
  }

  private async follow() {
    const band = this.wanted
    if (this.playing?.band === band) return
    const still = () => this.on && band === this.wanted && this.playing?.band !== band
    try {
      const tape = await download(band)
      if (!still()) return
      const reel = new Reel(this.context!, this.music, band, tape)
      const last = this.playing
      this.playing = reel
      const began = await reel.start(this.began)
      if (began !== undefined) this.began = began
      // The last band goes on until the new one sounds.
      last?.stop(0.7)
    } catch (error) {
      console.error(error)
    }
  }
}
