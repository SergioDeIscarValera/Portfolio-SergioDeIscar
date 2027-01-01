<div align="center">

<img src="docs/readme/hero.svg" width="100%" alt="Portfolio: Sergio de Iscar, full stack developer and AI engineer, in ten live 3D scenes. A gold briefcase with a red bow tie opens a little, and the eyes of a wolf look out of it.">

[![Open the case](https://img.shields.io/badge/open-the%20case-f2c230?labelColor=111111)](https://sergiodeiscarvalera.github.io/Portfolio-SergioDeIscar/)
[![Pages](https://img.shields.io/github/actions/workflow/status/SergioDeIscarValera/Portfolio-SergioDeIscar/pages.yml?branch=main&label=pages&color=f2c230&labelColor=111111)](https://github.com/SergioDeIscarValera/Portfolio-SergioDeIscar/actions/workflows/pages.yml)
![Engine: Three.js](https://img.shields.io/badge/engine-Three.js-c8102e?labelColor=111111)
![Code: TypeScript and Python](https://img.shields.io/badge/code-TypeScript%20%C2%B7%20Python-c8102e?labelColor=111111)
![English and Spanish](https://img.shields.io/badge/speaks-English%20%C2%B7%20Spanish-c8102e?labelColor=111111)

**[Open it](https://sergiodeiscarvalera.github.io/Portfolio-SergioDeIscar/)** · **[What you get](#what-you-get)** · **[The scenes](#the-scenes)** · **[Start it](#start-it)** · **[How it works](#how-it-works)** · **[Questions](#questions)**

</div>

---

Let's look at the situation.

You want to know what somebody can do. You get a page of logos, a paragraph about passion and a button to download a PDF. Ten minutes later you remember nobody.

A portfolio is a briefcase, so this one opens. It is an homage to Pulp Fiction in ten scenes, drawn live in your browser: each one holds a piece of the work of Sergio de Iscar, full stack developer and AI engineer. You scroll from one to the next, look around and touch things. What you touch answers.

There is no game engine and no video behind it. The scenes are Python, the picture is a shader, and the music is a score written as code.

<div align="center">
<a href="https://sergiodeiscarvalera.github.io/Portfolio-SergioDeIscar/"><picture><source type="image/avif" srcset="docs/readme/film.avif"><img src="docs/readme/film.webp" width="100%" alt="The ten scenes, one after another. The wolf opens the case, a kitchen gets cleaned, a horse on a balcony answers the phone with one word, the hen and the wolf dance the twist, a console is handed over, a car passes the signs of the career, a tool comes off its shelf, a drone rolls, the first projects have breakfast, and the cards wait inside the case."></picture></a>
</div>

<p align="center"><sub>The page has sound. This does not: <a href="https://sergiodeiscarvalera.github.io/Portfolio-SergioDeIscar/">open the case</a>.</sub></p>

## What you get

- **Ten scenes that fill the window.** Little text: a name, a sentence and a button. The rest waits behind *More*.
- **Things that answer.** Clean the kitchen, call the horse, take a tool off the shelf, make the console jump. Each touch has its own sound and its own mark on the paper.
- **One tune, ten bands.** Noir jazz, bossa nova, a western, a twist, a chiptune. All of them keep the same bars, so when the scene changes the next band takes the song where the last one leaves it.
- **A picture that looks printed.** Ink on the outlines, halftone in the shadows and the grain of cheap paper, drawn over every frame.
- **A page, not a film.** An index, links and the back button. In English and Spanish, on a phone too.
- **It behaves.** The first scene is about 2 MB. Only the scenes nearby stay loaded, one sign plays at a time, and at rest it draws half the pictures.
- **It works without 3D.** No WebGL, and each scene is a still picture with the same words.

## The scenes

| Scene | What it holds |
| --- | --- |
| The case | Who opens it |
| Bonnie's kitchen | [Mr. Wolf](https://github.com/SergioDeIscarValera/mr-wolf), a control room for coding agents |
| The balcony | [juan-nano](https://github.com/SergioDeIscarValera/juan-nano), a small model that answers in one word |
| The twist | [levare](https://github.com/SergioDeIscarValera/levare), music written in code |
| The gold watch | [rc3ds](https://github.com/SergioDeIscarValera/3ds-remote-controller), a real Nintendo 3DS in the hands of an agent |
| The back seat | The career, on the signs of the road |
| The pawn shop | The stack: forty tools, on their shelves |
| The trunk | Drones |
| The breakfast | BigPig, [PomoFlutter](https://github.com/SergioDeIscarValera/PomoFlutter), [ClimaFlutter](https://github.com/SergioDeIscarValera/ClimaFlutter) and [PokeFlutter](https://github.com/SergioDeIscarValera/PokeFlutter) |
| Inside the case | Where to write |

## Start it

To see it, [open the case](https://sergiodeiscarvalera.github.io/Portfolio-SergioDeIscar/). To run it, Node 24 and two steps.

```bash
npm ci
npm run dev
```

`npm run build` leaves the site in `dist`. Each push to `main` publishes it.

What is built is in the repository, so none of this is needed to run it. To build it again after a change:

| Change | Command | Needs |
| --- | --- | --- |
| `blender/` | `tools/models.sh` | Blender 5.3 |
| `tools/cards/` | `node tools/signs.mjs public/signs tools/cards/*.svg` | ffmpeg, Playwright |
| `music/` | `levare run` on each piece, then `python music/pack.py` | [levare](https://github.com/SergioDeIscarValera/levare), ffmpeg |

## How it works

<div align="center">
<img src="docs/readme/works.svg" width="100%" alt="How it works. Python builds the scenes in Blender, levare plays the ten bands, and the animated cards are filmed as signs. The director keeps the scenes nearby, moves the camera with the scroll and asks each scene what a touch does. The reel plays the band of the scene. The print pass draws ink, halftone and paper over the picture. Without WebGL, still pictures take their place.">
</div>

The page is plain HTML over one canvas. The scroll is the only clock of the film: it says which scene is on, how far the camera is and when to cut. The models carry flat colours and no textures, so a whole set is a few hundred kilobytes and is drawn in a few dozen calls. The music is decoded six seconds at a time, because a whole minute, decoded, takes 23 MB.

## Questions

<details>
<summary><b>Is anything in it from the film?</b></summary>

The framing, and that is the point. No frame, face, line or song of it is here: every model and every note was made for this page.

</details>

<details>
<summary><b>Will it run on my phone?</b></summary>

Yes. It draws fewer pixels on a sharp screen, slows down when nobody touches it, and lowers the resolution by itself if the device cannot keep up. It was tested in Chromium; if Safari or Firefox do something odd, an issue is welcome.

</details>

<details>
<summary><b>Where is the one made with Unity?</b></summary>

In the branch [`legacy-unity`](https://github.com/SergioDeIscarValera/Portfolio-SergioDeIscar/tree/legacy-unity).

</details>

<div align="center">
<sub>Not affiliated with Miramax or the film. A fan tribute.</sub>
</div>
