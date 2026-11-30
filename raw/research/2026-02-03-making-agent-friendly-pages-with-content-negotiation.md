---
title: Making agent-friendly pages with content negotiation
url: https://vercel.com/blog/making-agent-friendly-pages-with-content-negotiation
published_at: '2026-02-03'
fetched_at: '2026-11-30T22:59:46.269239+00:00'
tier: 1
research_tag: agent-wiki-docs
---

Agents fetch web pages to answer questions, write code, and complete tasks. When an agent requests a page, it gets everything your browser gets, including navigation menus, stylesheets, JavaScript bundles, tracking scripts, and footer links, when all it needs is the structured text on the page. That extra markup confuses the agent, consumes its context window, and makes every request more expensive.

## [Copy link to heading](#what-is-content-negotiation)What is content negotiation

What agents need is a way to request just the text content of a page, without the browser-specific markup. **Content negotiation** solves this. It's a standard HTTP mechanism where the client specifies its preferred format via the `Accept` header, and the server returns the matching representation. Many agents already send `Accept: text/markdown` when fetching pages, and a server that supports content negotiation can return clean, structured text from the same URL that serves HTML to a browser.

We've updated many of our pages, including our blog and changelog, to support content negotiation. This post walks through how it works, how we implemented it in Next.js, and how to add markdown sitemaps so agents can discover your content.

## [Copy link to heading](#how-agents-request-markdown)How agents request markdown

When an agent fetches a page, it includes an `Accept` header with its format preferences:

`Accept: text/markdown, text/html, */*`
By listing `text/markdown` first, the agent signals that markdown is preferred over HTML when available. This works better than hosting separate `.md` URLs because content negotiation requires no site-specific knowledge. Any agent that sends the right header gets markdown automatically, from any site that supports it.

Try it yourself:

`curl https://vercel.com/blog/self-driving-infrastructure -H "accept: text/markdown"`
## [Copy link to heading](#implementing-content-negotiation-in-next.js)Implementing content negotiation in Next.js

The implementation has two parts, a rewrite rule in `next.config.ts` that detects the header and a route handler that returns markdown.

The rewrite checks the `Accept` header on every incoming request. When it contains `text/markdown`, the request gets routed to a dedicated markdown endpoint instead of the default HTML page:

```tsx
import type { NextConfig } from 'next';const nextConfig: NextConfig = {  async rewrites() {    function markdownRewrite(prefix) {      return {        source: `${prefix}/:path*`,        has: [          {            type: 'header',            key: 'accept',            value: '(.*)text/markdown(.*)',          },        ],        destination: `${prefix}/md/:path*`,      };    }    return {      beforeFiles: [markdownRewrite('/blog'), markdownRewrite('/changelog')],    };  },};
export default nextConfig;
```
Rewrite requests with Accept: text/markdown to a dedicated markdown endpoint

The [route handler](https://nextjs.org/docs/app/getting-started/route-handlers) serves the markdown. Our blog content lives in our CMS as rich text, so the route handler converts it to markdown on the fly. If your content is already authored in markdown, you can serve it directly without a conversion step.

`import { notFound } from 'next/navigation';import { getMarkdownContent } from '@/lib/content';export async function GET(  _req: Request,  { params }: { params: Promise<{ slug?: string[] }> }) {  const { slug } = await params;  const content = getMarkdownContent(slug?.join('/') ?? 'index');  if (!content) {    notFound();  }  return new Response(content, {    headers: {      'Content-Type': 'text/markdown',    },  });}`
Convert CMS rich text to markdown and return it with the correct Content-Type

The rich-text-to-markdown conversion preserves the content's structure. Code blocks keep their syntax highlighting markers, headings maintain their hierarchy, and links remain functional. The agent receives the same information as the HTML version, just in a format optimized for token efficiency.

## [Copy link to heading](#performance-benefits)**Performance benefits**

The HTML version of this page is around 500KB. The markdown version is 3KB, a 99.37% reduction in payload size. For agents operating under token limits, smaller payloads mean they can consume more content per request and spend their budget on actual information instead of markup.

We keep the HTML and markdown versions synchronized using [Next.js 16 remote cache](https://nextjs.org/docs/app/api-reference/directives/use-cache-remote) and shared slugs, so when content updates in our CMS, both versions refresh simultaneously.

## [Copy link to heading](#markdown-sitemaps-for-agent-discovery)Markdown sitemaps for agent discovery

Content negotiation also works for sitemaps. XML sitemaps are flat lists of URLs with no titles, no hierarchy, and no indication of what each page is about. A markdown sitemap gives agents a structured table of contents with human-readable titles and parent-child relationships, so they can understand what content exists on your site and navigate to what they need.

We serve markdown sitemaps for both our blog and documentation.

Here's the route handler we use to generate a markdown sitemap for blog posts:

``import { getAllBlogPosts } from '@/app/content';export const dynamic = 'force-static';export async function GET() {  const posts = await getAllBlogPosts();  const lines = posts    .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())    .map((post) => `- [${post.title}](/blog/${post.slug}.md)`);  const sitemap = `# Blog sitemap\n\n${lines.join('\n')}`;  return new Response(sitemap, {    headers: { 'Content-Type': 'text/markdown' },  });}``
Generate a markdown sitemap listing all blog posts by date

For documentation or other content with nested sections, a recursive renderer preserves the hierarchy so agents understand which pages are children of which topics:

```tsx
import { createTableOfContents, TocItem } from "@lib/content";function renderTocItems(items: TocItem[], indent = '') {  let sitemap = '';
  for (const item of items) {    sitemap += `${indent}- [${item.title}](/${item.path})\n`;    if (item.children) {      sitemap += renderTocItems(item.children, `${indent}  `);    }  }
  return sitemap;}export async function GET() {  const tableOfContents = createTableOfContents(`content`);
  const sitemap = `# Documentation sitemap\n\n${renderTocItems(tableOfContents)}`
  return new Response(sitemap, { headers: { 'Content-Type': 'text/markdown' } });}
```
Generate a hierarchical markdown sitemap for nested documentation

You can see this in action with the [Vercel documentation sitemap](https://vercel.com/docs/sitemap.md).

For agents that don't send the `Accept` header, a `link` tag in your HTML `<head>` provides an alternative discovery path:

`<link rel="alternate" type="text/markdown" title="LLM-friendly version" href="/llms.txt" />`
## [Copy link to heading](#making-your-site-agent-friendly)Making your site agent-friendly

Content negotiation, markdown sitemaps, and `link rel="alternate"` tags give agents three ways to find and consume your content efficiently. You can read this page as markdown by sending `Accept: text/markdown` to any blog or changelog URL on vercel.com, as shown in the curl example above.

For an implementation reference, see [how to serve documentation for agents](https://vercel.com/kb/guide/how-to-serve-documentation-for-agents) in our knowledge base.
