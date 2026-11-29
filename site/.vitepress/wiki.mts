import fs from 'node:fs'
import path from 'node:path'
import type { DefaultTheme } from 'vitepress'

export type Confidence = 'high' | 'medium' | 'low'
export type Category = 'playbooks' | 'concepts' | 'watchlist'

export interface WikiPageMeta {
  /** Route path without leading slash or .md, e.g. "concepts/aurora-dsql-architecture" */
  slug: string
  /** VitePress route with leading slash, e.g. "/concepts/aurora-dsql-architecture" */
  route: string
  category: Category
  topic: string
  confidence: Confidence
  lastVerified: string
  sources: string[]
}

export interface BacklinkRef {
  route: string
  topic: string
  category: Category
  confidence: Confidence
}

const CONFIDENCE_ORDER: Record<Confidence, number> = {
  high: 0,
  medium: 1,
  low: 2,
}

const CONFIDENCE_BADGE: Record<Confidence, string> = {
  high: '●',
  medium: '◐',
  low: '○',
}

/**
 * Parse YAML frontmatter from a wiki markdown file.
 * Supports scalar keys (`topic`, `confidence`, `last_verified`) and list (`sources`).
 */
export function parseFrontmatter(content: string): {
  topic: string
  confidence: Confidence
  lastVerified: string
  sources: string[]
} {
  const match = content.match(/^---\r?\n([\s\S]*?)\r?\n---/)
  if (!match) {
    return {
      topic: 'Untitled',
      confidence: 'low',
      lastVerified: '',
      sources: [],
    }
  }

  const raw = match[1]
  let topic = 'Untitled'
  let confidence: Confidence = 'low'
  let lastVerified = ''
  const sources: string[] = []
  let inSources = false

  for (const line of raw.split(/\r?\n/)) {
    if (inSources) {
      const itemMatch = line.match(/^\s+-\s+(.+)$/)
      if (itemMatch) {
        sources.push(itemMatch[1].trim().replace(/^['"]|['"]$/g, ''))
        continue
      }
      if (/^\S/.test(line)) {
        inSources = false
      }
    }

    const kvMatch = line.match(/^([a-zA-Z_][a-zA-Z0-9_]*):\s*(.*)$/)
    if (!kvMatch) continue

    const [, key, rawVal] = kvMatch
    const val = rawVal.trim().replace(/^['"]|['"]$/g, '')

    if (key === 'topic') topic = val
    else if (key === 'confidence' && (val === 'high' || val === 'medium' || val === 'low')) {
      confidence = val
    } else if (key === 'last_verified') {
      lastVerified = val
    } else if (key === 'sources') {
      inSources = true
    }
  }

  return { topic, confidence, lastVerified, sources }
}

/**
 * Extract outgoing wiki page slugs referenced via [[slug]] or [text](relOrAbsLink).
 */
function extractOutgoingSlugs(content: string, currentCategory: Category): Set<string> {
  const targets = new Set<string>()
  // Strip frontmatter
  const body = content.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/, '')

  // 1. Obsidian-style wikilinks: [[concepts/foo]] or [[concepts/foo|Label]]
  const wikiRe = /\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]/g
  for (const m of body.matchAll(wikiRe)) {
    const slug = m[1].trim().replace(/^\//, '').replace(/\.md$/, '')
    targets.add(slug)
  }

  // 2. Standard markdown links to internal wiki pages: [label](concepts/foo.md) or (/concepts/foo)
  const mdRe = /\[[^\]]*\]\(([^)]+)\)/g
  for (const m of body.matchAll(mdRe)) {
    const href = m[1].trim().split('#')[0]
    if (!href || href.startsWith('http://') || href.startsWith('https://')) continue
    if (href.startsWith('raw/')) continue

    let normalized = href.replace(/\.md$/, '')
    if (normalized.startsWith('/')) {
      normalized = normalized.slice(1)
    } else if (normalized.startsWith('../')) {
      normalized = normalized.replace(/^\.\.\//, '')
    } else if (!normalized.includes('/')) {
      normalized = `${currentCategory}/${normalized}`
    }

    if (
      normalized.startsWith('concepts/') ||
      normalized.startsWith('playbooks/') ||
      normalized.startsWith('watchlist/')
    ) {
      targets.add(normalized)
    }
  }

  return targets
}

export interface WikiIndexData {
  pagesBySlug: Map<string, WikiPageMeta>
  backlinksBySlug: Map<string, BacklinkRef[]>
  sidebar: DefaultTheme.SidebarItem[]
  firstRoutes: Record<Category, string>
}

/**
 * Scan ../wiki/{playbooks,concepts,watchlist} and build metadata, backlinks, and sidebar.
 */
export function scanWiki(wikiDir: string): WikiIndexData {
  const categories: { dir: Category; label: string }[] = [
    { dir: 'playbooks', label: 'Playbooks' },
    { dir: 'concepts', label: 'Concepts' },
    { dir: 'watchlist', label: 'Watchlist' },
  ]

  const pagesBySlug = new Map<string, WikiPageMeta>()
  const outgoingBySlug = new Map<string, Set<string>>()
  const pagesByCategory: Record<Category, WikiPageMeta[]> = {
    playbooks: [],
    concepts: [],
    watchlist: [],
  }

  for (const { dir } of categories) {
    const fullDir = path.join(wikiDir, dir)
    if (!fs.existsSync(fullDir)) continue

    const files = fs.readdirSync(fullDir).filter((f) => f.endsWith('.md'))
    for (const file of files) {
      const filePath = path.join(fullDir, file)
      const content = fs.readFileSync(filePath, 'utf-8')
      const fm = parseFrontmatter(content)
      const slug = `${dir}/${file.replace(/\.md$/, '')}`
      const meta: WikiPageMeta = {
        slug,
        route: `/${slug}`,
        category: dir,
        topic: fm.topic,
        confidence: fm.confidence,
        lastVerified: fm.lastVerified,
        sources: fm.sources,
      }
      pagesBySlug.set(slug, meta)
      pagesByCategory[dir].push(meta)
      outgoingBySlug.set(slug, extractOutgoingSlugs(content, dir))
    }
  }

  // Compute backlinks across articles (excluding index.md and log.md)
  const backlinksBySlug = new Map<string, BacklinkRef[]>()
  for (const [sourceSlug, targets] of outgoingBySlug.entries()) {
    const sourceMeta = pagesBySlug.get(sourceSlug)
    if (!sourceMeta) continue

    for (const targetSlug of targets) {
      if (targetSlug === sourceSlug || !pagesBySlug.has(targetSlug)) continue
      const list = backlinksBySlug.get(targetSlug) ?? []
      if (!list.some((item) => item.route === sourceMeta.route)) {
        list.push({
          route: sourceMeta.route,
          topic: sourceMeta.topic,
          category: sourceMeta.category,
          confidence: sourceMeta.confidence,
        })
        backlinksBySlug.set(targetSlug, list)
      }
    }
  }

  // Sort backlinks alphabetically by topic
  for (const list of backlinksBySlug.values()) {
    list.sort((a, b) => a.topic.localeCompare(b.topic))
  }

  // Sort each category by confidence (high -> medium -> low), then alphabetically by topic
  const sortPages = (a: WikiPageMeta, b: WikiPageMeta) => {
    const confDiff = CONFIDENCE_ORDER[a.confidence] - CONFIDENCE_ORDER[b.confidence]
    if (confDiff !== 0) return confDiff
    return a.topic.localeCompare(b.topic)
  }

  const sidebar: DefaultTheme.SidebarItem[] = []
  const firstRoutes: Record<Category, string> = {
    playbooks: '/',
    concepts: '/',
    watchlist: '/',
  }

  for (const { dir, label } of categories) {
    const pages = pagesByCategory[dir].sort(sortPages)
    if (pages.length > 0) {
      firstRoutes[dir] = pages[0].route
    }
    sidebar.push({
      text: `${label} (${pages.length})`,
      collapsed: dir === 'concepts' ? false : false,
      items: pages.map((p) => ({
        text: `${CONFIDENCE_BADGE[p.confidence]} ${p.topic}`,
        link: p.route,
      })),
    })
  }

  return {
    pagesBySlug,
    backlinksBySlug,
    sidebar,
    firstRoutes,
  }
}
