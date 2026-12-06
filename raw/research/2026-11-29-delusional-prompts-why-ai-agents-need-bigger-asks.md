---
title: 'Delusional Prompts: Why AI Agents Need Bigger Asks'
url: https://blog.manig.dev/blog/delusional-prompts-ai-coding-agents
published_at: '2026-11-29'
fetched_at: '2026-12-06T18:22:31.747187+00:00'
tier: 1
research_tag: delusional-prompting
---

Most of us talk to coding agents like nervous interns. "Can you maybe fix this one test?" Delusional prompts flip that. The idea is simple: ask your AI agent for a result that feels a little unreasonable, like making a slow page 100x faster, then check whether it got there. This weekend the phrase went viral on X, and I think it is one of the better pieces of agent advice going around, as long as you read the whole list.

## Where delusional prompts came from

On November 28, developer Lauren ([@poteto](https://x.com/poteto/status/2126754224843473374)) posted "your prompts should feel a little delusional" with four examples:

- make this 100x faster
- delete half the codebase without breaking anything
- turn every bug we've ever fixed into a property test
- find all implicit invariants, formally prove them or find counterexamples

Within about 13 hours it had passed half a million views and more than 10,000 bookmarks. [Addy Osmani added](https://x.com/addyosmani/status/2126789804600029549) that "the 10-100x more ambitious version of your goals may be more achievable with today's models than you think." Others chimed in with their own: [David K wants](https://x.com/DavidKPiano/status/2126778120820982070) every hidden state machine in his code made explicit, and the top reply, [according to one aggregator](https://nofomo.top/story/3857-write-prompts-boldly), was of course "rewrite in rust".

The idea is older than the tweet. In October, Anthropic engineering manager Felix Rieseberg wrote a [tutorial on being more ambitious with models](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/). One of his tips reads almost the same: if you need a site to load in 5 seconds instead of 10, ask for 200 milliseconds, and if the model says it is impossible, tell it the goal is very much solvable and to keep going.

## A quick example

[Jamon Holmgren shared](https://x.com/jamonholmgren/status/2126831784252051456) a perfect one. His agent proudly reported it had shaved 0.3 ms per frame, bringing the app to 68 fps. His reply: "I want ideas on how to hit 120 fps."

That is the whole trick. A small ask gets a small tweak. A big ask forces the agent to question the design: caching, rendering strategy, what can be deleted outright. Picture asking for a 10% speedup and getting a micro-optimisation, versus asking for 10x and getting "this whole loop shouldn't exist."

## The part people skip

Look at the list again. Two of the four prompts are not ambitious goals. They are safety nets. A [property-based test](https://hypothesis.readthedocs.io/en/latest/) checks a rule across many generated inputs, including edge cases you never thought of. A formal proof, or a counterexample, settles a question instead of guessing at it.

That is not an accident, and I think it is the real lesson. "Delete half the codebase" is a fun sentence and a terrible Friday afternoon, unless something can tell you nothing broke. Rieseberg says the same thing more bluntly: don't ask the model to judge itself, use an outside judge, ideally a tool the model can run.

So my rule of thumb: be wild in the goal, boring in the check. Pair every delusional ask with a benchmark, a test suite, or a proof that does not care how confident the agent sounds. Without that, you are not ambitious. You are just gambling with extra steps.

There is also a quiet human side to this. Most of us under-ask because we are anchored on what we could do by hand in a week. The agent does not share that anchor, so our modesty becomes its ceiling.

Rieseberg cites Locke and Latham, who reviewed 35 years of goal-setting research and found that people given specific, hard goals beat people told to "do your best". It turns out the same advice works on software that never sleeps. So what is the most delusional thing you could ask your agent to do this week, and what test would prove it actually did it?
