---
title: 'XGrammar: Flexible and Efficient Structured Generation Engine for Large Language
  Models'
url: https://arxiv.org/abs/2411.15100
published_at: '2024-11-22'
fetched_at: '2026-12-08T00:01:51.972751+00:00'
tier: 1
research_tag: effective-agent-prompting-2026-12-07
---

# Computer Science > Computation and Language

\[Submitted on 22 Nov 2024 ([v1](https://arxiv.org/abs/2411.15100v1)), last revised 12 May 2025 (this version, v3)\]

# Title:XGrammar: Flexible and Efficient Structured Generation Engine for Large Language Models

[View PDF](/pdf/2411.15100)

[HTML (experimental)](https://arxiv.org/html/2411.15100v3)

> Abstract:The applications of LLM Agents are becoming increasingly complex and diverse, leading to a high demand for structured outputs that can be parsed into code, structured function calls, and embodied agent commands. These developments bring significant demands for structured generation in LLM inference. Context-free grammar is a flexible approach to enable structured generation via constrained decoding. However, executing context-free grammar requires going through several stack states over all tokens in vocabulary during runtime, bringing non-negligible overhead for structured generation. In this paper, we propose XGrammar, a flexible and efficient structure generation engine for large language models. XGrammar accelerates context-free grammar execution by dividing the vocabulary into context-independent tokens that can be prechecked and context-dependent tokens that need to be interpreted during runtime. We further build transformations to expand the grammar context and reduce the number of context-independent tokens. Additionally, we build an efficient persistent stack to accelerate the context-dependent token checks. Finally, we co-design the grammar engine with LLM inference engine to overlap grammar computation with GPU executions. Evaluation results show that XGrammar can achieve up to 100x speedup over existing solutions. Combined with an LLM inference engine, it can generate near-zero overhead structure generation in end-to-end low-LLM serving.

## Submission history

From: Yixin Dong \[
[view email](/show-email/a9d70a6f/2411.15100)\]

**[\[v1\]](/abs/2411.15100v1)**Fri, 22 Nov 2024 18:01:37 UTC (527 KB)

**[\[v2\]](/abs/2411.15100v2)**Wed, 27 Nov 2024 18:59:28 UTC (531 KB)

**\[v3\]**Mon, 12 May 2025 08:20:08 UTC (460 KB)

### Additional Features

### Current browse context:

cs.CL

### References & Citations

Loading...

# Bibliographic and Citation Tools

Bibliographic Explorer *([What is the Explorer?](https://info.arxiv.org/labs/showcase.html#arxiv-bibliographic-explorer))*

Connected Papers *([What is Connected Papers?](https://www.connectedpapers.com/about))*

Litmaps *([What is Litmaps?](https://www.litmaps.co/))*

scite Smart Citations *([What are Smart Citations?](https://www.scite.ai/))*

# Code, Data and Media Associated with this Article

alphaXiv *([What is alphaXiv?](https://alphaxiv.org/))*

CatalyzeX Code Finder for Papers *([What is CatalyzeX?](https://www.catalyzex.com))*

DagsHub *([What is DagsHub?](https://dagshub.com/))*

Gotit.pub *([What is GotitPub?](http://gotit.pub/faq))*

Hugging Face *([What is Huggingface?](https://huggingface.co/huggingface))*

ScienceCast *([What is ScienceCast?](https://sciencecast.org/welcome))*

# Demos

# Recommenders and Search Tools

Influence Flower *([What are Influence Flowers?](https://influencemap.cmlab.dev/))*

CORE Recommender *([What is CORE?](https://core.ac.uk/services/recommender))*

# arXivLabs: experimental projects with community collaborators

arXivLabs is a framework that allows collaborators to develop and share new arXiv features directly on our website.

Both individuals and organizations that work with arXivLabs have embraced and accepted our values of openness, community, excellence, and user data privacy. arXiv is committed to these values and only works with partners that adhere to them.

Have an idea for a project that will add value for arXiv's community? [**Learn more about arXivLabs**](https://info.arxiv.org/labs/index.html).
