/** The document is written in English; each text carries its Spanish in `data-es`. */
export type Language = 'en' | 'es'

let language: Language = 'en'

const PLACES = [
  { spanish: 'es', english: 'en', write: (node: Element, text: string) => { node.textContent = text }, read: (node: Element) => node.textContent },
  ...['alt', 'label'].map((name) => {
    const attribute = name === 'label' ? 'aria-label' : name
    return {
      spanish: `es-${name}`, english: `en-${name}`,
      write: (node: Element, text: string) => node.setAttribute(attribute, text),
      read: (node: Element) => node.getAttribute(attribute),
    }
  }),
]

export function speak(wanted: Language) {
  language = wanted
  document.documentElement.lang = wanted
  for (const { spanish, english, write, read } of PLACES) {
    for (const node of document.querySelectorAll(`[data-${spanish}]`)) {
      if (!node.hasAttribute(`data-${english}`)) node.setAttribute(`data-${english}`, read(node) ?? '')
      write(node, node.getAttribute(`data-${wanted === 'es' ? spanish : english}`)!)
    }
  }
  for (const button of document.querySelectorAll<HTMLElement>('[data-language]')) {
    button.setAttribute('aria-pressed', String(button.dataset.language === wanted))
  }
}

/** Gives a node a text in both languages, and shows the one in use. */
export function say<T extends HTMLElement>(node: T, en: string, es: string): T {
  node.dataset.en = en
  node.dataset.es = es
  node.textContent = language === 'es' ? es : en
  return node
}

export function firstLanguage(): Language {
  try {
    const kept = localStorage.getItem('language')
    if (kept === 'en' || kept === 'es') return kept
  } catch {
    // Private windows may refuse storage; the choice then lasts one visit.
  }
  return navigator.language.startsWith('es') ? 'es' : 'en'
}

export function keepLanguage(wanted: Language) {
  try {
    localStorage.setItem('language', wanted)
  } catch {
    // Same as above.
  }
}
