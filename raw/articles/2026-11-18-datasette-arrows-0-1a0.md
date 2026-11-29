---
title: datasette-arrows 0.1a0
url: https://simonwillison.net/2026/Nov/18/datasette-arrows/
published: '2026-11-18'
source: Simon Willison
tier: 1
---

18th November 2026

[Datasette 1.0a43](https://docs.datasette.io/en/latest/changelog.html#a43-2026-11-15) added the ability for plugins to implement streaming export formats. Datasette core supports streaming CSV and TSV - you can export millions of lines of data from a table without needing to load it all into memory, because those two file formats support streaming data in chunks. The [register\_output\_renderer()](https://docs.datasette.io/en/latest/plugin_hooks.html#register-output-renderer-datasette) plugin hook can now be used to implement the same pattern for other formats.

I've learned never to release a new plugin feature without accompanying it with a plugin that uses it.

Claude Fable 5.2 suggested the [Apache Arrow streaming](https://arrow.apache.org/docs/python/ipc.html) format as a good option, and built this plugin in almost a single shot.

Add the plugin to Datasette (`datasette install datasette-arrows`) and the export dialog gains this new Arrow option:

This screenshot is from Datasette's `main` branch - the most recent release doesn't yet group streaming formats such as Arrow with the TSV and CSV in the "All rows in this table" section, but that's coming in the next alpha release.

## Recent articles

- [Code-driven AI illustrations are more useful than images from dedicated image models](/2026/Nov/28/code-driven-ai-illustrations/) - 28th November 2026
- [Three LLM inflection points in twelve months](/2026/Nov/24/llm-inflection-points/) - 24th November 2026
- [Ladybird's first alpha release](/2026/Nov/23/ladybird/) - 23rd November 2026
- [Running the full server-side Datasette Python app in the browser with service workers and Pyodide](/2026/Nov/17/datasette-lite/) - 17th November 2026
