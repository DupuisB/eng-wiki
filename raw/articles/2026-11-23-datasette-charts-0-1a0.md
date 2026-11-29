---
title: datasette-charts 0.1a0
url: https://simonwillison.net/2026/Nov/23/datasette-charts/
published: '2026-11-23'
source: Simon Willison
tier: 1
---

23rd November 2026

I've been thinking about this problem for over a year now, but on Sunday I finally fired up Claude Fable 5.2 to build an initial prototype. The prototype went so well that this is now a full plugin.

You can [try it out in Datasette Lite here](https://lite.datasette.io/?install=datasette-charts#/content/stats#chart=%7B%22v%22%3A1%2C%22type%22%3A%22line%22%2C%22encoding%22%3A%7B%22x%22%3A%7B%22column%22%3A%22date%22%2C%22timeUnit%22%3A%22week%22%7D%2C%22y%22%3A%7B%22column%22%3A%22downloads%22%2C%22aggregate%22%3A%22sum%22%7D%2C%22series%22%3A%7B%22column%22%3A%22package%22%2C%22limit%22%3A5%2C%22other%22%3Atrue%7D%7D%2C%22options%22%3A%7B%7D%7D). It looks like this:

The new charts plugin works against any table or arbitrary SQL query in Datasette. It defines several different chart types (using vendored [D3](https://d3js.org), [Observable Plot](https://observablehq.github.io/plot/), and [topojson-client](https://www.npmjs.com/package/topojson-client)), each with a set of heuristics for identifying when they might be a good match for a specific set of rows.

Those suggestion thumbnails at the top are actual visualizations driven by the data, and selecting one pulls up the full chart along with tools for modifying it. You can also manually construct a chart from scratch.

As with other Datasette visualization plugins, the current state of your chart is persisted in a `#fragment` in the URL - so you can bookmark charts or share them with others.

The most important feature is that the charts take *all rows into account*. Previous charting plugins like [datasette-vega](https://github.com/simonw/datasette-vega) would only show charts for the current page of results, generally up to 100 rows.

The new plugin compiles each chart to a SQL query that aggregates across the entire result set (potentially millions of rows) using GROUP BY, time bucketing, and window functions. Each query returns a result capped at 5,000 rows, suitable for display on the chart. The plugin uses sampling to help suggest charts for larger tables without evaluating the full result set.

I'm really happy with this initial release of the plugin. It's still very much an alpha, but it's the closest I've got to the dream of Datasette helping visualize data with as little required direction from the user as possible.

## Recent articles

- [Code-driven AI illustrations are more useful than images from dedicated image models](/2026/Nov/28/code-driven-ai-illustrations/) - 28th November 2026
- [Three LLM inflection points in twelve months](/2026/Nov/24/llm-inflection-points/) - 24th November 2026
- [Ladybird's first alpha release](/2026/Nov/23/ladybird/) - 23rd November 2026
- [Running the full server-side Datasette Python app in the browser with service workers and Pyodide](/2026/Nov/17/datasette-lite/) - 17th November 2026
