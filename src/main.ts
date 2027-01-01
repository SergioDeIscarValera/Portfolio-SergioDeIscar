import './style.css'
import { Director, type Stop } from './director'
import { Sound, type Band } from './sound'
import { Apartment, Balcony, Car, Diner, Kitchen, Shop, Speech, Trunk, type Tool } from './sets'
import type { FilmSet } from './set'
import { firstLanguage, keepLanguage, percent, say, speak, type Language } from './words'

const get = <T extends HTMLElement>(query: string) => document.querySelector<T>(query)!
const all = <T extends HTMLElement>(query: string) => [...document.querySelectorAll<T>(query)]

speak(firstLanguage())
for (const button of all<HTMLButtonElement>('[data-language]')) {
  button.addEventListener('click', () => {
    speak(button.dataset.language as Language)
    keepLanguage(button.dataset.language as Language)
  })
}

// The sheets: what is said only to those who ask.
for (const button of all('[data-sheet]')) {
  button.addEventListener('click', () => get<HTMLDialogElement>(`#sheet-${button.dataset.sheet}`).showModal())
}
for (const sheet of all<HTMLDialogElement>('dialog')) {
  sheet.addEventListener('click', (event) => {
    if (event.target === sheet || (event.target as Element).closest('nav a')) sheet.close()
  })
}

/** The tools of the shop, in the order of its shelves. */
async function tools(): Promise<Tool[]> {
  const icons = new DOMParser().parseFromString(await (await fetch('./stack.svg')).text(), 'image/svg+xml')
  return all('[data-tool]').map((item) => {
    const path = icons.getElementById(item.dataset.tool!)!.querySelector('path')!
    return { name: item.textContent!, path: path.getAttribute('d')!, colour: path.getAttribute('fill')! }
  })
}

const apartment = new Apartment()
const kitchen = new Kitchen()
const balcony = new Balcony()
const diner = new Diner()
const speech = new Speech()
const shop = new Shop(tools)
const car = new Car(['ringr', 'autonomea', 'ahyres', 'seshatai', 'racks-academy', 'ies-luis-vives'].map((name) => `./signs/${name}`))

// One tune, and a band for each scene. Nothing sounds until something is touched.
const sound = new Sound()
sound.changed = (on) => {
  for (const button of all('#play, #sound')) button.setAttribute('aria-pressed', String(on))
  if (on) say(get('#play'), 'Stop it', 'Parar')
  else say(get('#play'), 'Play it', 'Que suene')
}
diner.toggle = () => {
  sound.turn(!sound.on)
  return sound.on
}
get('#play').addEventListener('click', () => diner.strike())
get('#sound').addEventListener('click', () => sound.turn(!sound.on))
/** The first touch brings the band, unless this visitor silenced it before. */
const welcome = () => { if (!sound.refused) sound.turn(true) }
for (const button of all('#enter, .words button:not(#play)')) button.addEventListener('click', welcome)
const bands = all('[data-band]')
const onStage = (band: Band) => {
  sound.band(band)
  for (const button of bands) button.setAttribute('aria-pressed', String(button.dataset.band === band))
}
for (const button of bands) {
  button.addEventListener('click', () => {
    onStage(button.dataset.band as Band)
    sound.turn(true)
  })
}
// The page itself clicks too. What a scene answers by itself is left to the scene.
document.addEventListener('click', (event) => {
  const pressed = (event.target as Element).closest('button, a')
  if (!pressed || pressed.matches('#play, #sound, #reload, #question, [data-who], [data-band]')) return
  sound.play(pressed.id === 'allow' ? 'yes' : pressed.id === 'deny' ? 'no' : pressed.matches('[data-sheet]') ? 'sheet' : 'press')
})

// The kitchen: he cleans what he is told, and asks before what cannot be undone.
const ask = get('#ask')
const hint = get('#projects .hint')
kitchen.ask = () => { ask.hidden = false }
kitchen.tidied = (pieces) => {
  if (pieces === 0) say(hint, 'Touch what is out of place', 'Toque lo que está fuera de sitio')
  else if (pieces < Kitchen.pieces) say(hint, `${pieces} of ${Kitchen.pieces}`, `${pieces} de ${Kitchen.pieces}`)
  else say(hint, 'Clean. Checked.', 'Limpio. Comprobado.')
}
get('#allow').addEventListener('click', () => {
  ask.hidden = true
  kitchen.allowed = true
  for (let k = 0; k < Kitchen.pieces; k++) setTimeout(() => kitchen.clean(k), k * 90)
})
get('#deny').addEventListener('click', () => {
  ask.hidden = true
  say(hint, 'Understood. The stains stay.', 'Entendido. Las manchas se quedan.')
})

get('#reload').addEventListener('click', () => speech.game.reload())

// Juan: the page writes down what he is asked and what he says.
const SPOKEN = [['Yes', 'Sí'], ['No', 'No'], ['The text does not say', 'El texto no lo dice']]
const said = get('#said')
balcony.told = ({ ask: [en, es], shares }, answer) => {
  if (answer === undefined) return say(said, en, es)
  const best = shares.map((each) => each.indexOf(Math.max(...each)))
  return say(said, `${en} ${SPOKEN[best[0]][0]}, ${percent(shares[0][best[0]], 0)}.`, `${es} ${SPOKEN[best[1]][1]}, ${percent(shares[1][best[1]], 1)}.`)
}
get('#question').addEventListener('click', () => balcony.ask())

const tool = get('#tool')
shop.named = (taken) => {
  if (taken) say(tool, taken.name, taken.name)
  else say(tool, 'Forty tools. Take one.', 'Cuarenta herramientas. Coja una.')
}

const REPO = 'https://github.com/SergioDeIscarValera/'
const TABLE: Record<string, { name: string; en: string; es: string; open?: string; code?: string }> = {
  bigpig: { name: 'BigPig', en: 'A farm to run. Unity.', es: 'Una granja que dirigir. Unity.' },
  pomo: { name: 'PomoFlutter', en: 'Tasks by pomodoros. Flutter.', es: 'Tareas por pomodoros. Flutter.', open: 'https://pomo-flutter.web.app/', code: 'PomoFlutter' },
  clima: { name: 'ClimaFlutter', en: 'The weather of every town in Spain. Flutter.', es: 'El tiempo de cada municipio de España. Flutter.', open: 'https://clima-flutter-db.firebaseapp.com/', code: 'ClimaFlutter' },
  poke: { name: 'PokeFlutter', en: 'A PokéAPI index, with shared teams. Flutter.', es: 'Un índice de PokéAPI, con equipos compartidos. Flutter.', code: 'PokeFlutter' },
}
const guests = all('[data-who]')

const scene = (set: FilmSet, shot: string, band: Band, leg = 0) => ({ set, shot, band, leg })
const stops: Stop[] = [
  scene(apartment, 'case', 'house'), scene(kitchen, 'main', 'bossa'), scene(balcony, 'main', 'western'), scene(diner, 'main', 'twist'), scene(speech, 'main', 'chip'),
  ...Array.from({ length: 6 }, (_, leg) => scene(car, 'main', 'drive', leg)),
  scene(shop, 'main', 'pawn'), scene(new Trunk(), 'main', 'sky'), scene(apartment, 'all', 'aloha'), scene(apartment, 'inside', 'gold'),
].map((stop, i) => ({ ...stop, section: all('.stop')[i] }))
const table = stops[stops.length - 2]

const turnTo = (who: string) => {
  const same = table.shot === who
  table.shot = same ? 'all' : who
  for (const guest of guests) guest.setAttribute('aria-pressed', String(!same && guest.dataset.who === who))
  const where = get('#where')
  where.replaceChildren()
  if (same) {
    sound.play('back')
    say(get('#who'), 'Early projects', 'Primeros proyectos')
    say(get('#what'), 'Four of them were having breakfast.', 'Cuatro estaban desayunando.')
    return
  }
  apartment.greet(who)
  const { name, en, es, open, code } = TABLE[who]
  say(get('#who'), name, name)
  say(get('#what'), en, es)
  const link = (href: string, english: string, spanish: string) => {
    const made = say(document.createElement('a'), english, spanish)
    made.href = href
    made.className = 'button'
    where.append(made)
  }
  if (open) link(open, 'Open', 'Abrir')
  if (code) link(REPO + code, 'Code', 'Código')
}
apartment.chosen = turnTo
for (const guest of guests) guest.addEventListener('click', () => turnTo(guest.dataset.who!))

// Without WebGL the stills stay behind the words, and every link works the same.
try {
  // The props carry lettering, and a canvas does not wait for its font.
  await Promise.all([document.fonts.load('64px Slab', 'BIG'), document.fonts.load('16px Mono', '0')])
  const director = new Director(get<HTMLCanvasElement>('#stage'), stops)
  director.beat = () => sound.beat
  director.touched = (found) => { if (found) welcome() }
  director.heard = ({ noise, steps, loud }) => { if (noise) sound.play(noise, steps, loud) }
  director.cut = (stop, last) => {
    onStage(stop.band)
    if (last && (last.set !== stop.set || last.shot !== stop.shot)) sound.play('cut', 0, 0.5)
  }
  if (!sound.refused) setTimeout(() => sound.warm(), 4000)
} catch (error) {
  console.error(error)
  document.body.classList.add('plain')
}
