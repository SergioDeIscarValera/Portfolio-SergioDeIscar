/**
 * Films the animated cards of the career for the signs of the road: node tools/signs.mjs public/signs tools/cards/*.svg
 *
 * Browsers do not agree on how an animated SVG moves inside a texture, and some leave it on its first,
 * half empty frame. A silent video loops the same in all of them. Each loop begins at its fullest
 * moment, and that frame is kept as a still for who cannot play it.
 */
import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { basename, join } from 'node:path'
import { chromium } from 'playwright'

const FPS = 24
const PAGES = 4
const [outdir, ...cards] = process.argv.slice(2)
const lcm = (a, b) => { let [x, y] = [a, b]; while (y) [x, y] = [y, x % y]; return (a * b) / x }

/** Runs in the page: the first moment when every entrance is over, and the periods of what never ends. */
const measure = () => document.getAnimations().map((each) => {
  each.pause()
  const { delay, duration, iterations, direction } = each.effect.getTiming()
  const endless = iterations === Infinity
  return { settled: Math.max(0, delay + (endless ? 0 : duration * iterations)), period: endless ? duration * (direction.startsWith('alternate') ? 2 : 1) : 1 }
})
const seek = (time) => { for (const each of document.getAnimations()) each.currentTime = time }

async function film(browser, card) {
  const name = basename(card, '.svg')
  const folder = mkdtempSync(join(tmpdir(), 'sign-'))
  const file = (i) => join(folder, `${String(i).padStart(4, '0')}.png`)
  const pages = await Promise.all(Array.from({ length: PAGES }, async () => {
    const page = await browser.newPage({ viewport: { width: 640, height: 420 }, deviceScaleFactor: 1.2 })
    await page.setContent(`<style>body{margin:0;background:#0c0b09}svg{display:block}</style>${readFileSync(card, 'utf8')}`)
    await page.evaluate(() => document.fonts.ready)
    return page
  }))
  const parts = await Promise.all(pages.map((page) => page.evaluate(measure)))
  const start = Math.ceil(Math.max(...parts[0].map((part) => part.settled)))
  const length = parts[0].reduce((all, part) => lcm(all, Math.round(part.period)), 1)
  const count = Math.round((length / 1000) * FPS)
  const sizes = []
  await Promise.all(pages.map(async (page, k) => {
    for (let i = k; i < count; i += PAGES) {
      await page.evaluate(seek, start + (i * 1000) / FPS)
      sizes[i] = (await page.screenshot({ path: file(i) })).length
    }
    await page.close()
  }))
  // The picture that says the most is the one that takes the most to write.
  const full = sizes.indexOf(Math.max(...sizes))
  const loop = [...Array(count).keys()].map((i) => `file '${file((i + full) % count)}'\nduration ${1 / FPS}`).join('\n')
  const list = join(folder, 'list')
  writeFileSync(list, loop)
  const ffmpeg = (args) => execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...args])
  ffmpeg(['-f', 'concat', '-safe', '0', '-i', list, '-r', String(FPS), '-c:v', 'libx264', '-preset', 'veryslow', '-tune', 'animation', '-crf', '22',
    // A player keeps in memory every picture that another may need: here, one.
    '-refs', '1', '-bf', '0', '-g', '48',
    '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-movflags', '+faststart', '-an', join(outdir, `${name}.mp4`)])
  ffmpeg(['-i', file(full), '-c:v', 'libwebp', '-quality', '82', join(outdir, `${name}.webp`)])
  rmSync(folder, { recursive: true })
  console.log(`${name}: ${count} frames, ${length / 1000} s, starts at ${((full * 1000) / FPS / 1000).toFixed(2)} s`)
}

const browser = await chromium.launch()
await Promise.all(cards.map((card) => film(browser, card)))
await browser.close()
