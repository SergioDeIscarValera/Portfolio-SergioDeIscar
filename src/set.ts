import * as THREE from 'three'
import type { Hit } from './effects'
import type { Noise } from './sound'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'

/** Places are written as in Blender: X right, Y away from the camera, Z up. */
export type Place = [x: number, y: number, z: number]

export interface View {
  from: Place
  look: Place
  /** Vertical field of view, in degrees. */
  lens: number
}

/** A camera set-up, and what changes on an upright phone. */
export interface Shot extends View {
  tall?: Partial<View>
  /** Where the camera goes when the visitor leaves. Without it, it moves forward. */
  out?: View
  /** How far it moves forward, in metres. */
  push?: number
  /** How much the visitor can look around: to the sides, and the shift of the camera in metres. */
  reach?: [turn: number, shift: number]
}

/** What the visitor feels when something is touched. */
export interface Feel extends Partial<Omit<Hit, 'word'>> {
  /** What a comic would write over it, in English and in Spanish. */
  word?: [en: string, es: string]
  noise?: Noise
  /** Semitones over the recording. */
  steps?: number
  loud?: number
  /** How much the camera shakes. */
  kick?: number
}

export interface Moment {
  shot: string
  time: number
  gap: number
  /** Where the visitor looks, from -1 to 1. */
  eye: THREE.Vector2
  /** How far the car went, in signs. */
  leg: number
  /** From -1 to 1: somebody breathes, or nods if the band is playing. */
  breath: number
  /** Beats since the tune began, while it sounds. */
  beat?: number
}

export const place = ([x, y, z]: Place) => new THREE.Vector3(x, z, -y)
export const smooth = (x: number, from = 0, to = 1) => THREE.MathUtils.smoothstep(x, from, to)

/** Three hard steps of light, as in a two-ink print. */
const ramp = new THREE.DataTexture(new Uint8Array([70, 165, 255]), 3, 1, THREE.RedFormat)
ramp.minFilter = ramp.magFilter = THREE.NearestFilter
ramp.needsUpdate = true

const LIT = new Set(['sky', 'lamp', 'neon'])
// The colours travel in the geometry, so every scene shares these and each thing is drawn once.
const PRINTED = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: ramp })
const SHINING = new THREE.MeshBasicMaterial({ vertexColors: true })
const GLOWING = new THREE.MeshBasicMaterial({ color: new THREE.Color('#ffd65a').multiplyScalar(1.5) })

/** The solids of one node that share an ink, as one. */
function joined(solids: THREE.Mesh[]) {
  return mergeGeometries(solids.map(({ geometry, material }) => {
    const { r, g, b } = (material as THREE.MeshStandardMaterial).color
    const colours = new Uint16Array(geometry.attributes.position.count * 4)
    for (let i = 0; i < colours.length; i += 4) colours.set([r * 65535, g * 65535, b * 65535, 65535], i)
    return geometry.setAttribute('color', new THREE.BufferAttribute(colours, 4, true))
  }))
}

/** The ring over what can be touched. */
let ring: THREE.Texture | undefined
const ringPicture = () => ring ??= drawing(96, 96, (pen) => {
  for (const [width, colour] of [[20, '#0c0b09'], [10, '#f1c32d']] as const) {
    pen.lineWidth = width
    pen.strokeStyle = colour
    pen.beginPath()
    pen.arc(48, 48, 34, 0, 7)
    pen.stroke()
  }
  pen.fillStyle = '#c2152f'
  pen.beginPath()
  pen.arc(48, 48, 13, 0, 7)
  pen.fill()
})

export function drawing(width: number, height: number, draw?: (pen: CanvasRenderingContext2D) => void) {
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  draw?.(canvas.getContext('2d')!)
  const texture = new THREE.CanvasTexture(canvas)
  texture.colorSpace = THREE.SRGBColorSpace
  texture.anisotropy = 4
  return texture
}

/** One scene of the film: its model, its lights, its cameras and what happens in it. */
export abstract class FilmSet {
  readonly scene = new THREE.Scene()
  abstract readonly shots: Record<string, Shot>
  protected abstract readonly model: string
  private readonly nodes = new Map<string, THREE.Object3D>()
  private readonly homes = new Map<string, { at: THREE.Vector3; turn: THREE.Euler }>()

  /** Whoever shows the scene answers to what is touched in it. */
  feel: (feel: Feel) => void = () => {}
  /** What the pointer is on. */
  over?: string
  /** What answers to a touch, by the name of its node. */
  protected hot: Record<string, () => void> = {}
  /** Something moves too fast to be drawn at half the pace. */
  get lively() {
    return false
  }
  private readonly rings: { name: () => string; sprite: THREE.Sprite; shown: () => THREE.Vector3 | undefined }[] = []

  /** The name of what is touched: the ring that is close, or what the ray meets first, if it answers. */
  pick(ray: THREE.Raycaster, at: THREE.Vector2, camera: THREE.PerspectiveCamera, reach: THREE.Vector2) {
    for (const { name, sprite } of this.rings) {
      if (!sprite.visible) continue
      const seen = sprite.position.clone().project(camera)
      if (Math.hypot((seen.x - at.x) / reach.x, (seen.y - at.y) / reach.y) < 1) return name()
    }
    const hit = ray.intersectObject(this.scene, true).find(({ object }) => !(object instanceof THREE.Sprite) && object.visible)
    if (hit?.batchId !== undefined) return hit.object.userData.names[hit.batchId] as string
    let node = hit?.object ?? null
    while (node && !(node.name in this.hot)) node = node.parent
    return node?.name
  }

  touch(name: string) {
    this.hot[name]()
  }

  /** Puts a ring for a node where `shown` says, and none when it says nothing. */
  protected mark(name: string | (() => string), shown: () => THREE.Vector3 | undefined) {
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: ringPicture(), sizeAttenuation: false, depthTest: false, transparent: true }))
    sprite.renderOrder = 9
    this.rings.push({ name: typeof name === 'string' ? () => name : name, sprite, shown })
    this.scene.add(sprite)
  }

  pulse(time: number, lens: number, upright: boolean, beat?: number) {
    const swell = beat === undefined ? Math.sin(time * 4) : 2 * Math.exp(-((beat / 2) % 1) * 4) - 0.5
    for (const { name, sprite, shown } of this.rings) {
      const at = shown()
      sprite.visible = at !== undefined
      if (at) sprite.position.copy(at)
      const size = Math.tan((lens * Math.PI) / 360) * (upright ? 0.075 : 0.085)
      sprite.scale.setScalar(size * (1 + 0.16 * swell) * (this.over && name() === this.over ? 1.45 : 1))
    }
  }

  /** The place of a node in the scene, moved by an offset written as in Blender. */
  protected spotOf(name: string, offset: Place = [0, 0, 0]) {
    // The buttons of the page work before the model comes, and without it.
    if (!this.nodes.size) return new THREE.Vector3()
    return this.node(name).getWorldPosition(new THREE.Vector3()).add(place(offset))
  }

  /** Lights and props that are not in the model. */
  protected abstract dress(): void
  abstract play(moment: Moment): void
  /** The scene is no longer on the screen: what it can draw again is not kept. */
  leave() {
    this.scene.traverse((node) => {
      if (!(node instanceof THREE.SpotLight)) return
      node.shadow.dispose()
      node.shadow.map = null
    })
  }

  async load() {
    const { scene, parser } = await new GLTFLoader().loadAsync(`./models/${this.model}.glb`)
    const nodes: THREE.Object3D[] = []
    scene.traverse((node) => {
      // The solids of a node hang from it, one for each colour.
      if (node !== scene && parser.associations.get(node)?.nodes === undefined) return
      nodes.push(node)
      node.rotation.reorder('YXZ')
      if (node.name) {
        this.nodes.set(node.name, node)
        this.homes.set(node.name, { at: node.position.clone(), turn: node.rotation.clone() })
      }
    })
    for (const node of nodes) this.dye(node, node.children.filter((child): child is THREE.Mesh => child instanceof THREE.Mesh && !nodes.includes(child)))
    this.scene.add(scene)
    this.dress()
  }

  /** Gives a node its inks, with as few solids as it can have. */
  private dye(node: THREE.Object3D, solids: THREE.Mesh[]) {
    const own = node instanceof THREE.Mesh ? [node] : solids
    const kinds = new Map<THREE.Material, THREE.Mesh[]>()
    for (const solid of own) {
      const { name } = solid.material as THREE.Material
      const ink = name === 'glow' ? GLOWING : LIT.has(name) ? SHINING : PRINTED
      kinds.set(ink, [...(kinds.get(ink) ?? []), solid])
    }
    for (const [ink, same] of kinds) {
      const [first, ...others] = same
      first.geometry = joined(same)
      first.material = ink
      first.castShadow = ink !== SHINING
      first.receiveShadow = true
      for (const other of others) other.removeFromParent()
    }
  }

  protected node(name: string) {
    const found = this.nodes.get(name)
    if (!found) throw new Error(`The set "${this.model}" has no "${name}"`)
    return found
  }

  /** Turns and moves a node away from where it was modelled. */
  protected pose(name: string, tilt = 0, turn = 0, roll = 0, rise = 0) {
    const home = this.homes.get(name)!
    const node = this.node(name)
    node.rotation.set(home.turn.x + tilt, home.turn.y + turn, home.turn.z + roll)
    node.position.copy(home.at)
    node.position.y += rise
  }

  protected sky(sky: string, ground: string, power: number) {
    this.scene.add(new THREE.HemisphereLight(sky, ground, power))
  }

  protected spot(color: string, power: number, at: Place, to: Place, wide = 0.9, reach = 14) {
    const light = new THREE.SpotLight(color, power, reach, wide, 0.6, 1.4)
    light.position.copy(place(at))
    light.target.position.copy(place(to))
    light.castShadow = true
    light.shadow.mapSize.set(1024, 1024)
    light.shadow.bias = -0.0006
    light.shadow.normalBias = 0.045
    light.shadow.radius = 1.5
    this.scene.add(light, light.target)
    return light
  }

  protected bulb(color: string, power: number, at: Place, reach = 6) {
    const light = new THREE.PointLight(color, power, reach, 1.5)
    light.position.copy(place(at))
    this.scene.add(light)
    return light
  }

  /** Lettering or a picture that belongs to a prop. */
  protected plate(texture: THREE.Texture, width: number, height: number, at: Place, parent: THREE.Object3D = this.scene, lit = false) {
    const look = { map: texture, transparent: true, alphaTest: 0.4 }
    const material = lit ? new THREE.MeshBasicMaterial(look) : new THREE.MeshToonMaterial({ ...look, gradientMap: ramp })
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(width, height), material)
    mesh.position.copy(place(at))
    parent.add(mesh)
    return mesh
  }
}
