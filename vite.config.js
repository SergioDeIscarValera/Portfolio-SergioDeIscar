import { defineConfig } from 'vite'

// Relative paths: the site lives in a folder of GitHub Pages.
export default defineConfig({ base: './', build: { target: 'es2022' } })
