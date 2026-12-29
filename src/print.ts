import * as THREE from 'three'

const WAVES = 3

/** The last pass: ink on the outlines, halftone in the shadows and paper grain, like a cheap magazine. */
export class Print {
  private readonly target: THREE.WebGLRenderTarget
  private readonly material: THREE.ShaderMaterial
  private readonly scene = new THREE.Scene()
  private readonly camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)

  constructor(private readonly renderer: THREE.WebGLRenderer, samples: number) {
    // Light over white needs a float; without alpha, it fits in the space of a common colour.
    const small = renderer.extensions.has('EXT_color_buffer_float')
    this.target = new THREE.WebGLRenderTarget(1, 1, small ? { type: THREE.UnsignedInt101111Type, format: THREE.RGBFormat, samples } : { type: THREE.HalfFloatType, samples })
    this.target.depthTexture = new THREE.DepthTexture(1, 1)
    this.material = new THREE.ShaderMaterial({
      depthTest: false,
      depthWrite: false,
      uniforms: {
        frame: { value: this.target.texture },
        depth: { value: this.target.depthTexture },
        size: { value: new THREE.Vector2(1, 1) },
        range: { value: new THREE.Vector2(0.1, 20) },
        dot: { value: 4 },
        ink: { value: 1 },
        cut: { value: 0 },
        veil: { value: new THREE.Color() },
        rippled: { value: false },
        waves: { value: Array.from({ length: WAVES }, () => new THREE.Vector4(0, 0, 9, 1)) },
      },
      vertexShader: 'varying vec2 at; void main() { at = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: /* glsl */ `
        uniform sampler2D frame, depth;
        uniform vec2 size, range;
        uniform float dot, ink, cut;
        uniform vec3 veil;
        uniform bool rippled;
        uniform vec4 waves[${WAVES}];
        varying vec2 at;

        float far(vec2 p) {
          vec2 edge = 0.5 / size;
          float z = texture2D(depth, clamp(p, edge, 1.0 - edge)).x * 2.0 - 1.0;
          return 2.0 * range.x * range.y / (range.y + range.x - z * (range.y - range.x));
        }
        float noise(vec2 p) { return fract(sin(dot2(p)) * 43758.5453); }
        `.replace('dot2(p)', 'p.x * 12.9898 + p.y * 78.233') + /* glsl */ `

        void main() {
          vec2 px = ink / size;
          vec3 colour = texture2D(frame, at).rgb;
          // Too much light fades to the full colour, never to another one.
          colour /= max(1.0, max(max(colour.r, colour.g), colour.b));

          // Ink where the depth breaks: the second difference ignores slanted planes.
          float here = far(at);
          float across = far(at + vec2(px.x, 0.0)) + far(at - vec2(px.x, 0.0)) - 2.0 * here;
          float along = far(at + vec2(0.0, px.y)) + far(at - vec2(0.0, px.y)) - 2.0 * here;
          float edge = smoothstep(0.012, 0.035, max(across, along) / here);

          vec3 shown = pow(max(colour, 0.0), vec3(1.0 / 2.2));
          float light = max(max(shown.r, shown.g), shown.b);

          // Halftone: dots at 45 degrees that grow as the light falls.
          vec2 cell = mat2(0.7071, -0.7071, 0.7071, 0.7071) * (at * size) / dot;
          float reach = length(fract(cell) - 0.5);
          float shade = 1.0 - smoothstep(0.10, 0.52, light);
          float printed = 1.0 - smoothstep(shade * 0.62 - 0.10, shade * 0.62 + 0.10, reach);
          shown *= 1.0 - 0.42 * printed * step(0.02, shade);

          shown = mix(shown, vec3(0.045, 0.040, 0.034), edge * 0.92);
          shown *= 1.0 + (noise(floor(at * size / max(1.0, ink)) + 0.5) - 0.5) * 0.075;
          vec2 off = (at - 0.5) * vec2(1.0, 0.9);
          shown *= 1.0 - dot3(off) * 1.05;

          // A touch: rings of dots that open from the finger.
          if (rippled) {
          vec2 small = mat2(0.7071, -0.7071, 0.7071, 0.7071) * (at * size) / (dot * 3.2);
          float grid = length(fract(small) - 0.5);
          for (int i = 0; i < ${WAVES}; i++) {
            float age = waves[i].z;
            if (age > 0.6) continue;
            float away = length((at - waves[i].xy) * vec2(size.x / size.y, 1.0)) / waves[i].w;
            float front = 0.42 * (1.0 - exp(-age * 5.0));
            float band = smoothstep(0.075, 0.0, abs(away - front)) * (1.0 - age / 0.6);
            shown = mix(shown, vec3(0.945, 0.765, 0.176), 1.0 - smoothstep(band * 0.72 - 0.08, band * 0.72 + 0.001, grid));
          }
          }

          // A cut: the dots of the print grow until they cover the picture, from the bottom up.
          vec2 big = mat2(0.7071, -0.7071, 0.7071, 0.7071) * (at * size) / (dot * 9.0);
          float spread = clamp(cut * 1.7 - at.y * 0.7, 0.0, 1.0) * 0.78;
          float covered = 1.0 - smoothstep(spread - 0.03, spread + 0.001, length(fract(big) - 0.5));
          shown = mix(shown, veil, spread > 0.0 ? covered : 0.0);
          gl_FragColor = vec4(shown, 1.0);
        }`.replace('dot3(off)', '(off.x * off.x + off.y * off.y)'),
    })
    this.scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.material))
  }

  resize(width: number, height: number) {
    this.target.setSize(width, height)
  }

  /** A ring of dots from a place of the picture, from 0 to 1 in each direction. */
  wave(x: number, y: number, size = 1) {
    const waves = this.material.uniforms.waves.value as THREE.Vector4[]
    waves.reduce((old, each) => (each.z > old.z ? each : old)).set(x, y, 0, size)
  }

  step(gap: number) {
    const { waves, rippled } = this.material.uniforms
    for (const wave of waves.value as THREE.Vector4[]) wave.z = Math.min(9, wave.z + gap)
    rippled.value = (waves.value as THREE.Vector4[]).some((wave) => wave.z < 0.6)
  }

  /** Fills the canvas. `cut` goes from 0, the picture, to 1, the plain colour of `veil`. */
  render(scene: THREE.Scene, camera: THREE.PerspectiveCamera, ratio: number, cut: number, veil: string) {
    this.material.uniforms.cut.value = cut
    this.material.uniforms.veil.value.setStyle(veil, THREE.LinearSRGBColorSpace)
    const { size, range, dot, ink } = this.material.uniforms
    size.value.set(this.target.width, this.target.height)
    range.value.set(camera.near, camera.far)
    dot.value = 3.6 * ratio
    ink.value = Math.max(1, 1.15 * ratio)
    this.renderer.setRenderTarget(this.target)
    this.renderer.render(scene, camera)
    this.renderer.setRenderTarget(null)
    this.renderer.render(this.scene, this.camera)
  }
}
