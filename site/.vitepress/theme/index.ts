import { h } from 'vue'
import type { Theme } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import HomePortal from './HomePortal.vue'
import ArticleMeta from './ArticleMeta.vue'
import ArticleBacklinks from './ArticleBacklinks.vue'
import './style.css'

export default {
  extends: DefaultTheme,
  Layout() {
    return h(DefaultTheme.Layout, null, {
      'doc-before': () => h(ArticleMeta),
      'doc-footer-before': () => [h(HomePortal), h(ArticleBacklinks)],
    })
  },
} satisfies Theme
