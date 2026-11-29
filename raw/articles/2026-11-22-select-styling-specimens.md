---
title: Select Styling Specimens
url: https://simonwillison.net/2026/Nov/22/select-styling/
published: '2026-11-22'
source: Simon Willison
tier: 1
---

22nd November 2026

I got frustrated at how HTML `<select>` boxes default to looking different in different browsers, and are (I think) quite ugly in Chrome:

So I had Claude Fable 5.2 [build](https://claude.ai/share/a82c181c-0ea6-4fec-a659-8de653cb3e7b) me [this page](https://tools.simonwillison.net/select-styling) showing all of the ways they can be styled:

> `Build an HTML page that shows all of the ways a select box can be styled, I plan to take screenshots in every desktop and mobile browser`

After some experimentation I've decided my favorite CSS for select boxes is this:

```
select {
  appearance: none;
  color: #1f2933;
  padding: 0.5em 2.25em 0.5em 0.75em;
  border: 1px solid #c4cbd3;
  border-radius: 6px;
  background: #fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 8'%3E%3Cpath d='M1 1.5l5 5 5-5' fill='none' stroke='%23667085' stroke-width='1.5'/%3E%3C/svg%3E") no-repeat right 0.75em center / 0.75em;
}
```
Here's what that looks like in the three browsers:

## Recent articles

- [Code-driven AI illustrations are more useful than images from dedicated image models](/2026/Nov/28/code-driven-ai-illustrations/) - 28th November 2026
- [Three LLM inflection points in twelve months](/2026/Nov/24/llm-inflection-points/) - 24th November 2026
- [Ladybird's first alpha release](/2026/Nov/23/ladybird/) - 23rd November 2026
- [Running the full server-side Datasette Python app in the browser with service workers and Pyodide](/2026/Nov/17/datasette-lite/) - 17th November 2026
