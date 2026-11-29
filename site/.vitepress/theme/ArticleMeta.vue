<script setup lang="ts">
import { computed } from 'vue'
import { useData } from 'vitepress'

const { frontmatter } = useData()

const meta = computed(() => frontmatter.value?._wikiMeta as
  | {
      confidence: 'high' | 'medium' | 'low'
      lastVerified: string
      sourceCount: number
      sources: string[]
      category: 'guides' | 'playbooks' | 'concepts' | 'watchlist'
    }
  | undefined)

const GITHUB_RAW_BASE = 'https://github.com/DupuisB/eng-wiki/blob/main/'

const categoryLabel: Record<string, string> = {
  guides: 'Synthesis Guide',
  playbooks: 'Playbook',
  concepts: 'Concept',
  watchlist: 'Watchlist',
}
</script>

<template>
  <div v-if="meta" class="wiki-meta-bar">
    <span class="wiki-cat-pill">
      {{ categoryLabel[meta.category] ?? meta.category }}
    </span>
    <span class="wiki-badge" :class="`wiki-badge--${meta.confidence}`">
      {{ meta.confidence }} confidence
    </span>
    <span v-if="meta.lastVerified" class="wiki-meta-item">
      Verified <code>{{ meta.lastVerified }}</code>
    </span>
    <details class="wiki-sources-details">
      <summary class="wiki-meta-item wiki-sources-summary">
        {{ meta.sourceCount }} {{ meta.sourceCount === 1 ? 'source' : 'sources' }}
      </summary>
      <ul class="wiki-sources-list">
        <li v-for="src in meta.sources" :key="src">
          <a
            :href="`${GITHUB_RAW_BASE}${src}`"
            target="_blank"
            rel="noopener noreferrer"
          ><code>{{ src }}</code></a>
        </li>
      </ul>
    </details>
  </div>
</template>
