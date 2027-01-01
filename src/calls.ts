import type { Words } from './words'

/** In the order YES, NO, ?: how sure he is of each one, in percent. */
export type Shares = readonly [yes: number, no: number, unknown: number]

export interface Call { ask: Words; shares: readonly [en: Shares, es: Shares] }

/**
 * What juan-nano really answers, in each language: `scripts/ask.py --unknown` of its repository, with the published
 * 8-bit file, one cold start for each question. The comment over each group is the text that it read.
 */
export const CALLS: readonly Call[] = [
  // Juan is a horse. He lives on a balcony.
  // Juan es un caballo. Vive en un balcón.
  { ask: ['Is there a horse on the balcony?', '¿Hay un caballo en el balcón?'], shares: [[79.1, 4.1, 16.7], [95.0, 0.5, 4.5]] },
  { ask: ['Does Juan live in a stable?', '¿Vive Juan en un establo?'], shares: [[2.7, 82.5, 14.8], [3.9, 90.1, 5.9]] },
  { ask: ['Is Juan brown?', '¿Es Juan marrón?'], shares: [[1.2, 12.1, 86.7], [3.6, 18.9, 77.5]] },
  // The kitchen is dirty. Mr. Wolf solves problems. He is thirty minutes away and he will be there in ten.
  // La cocina está sucia. El señor Lobo soluciona problemas. Está a treinta minutos y llegará en diez.
  { ask: ['Can Mr. Wolf fix this?', '¿Puede el señor Lobo arreglar esto?'], shares: [[81.1, 0.4, 18.5], [92.5, 0.4, 7.1]] },
  { ask: ['Does Mr. Wolf take sugar?', '¿Toma azúcar el señor Lobo?'], shares: [[3.8, 16.4, 79.8], [9.9, 21.7, 68.4]] },
  // Sergio is a developer in Madrid. He builds AI agents and flies drones. He does not have a horse.
  // Sergio es desarrollador en Madrid. Crea agentes de IA y vuela drones. No tiene caballo.
  { ask: ['Does Sergio fly drones?', '¿Vuela drones Sergio?'], shares: [[98.4, 0.1, 1.5], [98.5, 0.1, 1.4]] },
  { ask: ['Does Sergio have a horse?', '¿Tiene caballo Sergio?'], shares: [[0.2, 96.6, 3.2], [0.2, 98.5, 1.4]] },
]
