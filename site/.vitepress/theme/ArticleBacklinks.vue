<script setup lang="ts">
import { computed } from 'vue'
import { useData, withBase } from 'vitepress'

interface BacklinkRef {
  route: string
  topic: string
  category: string
  confidence: string
}

const { frontmatter } = useData()

const backlinks = computed(() => {
  const raw = frontmatter.value?._backlinks as BacklinkRef[] | undefined
  return raw && raw.length > 0 ? raw : []
})
</script>

<template>
  <section v-if="backlinks.length > 0" class="wiki-backlinks">
    <h2 class="wiki-backlinks-title">Referenced By</h2>
    <ul class="wiki-backlinks-list">
      <li v-for="item in backlinks" :key="item.route">
        <a :href="withBase(item.route)" class="wiki-backlinks-link">
          {{ item.topic }}
        </a>
        <span class="wiki-backlinks-cat">{{ item.category }}</span>
      </li>
    </ul>
  </section>
</template>
