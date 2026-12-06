import path from 'node:path'
import { createRequire } from 'node:module'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vitepress'
import { scanWiki } from './wiki.mts'

const require = createRequire(import.meta.url)
const vueDir = path.dirname(require.resolve('vue/package.json'))
const vueServerRenderer = require.resolve('vue/server-renderer')
const __dirname = path.dirname(fileURLToPath(import.meta.url))
const wikiDir = path.resolve(__dirname, '../../wiki')
const wikiData = scanWiki(wikiDir)

export default defineConfig({
  srcDir: '../wiki',
  base: '/eng-wiki/',
  title: 'Engineering Knowledge Wiki',
  description:
    'Synthesized production post-mortems, systems architecture, and ML engineering playbooks.',
  cleanUrls: true,
  lastUpdated: false,
  rewrites: {
    'home.md': 'index.md',
    'index.md': 'catalog.md',
  },

  vite: {
    resolve: {
      alias: {
        'vue/server-renderer': vueServerRenderer,
        vue: vueDir,
      },
    },
    build: {
      chunkSizeWarningLimit: 2000,
    },
  },

  markdown: {
    math: true,
    config(md) {
      // Convert Obsidian-style [[concepts/slug]] or [[concepts/slug|Label]] into standard links
      md.inline.ruler.before('link', 'wikilinks', (state, silent) => {
        const start = state.pos
        const src = state.src
        if (src.charCodeAt(start) !== 0x5b /* [ */ || src.charCodeAt(start + 1) !== 0x5b /* [ */) {
          return false
        }

        const closeIdx = src.indexOf(']]', start + 2)
        if (closeIdx === -1) return false

        const inner = src.slice(start + 2, closeIdx)
        if (!inner || inner.includes('\n')) return false

        if (!silent) {
          const [rawTarget, rawLabel] = inner.split('|')
          const [rawSlug, hash] = rawTarget.trim().split('#')
          const slug = rawSlug.replace(/^\//, '').replace(/\.md$/, '')
          const meta = wikiData.pagesBySlug.get(slug)
          const label = (rawLabel ?? meta?.topic ?? slug).trim()
          const href = `/${slug}${hash ? `#${hash.trim()}` : ''}`

          const tokenOpen = state.push('link_open', 'a', 1)
          tokenOpen.attrSet('href', href)

          const tokenText = state.push('text', '', 0)
          tokenText.content = label

          state.push('link_close', 'a', -1)
        }

        state.pos = closeIdx + 2
        return true
      })
    },
  },

  themeConfig: {
    search: {
      provider: 'local',
    },
    outline: {
      level: [2, 3],
      label: 'On this page',
    },
    nav: [
      { text: 'Home', link: '/' },
      { text: 'Pillars', link: '/pillars' },
      { text: 'Guides', link: wikiData.firstRoutes.guides },
      { text: 'Playbooks', link: wikiData.firstRoutes.playbooks },
      { text: 'Concepts', link: wikiData.firstRoutes.concepts },
      { text: 'Watchlist', link: wikiData.firstRoutes.watchlist },
      { text: 'Catalog', link: '/catalog' },
      { text: 'Log', link: '/log' },
    ],
    sidebar: wikiData.sidebar,
    docFooter: {
      prev: 'Previous',
      next: 'Next',
    },
  },

  transformPageData(pageData) {
    const slug = pageData.relativePath.replace(/\.md$/, '').replace(/\\/g, '/')
    const fileSlug = pageData.filePath.replace(/\.md$/, '').replace(/\\/g, '/')

    if (slug === 'index' || fileSlug === 'home') {
      pageData.frontmatter._homePortal = {
        guides: wikiData.guideCards,
        stats: wikiData.stats,
      }
      return
    }

    const meta = wikiData.pagesBySlug.get(slug)
    if (!meta) return

    if (!pageData.frontmatter.title) {
      pageData.frontmatter.title = meta.topic
    }

    pageData.frontmatter._wikiMeta = {
      confidence: meta.confidence,
      lastVerified: meta.lastVerified,
      sourceCount: meta.sources.length,
      sources: meta.sources,
      category: meta.category,
    }
    pageData.frontmatter._backlinks = wikiData.backlinksBySlug.get(slug) ?? []
  },
})
