import * as THREE from 'three'
import { drawing } from './set'

/** What a touch gives back. */
export interface Hit {
  at: THREE.Vector3
  /** What a comic would write over it. */
  word?: string
  colour?: string
  /** How many pieces fly. */
  pieces?: number
  /** How large, one for a thing that fits in a hand. */
  size?: number
}

const INK = '#0c0b09'
const LIFE = 0.95
const PIECES = 26
const FALL = 5.5

/** A star with its word, printed out of register as in a cheap comic. */
function star(word: string, colour: string) {
  return drawing(512, 384, (pen) => {
    const spikes = 15
    const shape = (grow: number, dx = 0, dy = 0) => {
      pen.beginPath()
      for (let k = 0; k < spikes * 2; k++) {
        const angle = (k / spikes) * Math.PI
        const reach = (k % 2 ? 0.68 : 0.9 + 0.1 * Math.sin(k * 2.7)) * grow
        pen.lineTo(256 + dx + Math.cos(angle) * 226 * reach, 192 + dy + Math.sin(angle) * 166 * reach)
      }
      pen.closePath()
      pen.fill()
    }
    pen.fillStyle = INK
    shape(1.08)
    pen.fillStyle = colour === '#c2152f' ? '#f1c32d' : '#c2152f'
    shape(0.98, 9, 9)
    pen.fillStyle = colour
    shape(0.94)
    pen.font = '100px Slab'
    const size = Math.min(104, (100 * 300) / pen.measureText(word).width)
    pen.font = `${size}px Slab`
    pen.textAlign = 'center'
    pen.textBaseline = 'middle'
    pen.translate(256, 196)
    pen.rotate(-0.1)
    pen.lineWidth = 14
    pen.lineJoin = 'round'
    pen.strokeStyle = INK
    pen.strokeText(word, 0, 0)
    pen.fillStyle = colour === '#efe7d6' ? '#f1c32d' : '#efe7d6'
    pen.fillText(word, 0, 0)
  })
}

/** The stars and the pieces that fly when something is touched. They live in the scene for less than a second. */
export class Effects {
  private readonly stars = new Map<string, THREE.Texture>()
  private readonly live: { age: number; hit: Hit; sprite?: THREE.Sprite; dust?: THREE.InstancedMesh; flight: { from: THREE.Vector3; way: THREE.Vector3; spin: THREE.Vector3; size: number }[] }[] = []
  private readonly shape = new THREE.TetrahedronGeometry(1)
  private readonly slot = new THREE.Object3D()
  private readonly inks = new Map<string, THREE.MeshBasicMaterial>()
  /** Something is in the air. */
  get busy() {
    return this.live.length > 0
  }

  /** One of each, to have its program ready before the first touch. */
  sample() {
    return new THREE.InstancedMesh(this.shape, this.ink('#f1c32d'), 1)
  }

  private ink(colour: string) {
    let found = this.inks.get(colour)
    if (!found) this.inks.set(colour, found = new THREE.MeshBasicMaterial({ color: colour }))
    return found
  }

  hit(scene: THREE.Scene, hit: Hit, camera: THREE.PerspectiveCamera) {
    const { at, word, colour = '#f1c32d', pieces = 12, size = 1 } = hit
    const flight = []
    let sprite: THREE.Sprite | undefined
    let dust: THREE.InstancedMesh | undefined
    if (word) {
      const key = word + colour
      if (!this.stars.has(key)) this.stars.set(key, star(word, colour))
      sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.stars.get(key), transparent: true, depthTest: false, sizeAttenuation: false }))
      sprite.renderOrder = 12
      sprite.raycast = () => {}
      sprite.scale.setScalar(0)
      scene.add(sprite)
    }
    if (pieces) {
      const reach = at.distanceTo(camera.position) * Math.tan((camera.fov * Math.PI) / 360)
      dust = new THREE.InstancedMesh(this.shape, this.ink(colour), Math.min(PIECES, pieces))
      dust.frustumCulled = false
      dust.raycast = () => {}
      scene.add(dust)
      const back = camera.position.clone().sub(at).normalize()
      for (let k = 0; k < dust.count; k++) {
        const angle = Math.random() * Math.PI * 2
        const way = new THREE.Vector3(Math.cos(angle), Math.sin(angle) * 0.8 + 0.7, 0).applyQuaternion(camera.quaternion).addScaledVector(back, Math.random() * 0.8)
        flight.push({ from: at.clone(), way: way.multiplyScalar(reach * size * (0.7 + Math.random() * 1.3)), spin: new THREE.Vector3(Math.random() * 14, Math.random() * 14, 0), size: reach * size * (0.014 + Math.random() * 0.022) })
      }
    }
    this.live.push({ age: 0, hit, sprite, dust, flight })
  }

  step(gap: number, camera: THREE.PerspectiveCamera) {
    const lens = Math.tan((camera.fov * Math.PI) / 360)
    const narrow = Math.min(1, camera.aspect / 1.1)
    for (const each of [...this.live]) {
      each.age += gap
      const { age, hit, sprite, dust, flight } = each
      if (age > LIFE) {
        this.live.splice(this.live.indexOf(each), 1)
        sprite?.removeFromParent()
        sprite?.material.dispose()
        dust?.removeFromParent()
        dust?.dispose()
        continue
      }
      if (sprite) {
        // It jumps over its size, stays to be read and leaves in a blink.
        const grown = age < 0.09 ? (age / 0.09) * 1.22 : 1 + 0.22 * Math.exp(-(age - 0.09) * 16)
        const size = lens * 0.52 * narrow * Math.sqrt(hit.size ?? 1) * grown * (age > 0.72 ? Math.max(0, 1 - (age - 0.72) / 0.14) : 1)
        sprite.scale.set(size, size * 0.75, 1)
        sprite.position.copy(hit.at).add(new THREE.Vector3(0, 0.34 * lens * hit.at.distanceTo(camera.position) * narrow, 0).applyQuaternion(camera.quaternion))
        // Whole on the screen, wherever the thing is.
        const seen = sprite.position.project(camera)
        seen.set(THREE.MathUtils.clamp(seen.x, -0.8, 0.8), THREE.MathUtils.clamp(seen.y, -0.7, 0.66), seen.z).unproject(camera)
        sprite.material.rotation = 0.12 * Math.exp(-age * 9) * Math.sin(age * 40)
      }
      if (dust) {
        flight.forEach(({ from, way, spin, size }, k) => {
          this.slot.position.copy(from).addScaledVector(way, (1 - Math.exp(-age * 5)) * 0.62)
          this.slot.position.y -= FALL * way.length() * age * age * 0.28
          this.slot.rotation.set(spin.x * age, spin.y * age, 0)
          this.slot.scale.setScalar(size * (1 - (age / LIFE) ** 3))
          this.slot.updateMatrix()
          dust.setMatrixAt(k, this.slot.matrix)
        })
        dust.instanceMatrix.needsUpdate = true
      }
    }
  }
}
