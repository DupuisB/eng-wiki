import fs from 'node:fs'
import path from 'node:path'
import type { DefaultTheme } from 'vitepress'
import { parse as parseYaml } from 'yaml'

export type Confidence = 'high' | 'medium' | 'low'
export type Category = 'guides' | 'playbooks' | 'concepts' | 'watchlist'

export interface WikiPageMeta {
  /** Route path without leading slash or .md, e.g. "concepts/aurora-dsql-architecture" */
  slug: string
  /** VitePress route with leading slash, e.g. "/concepts/aurora-dsql-architecture" */
  route: string
  category: Category
  topic: string
  summary: string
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
 */
export function parseFrontmatter(content: string): {
  topic: string
  confidence: Confidence
  lastVerified: string
  sources: string[]
} {
  const fallback = {
    topic: 'Untitled',
    confidence: 'low' as Confidence,
    lastVerified: '',
    sources: [] as string[],
  }
  const match = content.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)
  if (!match) {
    return fallback
  }

  let parsed: unknown
  try {
    parsed = parseYaml(match[1])
  } catch {
    return fallback
  }

  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
    return fallback
  }

  const record = parsed as Record<string, unknown>
  const topic =
    typeof record.topic === 'string' && record.topic.trim() ? record.topic.trim() : 'Untitled'
  const rawConf = record.confidence
  const confidence: Confidence =
    rawConf === 'high' || rawConf === 'medium' || rawConf === 'low' ? rawConf : 'low'

  let lastVerified = ''
  if (typeof record.last_verified === 'string') {
    lastVerified = record.last_verified.trim()
  } else if (record.last_verified instanceof Date) {
    lastVerified = record.last_verified.toISOString().slice(0, 10)
  }

  const sources = Array.isArray(record.sources)
    ? record.sources.filter((s): s is string => typeof s === 'string').map((s) => s.trim())
    : []

  return { topic, confidence, lastVerified, sources }
}

/**
 * Extract the first plain-text summary paragraph after the H1 heading.
 */
function extractSummary(content: string): string {
  const body = content.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/, '')
  const lines = body.split(/\r?\n/)
  for (const line of lines) {
    const trimmed = line.trim()
    if (!trimmed || trimmed.startsWith('#') || trimmed.startsWith('-')) continue
    return trimmed
      .replace(/\s*\(`raw\/[^)]+\)\.?/g, '')
      .replace(/\*\*([^*]+)\*\*/g, '$1')
      .replace(/`([^`]+)`/g, '$1')
      .trim()
  }
  return ''
}

/**
 * Extract outgoing wiki page slugs referenced via [[slug]] or [text](relOrAbsLink).
 */
function extractOutgoingSlugs(content: string, currentCategory: Category): Set<string> {
  const targets = new Set<string>()
  const body = content
    .replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/, '')
    .replace(/```[\s\S]*?```/g, '')
    .replace(/`[^`\n]+`/g, '')

  // 1. Obsidian-style wikilinks: [[concepts/foo]] or [[concepts/foo|Label]]
  const wikiRe = /\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]/g
  for (const m of body.matchAll(wikiRe)) {
    const slug = m[1].trim().replace(/^\//, '').replace(/\.md$/, '')
    targets.add(slug)
  }

  // 2. Standard markdown links to internal wiki pages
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
      normalized.startsWith('guides/') ||
      normalized.startsWith('concepts/') ||
      normalized.startsWith('playbooks/') ||
      normalized.startsWith('watchlist/')
    ) {
      targets.add(normalized)
    }
  }

  return targets
}

export interface GuideCard {
  route: string
  topic: string
  summary: string
  sourceCount: number
}

export interface WikiStats {
  guides: number
  playbooks: number
  concepts: number
  watchlist: number
}

export interface WikiIndexData {
  pagesBySlug: Map<string, WikiPageMeta>
  backlinksBySlug: Map<string, BacklinkRef[]>
  sidebar: DefaultTheme.SidebarItem[]
  firstRoutes: Record<Category, string>
  guideCards: GuideCard[]
  stats: WikiStats
}

/**
 * Scan ../wiki/{guides,playbooks,concepts,watchlist} and build metadata, backlinks, and sidebar.
 */
export function scanWiki(wikiDir: string): WikiIndexData {
  const categories: { dir: Category; label: string; collapsed: boolean }[] = [
    { dir: 'guides', label: 'Synthesis Guides', collapsed: false },
    { dir: 'playbooks', label: 'Playbooks', collapsed: false },
    { dir: 'concepts', label: 'Concepts', collapsed: true },
    { dir: 'watchlist', label: 'Watchlist', collapsed: false },
  ]

  const pagesBySlug = new Map<string, WikiPageMeta>()
  const outgoingBySlug = new Map<string, Set<string>>()
  const pagesByCategory: Record<Category, WikiPageMeta[]> = {
    guides: [],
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
        summary: extractSummary(content),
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

  // Sort backlinks: guides first, then playbooks, concepts, watchlist; alphabetically within each
  const catOrder: Record<Category, number> = {
    guides: 0,
    playbooks: 1,
    concepts: 2,
    watchlist: 3,
  }
  for (const list of backlinksBySlug.values()) {
    list.sort((a, b) => {
      const catDiff = catOrder[a.category] - catOrder[b.category]
      if (catDiff !== 0) return catDiff
      return a.topic.localeCompare(b.topic)
    })
  }

  // Sort each category by confidence (high -> medium -> low), then alphabetically by topic
  const sortPages = (a: WikiPageMeta, b: WikiPageMeta) => {
    const confDiff = CONFIDENCE_ORDER[a.confidence] - CONFIDENCE_ORDER[b.confidence]
    if (confDiff !== 0) return confDiff
    return a.topic.localeCompare(b.topic)
  }

  const sidebar: DefaultTheme.SidebarItem[] = []
  const firstRoutes: Record<Category, string> = {
    guides: '/',
    playbooks: '/',
    concepts: '/',
    watchlist: '/',
  }

  for (const { dir, label, collapsed } of categories) {
    const pages = pagesByCategory[dir].sort(sortPages)
    if (pages.length > 0) {
      firstRoutes[dir] = pages[0].route
    }
    sidebar.push({
      text: `${label} (${pages.length})`,
      collapsed,
      items: pages.map((p) => ({
        text:
          dir === 'guides'
            ? p.topic.replace(/^Guide:\s*/, '')
            : `${CONFIDENCE_BADGE[p.confidence]} ${p.topic}`,
        link: p.route,
      })),
    })
  }

  const guideCards: GuideCard[] = pagesByCategory.guides.map((g) => ({
    route: g.route,
    topic: g.topic.replace(/^Guide:\s*/, ''),
    summary: g.summary,
    sourceCount: g.sources.length,
  }))

  return {
    pagesBySlug,
    backlinksBySlug,
    sidebar,
    firstRoutes,
    guideCards,
    stats: {
      guides: pagesByCategory.guides.length,
      playbooks: pagesByCategory.playbooks.length,
      concepts: pagesByCategory.concepts.length,
      watchlist: pagesByCategory.watchlist.length,
    },
  }
}
