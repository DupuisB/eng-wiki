<script setup lang="ts">
import { computed } from 'vue'
import { useData, withBase } from 'vitepress'

interface GuideCard {
  route: string
  topic: string
  summary: string
  sourceCount: number
}

interface HomePortalData {
  guides: GuideCard[]
  stats: {
    guides: number
    playbooks: number
    concepts: number
    watchlist: number
  }
}

const { frontmatter } = useData()

const portal = computed(() => frontmatter.value?._homePortal as HomePortalData | undefined)
</script>

<template>
  <section v-if="portal" class="wiki-home-portal">
    <div class="wiki-stats-row">
      <span class="wiki-stat"><strong>{{ portal.stats.guides }}</strong> Synthesis Guides</span>
      <span class="wiki-stat"><strong>{{ portal.stats.playbooks }}</strong> Playbooks</span>
      <span class="wiki-stat"><strong>{{ portal.stats.concepts }}</strong> Atomic Concepts</span>
      <span class="wiki-stat"><strong>{{ portal.stats.watchlist }}</strong> Watchlist</span>
    </div>
    <div class="wiki-guide-grid">
      <a
        v-for="guide in portal.guides"
        :key="guide.route"
        :href="withBase(guide.route)"
        class="wiki-guide-card"
      >
        <div class="wiki-guide-card-title">{{ guide.topic }}</div>
        <p class="wiki-guide-card-summary">{{ guide.summary }}</p>
      </a>
    </div>
  </section>
</template>
