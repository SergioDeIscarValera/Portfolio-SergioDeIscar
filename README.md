<div align="center">

<a href="https://sergiodeiscarvalera.github.io/Portfolio-SergioDeIscar/"><img src="public/card.jpg" width="100%" alt="A wolf in a black suit opens a briefcase on a kitchen counter, and its light falls on him. Sergio de Iscar, full stack developer and AI engineer."></a>

**[Open the case](https://sergiodeiscarvalera.github.io/Portfolio-SergioDeIscar/)**

</div>

---

The portfolio of Sergio de Iscar, full stack developer and AI engineer. A portfolio is a briefcase, so this one is an homage to Pulp Fiction: ten scenes in live 3D that fill the window, one for each piece of work. Scroll to go on, look around, touch things. In English and Spanish.

| Scene | What it holds |
| --- | --- |
| The case | Who opens it |
| Bonnie's kitchen | [Mr. Wolf](https://github.com/SergioDeIscarValera/mr-wolf) |
| The twist | [levare](https://github.com/SergioDeIscarValera/levare) |
| The gold watch | [rc3ds](https://github.com/SergioDeIscarValera/3ds-remote-controller) |
| The toaster | MVP Maker |
| The back seat | Experience, on the signs of the road |
| The pawn shop | The stack, on its shelves |
| The trunk | Drones |
| The breakfast | BigPig, PomoFlutter, ClimaFlutter, PokeFlutter |
| Inside the case | Contact |

## How it is made

- **Scenes**: written in Python and built by Blender, with flat colours and no textures. `blender/`
- **Picture**: Three.js and TypeScript, with a last pass that draws the ink, the halftone and the paper. `src/`
- **Music**: one tune and ten bands that keep the same bars, so the next scene takes the song where the last one leaves it. Original, written as code and played with levare. `music/`
- **Memory**: only the scenes nearby are loaded, the music is decoded six seconds at a time, and one sign plays at once.
- Without WebGL each scene is a still picture, and everything can be read.

## Run it

```bash
npm ci
npm run dev
```

`npm run build` leaves the site in `dist`. Each push to `main` publishes it.

What is built is in the repository. To build it again after a change:

| Change | Command | Needs |
| --- | --- | --- |
| `blender/` | `tools/models.sh` | Blender 5.3 |
| `tools/cards/` | `node tools/signs.mjs public/signs tools/cards/*.svg` | ffmpeg, Playwright |
| `music/` | `levare run` on each piece, then `python music/pack.py` | levare, ffmpeg |
