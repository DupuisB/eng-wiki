---
title: datasette-charts 0.4a0
url: https://simonwillison.net/2026/Nov/27/datasette-charts/
published: '2026-11-27'
source: Simon Willison
tier: 1
---

27th November 2026

The new datasette-charts plugin has its own plugin hook to allow other plugins to define new chart types, but I hadn't actually used it for anything yet. I had Claude Opus 5.5 build an experimental plugins just to try out the hook and it came up with a bunch of friction points in the design. This release addresses those, which should make building additional chart plugins a whole lot more ergonomic.

I've also added a website for the plugin, at [charts.datasette.io](https://charts.datasette.io/). The new website includes a [tutorial for plugin authors](https://charts.datasette.io/docs/plugins/), and [a gallery](https://charts.datasette.io/gallery/) showing all of the core charts and annotations, each one linking to an interactive demo on [Datasette Lite](https://lite.datasette.io/).

## Recent articles

- [Code-driven AI illustrations are more useful than images from dedicated image models](/2026/Nov/28/code-driven-ai-illustrations/) - 28th November 2026
- [Three LLM inflection points in twelve months](/2026/Nov/24/llm-inflection-points/) - 24th November 2026
- [Ladybird's first alpha release](/2026/Nov/23/ladybird/) - 23rd November 2026
- [Running the full server-side Datasette Python app in the browser with service workers and Pyodide](/2026/Nov/17/datasette-lite/) - 17th November 2026
