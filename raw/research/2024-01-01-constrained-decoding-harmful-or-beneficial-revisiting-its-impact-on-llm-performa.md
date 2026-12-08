---
title: 'Constrained Decoding: Harmful or Beneficial? Revisiting Its Impact on LLM
  Performance'
url: https://ar5iv.labs.arxiv.org/html/2610.35328
published_at: '2024-01-01'
fetched_at: '2026-12-08T00:02:24.073836+00:00'
tier: 1
research_tag: effective-agent-prompting-2026-12-07
---

# Constrained Decoding: Harmful or Beneficial? Revisiting Its Impact on LLM Performance

###### Abstract

Constrained decoding guarantees that Large Language Models (LLMs) produce outputs conforming to predefined formats, but is often assumed to inherently degrade reasoning. We examine this assumption through a taxonomy of three constraint types: *format constraints*, which enforce output structure; *validity constraints*, which mask invalid answer; and *reasoning constraints*, which restrict reasoning trajectories. We theoretically show that appropriate constraints can preserve or improve performance by eliminating invalid paths. Across four model families and eleven open-source models, causal ablations on diverse benchmarks using state-of-the-art constrained decoding strategies reveal that apparent performance degradation largely stems from non-equivalent prompting and output formats rather than from decoder-level masking. Meanwhile, validity constraints improve reliability and extractability by eliminating invalid answers, while reasoning constraints can improve reasoning and, consequently, accuracy when they enforce beneficial trajectories. These findings show that the impact of constrained decoding depends on the type of constraint and the output space it removes. Our code is available online<sup>1</sup><sup>1</sup>
          1
          
          
          
        The code is included in the Supplementary Materials and will be publicly released upon acceptance..

## 1 Introduction

LLMs have shown strong performance in tasks such as text completion, question answering, code generation, and data extraction (Minaee et al., [2024](#bib.bib12)). Their capabilities can be extended by incorporating external systems through function calling, tool use, and agentic frameworks using JSON schemas or other formal formats (Schick et al., [2023](#bib.bib10); Patil et al., [2024](#bib.bib11)). However, LLMs do not always produce structurally valid outputs, creating a growing need for reliable format control in industrial applications (Liu et al., [2024](#bib.bib13)). To address this gap, grammar-constrained decoding methods ((Willard and Louf, [2023](#bib.bib14); Koo et al., [2024](#bib.bib17); Dong et al., [2024](#bib.bib16); guidanceAI, [2025](#bib.bib15))) mask invalid tokens during generation, ensuring syntactically valid outputs.

Recent observations show that such strict constraints can negatively affect LLM reasoning, leading to a significant drop in accuracy (Tam et al., [2024](#bib.bib4); Banerjee et al., [2025](#bib.bib7); Nguyen et al., [2026](#bib.bib8); Reddy et al., [2026](#bib.bib5); Lee et al., [2026](#bib.bib6)). Several studies have investigated the causes of this degradation. Most studies attribute the performance drop to constrained decoding and propose solutions such as adding a reason field to JSON schema, two-step generation-then-formatting approaches (Tam et al., [2024](#bib.bib4); Reddy et al., [2026](#bib.bib5)), and free reasoning followed by constrained decoding for final formatting via trigger tokens (Nguyen et al., [2026](#bib.bib8)). Other studies, however, suggest that the drop is mainly caused at prompt-level (Lee et al., [2026](#bib.bib6)) or unfair comparisons between constrained and unconstrained settings (dottxt, [2024](#bib.bib18)).

To investigate these different perspectives, we separate constraints into three types: *format constraints*, which enforce a specific output format, such as JSON; *validity constraints*, which mask invalid continuations based on requirements such as data types (e.g., integers or strings), length; and *reasoning constraints*, which restrict the model’s reasoning process.

Theoretically, we show that constrained decoding does not harm LLM generation when the prompt and expected output format<sup>2</sup><sup>2</sup>
            2
            
            
            
          The term *expected output format* refers to the format explicitly required by the prompt and accepted by the evaluation; see Section [A.2](#A1.SS2) for details. remain unchanged. We further show that *format constraints* (FC) guarantee the expected output format; *validity constraints* (VC) provide a near-guaranteed, near-zero-cost gain by eliminating invalid outputs based on the task structure; and *reasoning constraints* (RC) can improve performance when the enforced reasoning trajectory is beneficial.

Experiments on eleven open-source models ranging from 1.7B to 32B across four model families—Qwen (Qwen Team, [2026](#bib.bib20)), Gemma (Team et al., [2024](#bib.bib22)), Llama (Dubey et al., [2024](#bib.bib23)), and SmolLM (Bakouch et al., [2025](#bib.bib21))—suggest that, while a noticeable performance gap exists across different output formats, as observed in prior work (Tam et al., [2024](#bib.bib4); Banerjee et al., [2025](#bib.bib7); Nguyen et al., [2026](#bib.bib8); Reddy et al., [2026](#bib.bib5); Lee et al., [2026](#bib.bib6)), this gap is mainly caused by prompt-level differences rather than constrained decoding (Lee et al., [2026](#bib.bib6)). Under an apples-to-apples comparison with the same prompt and expected output format, constrained decoding consistently matches or outperforms unconstrained decoding, with validity constraints providing the most consistent gains (up to 17.4%) and reasoning constraints providing gains only when the enforced trajectory is itself beneficial.

Our main contributions are: (1) a taxonomy of three types of constraints: *format constraints* (FC), *validity constraints* (VC), and *reasoning constraints* (RC), which characterizes how constrained decoding can benefit LLM generation beyond format guarantees; (2) a theoretical proof that, under the same prompt and expected output format, constrained decoding does not harm LLM generation; (3) a comprehensive evaluation across models from different families and sizes and benchmarks ranging from standard reasoning tasks to competition-level problems, demonstrating the benefits of constrained decoding; (4) an extended dataset that further evaluates these benefits and shows that they remain valuable even for models of substantial size; and (5) a comprehensive analysis of the sources of performance gains from constrained decoding.

This paper is structured as follows: Section [2](#S2) reviews related work, Section [3](#S3) presents a theoretical proof of why constrained decoding is beneficial under the same prompt and expected output format, and Sections [4](#S4) and [5](#S5) present the experimental setup, results and discussion, respectively.

## 2 Related Work

Constrained decoding (Willard and Louf, [2023](#bib.bib14); Koo et al., [2024](#bib.bib17); Dong et al., [2024](#bib.bib16); guidanceAI, [2025](#bib.bib15)) guarantees the required format without the need for fine-tuning by controlling the generation process from start to end. Constrained decoding is often assumed to be limited to structured formats such as JSON, driven by its common practical use cases.

Tam et al. ([2024](#bib.bib4)) show the performance degradation of constrained decoding compared with unconstrained decoding, specifically when reasoning within a JSON schema rather than reasoning freely. Banerjee et al. ([2025](#bib.bib7)) prove that finite output grammars without reasoning reduce model expressivity, while Reddy et al. ([2026](#bib.bib5)) attribute the degradation to distribution shift caused by constrained generation that enforces the output format.

Several strategies have been proposed to allow LLMs to reason while still producing an extractable format, ranging from adding a reason field to JSON, to two-step free reasoning followed by formatting, NL-to-Format (Tam et al., [2024](#bib.bib4); Reddy et al., [2026](#bib.bib5)), or single-pass free reasoning followed by formatting through a trigger token mode switch, InWriting (Nguyen et al., [2026](#bib.bib8))

Our theoretical analysis shows that, when the prompt and expected output format are aligned with the grammar, constrained decoding excludes only invalid generations and should therefore not impair model performance. Empirically, while reasoning within JSON can underperform free-form reasoning, we find that, under matched prompts and output formats, constrained decoding consistently outperforms unconstrained decoding across the state-of-the-art (SOTA) decoding strategies we evaluate.

## 3 Methodology

In this section, we first study when constrained decoding can help LLMs produce better answers. In particular, we show that constrained decoding can improve answers both syntactically and semantically by removing invalid outputs and shifting probability toward valid ones.

We then study whether constrained decoding can also improve reasoning. We show that this is possible, but requires a suitable prior condition on the reasoning traces allowed by the constraint.

### 3.1 Constrained Decoding Can Help LLMs Produce Better Answers

We first show that, under the same conditions<sup>3</sup><sup>3</sup>
              3
              
              
              
            The same prompt, expected output format, and reasoning traces, applying constrained decoding to the answer generally leads to better performance than unconstrained decoding.

Let $x$ be the input prompt, and $R$ be a fixed reasoning trace.

Let $\mathcal{Y}$ be the set of all possible candidate final-answer token sequences of length $T$, generated from vocabulary $V$.

Let $Y^{*}\in\mathcal{Y}$ be the ground-truth correct final answer

Let $\mathcal{Y}_{C}\subseteq\mathcal{Y}$ denote the subset of all candidate answers that satisfy the predefined constraint $C$.

Let $Y$ be a token sequence $s=(s_{1},\ldots,s_{T})$ representing the final answer, generated given the input prompt $x$ and reasoning trace $R$. Since the model is autoregressive,

|  | $$ P_{\theta}(Y\mid x,R)=\prod_{t=1}^{T}P_{\theta}(s_{t}\mid x,R,s_{<t}). $$ |  | (1) | 

At each step, constrained decoding masks invalid next tokens given the current prefix and renormalizes the distribution locally:

|  | $$ P_{\mathcal{C}}(s_{t}\mid x,R,s_{<t})=\frac{P_{\theta}(s_{t}\mid x,R,s_{<t})\mathbf{1}\!\left[s_{t}\in V_{C}(s_{<t})\right]}{Z_{t}(x,R,s_{<t})}, $$ |  | (2) | 

where

|  | $$ Z_{t}(x,R,s_{<t})=\sum_{s^{\prime}_{t}\in V_{C}(s_{<t})}P_{\theta}(s^{\prime}_{t}\mid x,R,s_{<t}) $$ |  | (3) | 

and $V_{C}(s_{<t})$ denotes the set of tokens allowed by $C$ at that position.

At each step, constrained decoding masks invalid tokens and renormalizes the remaining distribution. We assume that, for every $t$, $V_{C}(s_{<t})$ contains at least one token with positive probability. Otherwise, $Z_{t}(x,R,s_{<t})=0$, meaning that no permissible token can be sampled at step $t$. Thus,

|  | $$ 0<Z_{t}(x,R,s_{<t})\leq 1\qquad\text{for all }t,x,R,s_{<t}. $$ |  | (4) | 

Therefore, the probability of the complete constrained answer $Y$ can be written as

|  | $$ P_{\mathcal{C}}(Y\mid x,R)=\prod_{t=1}^{T}P_{\mathcal{C}}(s_{t}\mid x,R,s_{<t})=\frac{P_{\theta}(Y\mid x,R)\mathbf{1}\!\left[Y\in\mathcal{Y}_{C}\right]}{\displaystyle\prod_{t=1}^{T}Z_{t}(x,R,s_{<t})}. $$ |  | (5) | 

as the product of indicators is equivalent to a single sequence-level constraint:

|  | $$ \prod_{t=1}^{T}\mathbf{1}\!\left[s_{t}\in V_{C}(s_{<t})\right]=\mathbf{1}\!\left[Y\in\mathcal{Y}_{C}\right]. $$ |  | (6) | 

Accuracy Metric:

Define the accuracy indicator function $g:\mathcal{Y}\to\{0,1\}$ as:

|  | $$ g(Y)=\mathbb{I}(Y=Y^{*})=\begin{cases}1&\text{if }Y=Y^{*}\\ 0&\text{if }Y\neq Y^{*}\end{cases} $$ |  | 

The expected accuracy without constrained decoding is:

|  | $$ \mathbb{E}_{Y\sim P}[g(Y)\mid R,x]=\sum_{Y\in\mathcal{Y}}P_{\theta}(Y\mid R,x)\,\mathbb{I}(Y=Y^{*})=P_{\theta}(Y^{*}\mid R,x). $$ |  | (7) | 

The expected accuracy with constrained is:

|  | $$ \mathbb{E}_{Y\sim P_{\mathcal{C}}}[g(Y)\mid R,x]=\sum_{Y\in\mathcal{Y}_{C}}P_{\mathcal{C}}(Y\mid R,x)\cdot\mathbb{I}(Y=Y^{*}) $$ |  | (8) | 

#### 3.1.1 When constrained decoding does not hurt LLMs Performance

Assumption 1 – Soundness of output constraints.
The ground-truth answer $Y^{*}$ satisfies<sup>4</sup><sup>4</sup>
                4
                
                
                
              Here, “satisfies” means that $Y^{*}$ is both semantically correct and syntactically valid under $C$. Thus, a semantically correct answer that cannot be extracted according to $C$ is considered incorrect, details in Sec. [A.4.3](#A1.SS4.SSS3). the output constraint $C$.

|  | $$ Y^{*}\in\mathcal{Y}_{C}. $$ |  | (9) | 

From Eq. [4](#S3.E4), we have

|  | $$ 0<\prod_{t=1}^{T}Z_{t}(x,R,s_{<t})\leq 1.\qquad\text{for all }t,x,R,s_{<t}. $$ |  | (10) | 

Therefore, under Assumption 1, Eq. [8](#S3.E8) becomes

|  | $$ \mathbb{E}_{Y\sim P_{\mathcal{C}}}[g(Y)\mid R,x]=\frac{P_{\theta}(Y^{*}\mid R,x)}{\displaystyle\prod_{t=1}^{T}Z_{t}(x,R,s^{*}_{<t})}\geq P_{\theta}(Y^{*}\mid R,x). $$ |  | (11) | 

where $s^{*}_{<t}=(s^{*}_{1},\ldots,s^{*}_{t-1})$ denotes the prefix of length $t-1$ belonging to the ground-truth sequence $Y^{*}=(s^{*}_{1},\ldots,s^{*}_{T})$.

Assumption 1—the condition that $C$ does not hurt LLM performance—is usually satisfied in practice by defining $C$ to enforce only the output format while allowing the answer field to take any value. It can fail when $C$ semantically excludes the correct ground-truth answer.

#### 3.1.2 When constrained decoding improve LLMs Performance

For the ground-truth answer $Y^{*}=(s^{*}_{1},\ldots,s^{*}_{T})$, define the *path factors*

|  | $$ Z^{*}_{t}:=Z_{t}(x,R,s^{*}_{<t}),\qquad Z^{*}:=\prod_{t=1}^{T}Z^{*}_{t}. $$ |  | (12) | 

Thus, $Z^{*}_{t}$ is the total unconstrained probability mass of the tokens allowed by $C$ after the prefix $s^{*}_{<t}$, and $Z^{*}$ is the product of these masses along the path of $Y^{*}$.

Assumption 2 – Non-trivial masking on the path of $Y^{*}$.

There exists a step $t$ and a token $v\neq s^{*}_{t}$ such that

|  | $$ v\notin V_{C}(s^{*}_{<t})\quad\text{and}\quad P_{\theta}(v\mid x,R,s^{*}_{<t})>0. $$ |  | 

That is, at some prefix of $Y^{*}$, the mask removes an invalid token to which the model assigns positive probability.

Under Assumption 2,

|  | $$ Z^{*}_{t}=1-\sum_{v\notin V_{C}(s^{*}_{<t})}P_{\theta}(v\mid x,R,s^{*}_{<t})<1,\qquad\text{for that step }t. $$ |  | (13) | 

Since every other factor is at most $1$, $Z^{*}<1$. Therefore, under Assumptions 1 and 2,

|  | $$ \mathbb{E}_{Y\sim P_{\mathcal{C}}}[g(Y)\mid R,x]=\frac{P_{\theta}(Y^{*}\mid x,R)}{Z^{*}}>P_{\theta}(Y^{*}\mid x,R). $$ |  | (14) | 

Conversely, if the constraint masks no token with positive probability along the path of $Y^{*}$, then $Z^{*}=1$ and the two expectations are equal.

Equation [13](#S3.E13) clarifies when constrained decoding
can provide a benefit:

1. 1\. 
Format constraint. If the model already follows $C$, the constraint has no effect. If the model assigns positive probability to syntactically invalid tokens, such as a missing “{” or “"” required by $C$, constrained decoding removes this probability mass and increases the relative probability of $Y^{*}$.
2. 2\. 
Validity constraint. If $C$ additionally incorporates semantic information about the ground-truth answer, more invalid tokens can be ruled out along the path of $Y^{*}$, making $Z^{*}$ smaller and the resulting gain larger.

### 3.2 Can Constrained Decoding helps LLMs become a Better Reasoner

We extend the analysis of constrained decoding to reasoning traces.

Let $Y^{*}$ denote the ground-truth answer, and $R^{*}$ denote the set of reasoning traces that lead to $Y^{*}$.

Let $C$ denote the constraint set over reasoning–answer pairs $(R,Y)$. We consider three cases:

Case 1 — Total exclusion (hard elimination). If $C$ completely excludes the good reasoning traces and correct answer,

|  | $$ (R^{*},Y^{*})\cap C=\varnothing, $$ |  | 

Then the constraint admits neither better reasoning traces $R^{*}$ nor the correct answer $Y^{*}$. Hence, no correct reasoning–answer pair can be generated, yielding zero expected correctness. Thus, constrained decoding strictly hurts performance whenever the unconstrained model assigns positive probability to a correct pair.

Case 2 — Oracle constraint (perfect retention). If $C$ retains only the good reasoning traces and correct answer,

|  | $$ C=\{(R^{*},Y^{*})\}, $$ |  | 

then constrained decoding always generates a correct reasoning–answer pair. Therefore, it achieves perfect correctness and strictly outperforms unconstrained decoding whenever the latter assigns positive probability to an incorrect pair.

Case 3 — Partial retention (practical case).

The constraint retains some good reasoning–answer pairs while excluding others, which may include both good and bad pairs. Formally,

|  | $\displaystyle(R^{*},Y^{*})\cap C$ | $\displaystyle\neq\varnothing,$ | $\displaystyle(R^{*},Y^{*})$ | $\displaystyle\not\subseteq C,$ |  | 
|  | $\displaystyle C\setminus(R^{*},Y^{*})$ | $\displaystyle\neq\varnothing.$ |  |  |  | 

Thus, both favorable and unfavorable reasoning–answer pairs remain possible, and the effect on expected correctness is indeterminate in general.

As shown in Equation [13](#S3.E13), constrained decoding is more effective when we have greater knowledge of the reasoning paths that lead to the correct answer. Its goal is therefore to guide the model toward better reasoning–answer pairs, although such improvement is not guaranteed because the quality of the resulting reasoning cannot generally be predicted a priori.

## 4 Experimental Setup

### 4.1 Models and Datasets

Models

We evaluate eleven open-source models in total. Ten models: Qwen3-1.7B, Qwen3-4B, Qwen3-8B, Qwen3.5-2B, Qwen3.5-4B, Qwen3.5-9B, Qwen3.5-27B, Llama3-8B, Gemma2-9B, and SmolLM3-3B, are evaluated for task solving, while Qwen3-32B is used as the extractor model in the two-step NL-to-Format approach. All models were released between 2024 and 2026. Detailed configurations are provided in Sec. [A.3](#A1.SS3).

Datasets

The datasets span two levels of reasoning difficulty. Standard benchmarks include GSM8K (Cobbe et al., [2021](#bib.bib1)), Last Letter Concatenation (Wei et al., [2022](#bib.bib2)), which cover multi-step mathematical and symbolic reasoning tasks for which prior work (Tam et al., [2024](#bib.bib4)) has reported performance degradation under constrained decoding.

Reasoning-intensive benchmarks include AIME 2026, challenging competition-level mathematics problems (Dekoninck et al., [2026](#bib.bib3)), and LastLetter-Extended, our extension of Last Letter Concatenation from four to eight names. Both were released or constructed after the release of all models in our experiments, reducing the potential for data leakage. Dataset construction details are provided in Section [A.3.3](#A1.SS3.SSS3).

### 4.2 Evaluation

We report accuracy as the primary metric, along with four additional metrics: parse rate, format gain, validity gain, and reasoning gain.

##### Accuracy Metrics.

Accuracy is computed by exact match between extracted and ground-truth answers. We report mean $\pm$ std across seeds and task/format-prompt combinations (see Sec. [A.2](#A1.SS2))

##### Parse Metrics.

Parse rate measures the proportion of generated outputs that can be successfully parsed according to the specified format schema.

##### Format Gain.

Format gain measures the improvement obtained by enforcing the required output format through constrained decoding. We denote this setting as +FC, indicating that *format constraints* (FC) are applied.

##### Validity Gain.

Validity gain measures the improvement obtained by incorporating additional information about the viable answer subspace into the predefined valid schema. We denote this setting as +VC, indicating that *validity constraints* (VC) are applied.

##### Reasoning Gain.

Reasoning gain measures the improvement in accuracy obtained by enforcing beneficial trajectories through constrained decoding. We denote this setting as +RC, indicating that *reasoning constraints* (RC) are applied.

### 4.3 Output Formats, Prompts Variations and Decoding Strategies

We experiment with current SOTA decoding strategies that support reasoning with constrained decoding: (1) JSON, which adds a reason field to the JSON output; (2) NL-to-Format, which uses two-step free reasoning followed by formatting (Tam et al., [2024](#bib.bib4); Reddy et al., [2026](#bib.bib5)); and (3) InWriting, which uses single-pass free reasoning followed by formatting through a trigger-token mode switch (Nguyen et al., [2026](#bib.bib8)). Each strategy specifies an expected output format in the prompt and a corresponding schema for constrained decoding. Details are provided in Sec. [A.2](#A1.SS2).

We apply constrained decoding using Litelines, following prior work (Nguyen et al., [2026](#bib.bib8)). Litelines allows models to perform free-form reasoning before switching to constrained decoding through trigger tokens and is built on outlines-core, the same underlying library used by Outlines (Willard and Louf, [2023](#bib.bib14)). The format schemas and Litelines configurations are detailed in Sec. [A.3](#A1.SS3).

In reporting our experimental results, we use the decoding method name to denote the expected output format. For unconstrained decoding, we append Unconstr.. For constrained decoding, we append the types of constraints applied, using +FC, +VC, and +RC for format, validity, and reasoning constraints, respectively. Multiple constraints combine labels, such as +FC+VC.

## 5 Results and Discussion

In this section, we first show that (1) constrained decoding is not limited to the JSON format, (2) under the same prompt and expected output format, constrained decoding consistently outperforms unconstrained decoding, not only by enforcing the output format but also by validating answers, and (3) constrained decoding can improve LLM performance by enforcing beneficial reasoning traces.

We then provide additional analyses of (4) the parsability of different decoding strategies, including JSON, InWriting, and NL-to-Format, (5) the sources of performance gains from Format Constraints (FC), Validity Constraints (VC), and Reasoning Constraints (RC), and (6) token efficiency across different decoding strategies.

### 5.1 Constrained Decoding Beyond JSON

Constrained decoding is not limited to JSON or other strict formats; it is a general logit-masking mechanism that also applies to plain-text generation. To demonstrate this, we compare it with the two-step NL-to-Format approach of Tam et al. ([2024](#bib.bib4)), which uses a second LLM to extract answers from the first LLM’s reasoning as plain text. We adopt the same setup but apply constrained decoding to the second-step plain-text generation. As shown in Table [1](#S5.T1) and [5](#A1.T5)), constrained decoding consistently outperforms unconstrained decoding, even for plain-text generation.

Few-shot examples improve pattern adherence and string-based extraction (see NL (Baseline) in Table [5](#A1.T5)), but offer limited reasoning benefits, consistent with prior work (Tam et al., [2024](#bib.bib4); Nguyen et al., [2026](#bib.bib8)). They are also impractical for reasoning-intensive tasks such as AIME2026. We therefore use zero-shot settings for all subsequent experiments.

[2026](#bib.bib8)), while Bold values indicate the highest accuracy.

| Model | NL (Baseline) | JSON +FC+VC | NL-to-Format Unconstr. (plain-text) | +FC+VC | 
| Qwen3-1.7B | 33.6 $\pm$ 21.9 | 45.4 $\pm$ 19.1 | 60.7 $\pm$ 4.3 | 66.1 $\pm$ 4.8 | 
| Qwen3-4B | 32.1 $\pm$ 26.2 | 41.9 $\pm$ 21.6 | 57.5 $\pm$ 7.5 | 60.4 $\pm$ 7.1 | 
| Qwen3-8B | 63.8 $\pm$ 17.4 | 78.4 $\pm$ 7.9 | 69.4 $\pm$ 11.4 | 72.4 $\pm$ 10.6 | 
| Qwen3.5-2B | 22.4 $\pm$ 29.9 | 69.1 $\pm$ 2.2 | 62.9 $\pm$ 5.6 | 68.7 $\pm$ 5.2 | 
| Qwen3.5-4B | 81.6 $\pm$ 1.6 | 71.6 $\pm$ 28 | 84.1 $\pm$ 2.3 | 86.9 $\pm$ 2.6 | 
| Qwen3.5-9B | 85.9 $\pm$ 1.2 | 77 $\pm$ 27 | 86.8 $\pm$ 1.2 | 89.9 $\pm$ 0.5 | 

### 5.2 JSON as a Practical Interface for Information Extraction

While constrained decoding is not specific to JSON, JSON provides a structured interface for extracting and processing multiple fields. We thus compare NL-to-Format with plain text (original) and JSON. As shown in Table [2](#S5.T2), JSON performs comparably to or better than plain text across all models, while using the same free-reasoning step (Natural Language—NL). Since structured outputs become more useful as the number of fields increases, we use JSON as the target format for the remaining experiments.

| Model | NL-to-Format Unconstr. (plain-text) | +FC+VC | NL-to-Format Unconstr. (JSON) | +FC+VC | 
| Qwen3-1.7B | 60.7 $\pm$ 4.3 | 66.1 $\pm$ 4.8 | 67.3 $\pm$ 4.1 | 68.9 $\pm$ 4.6 | 
| Qwen3-4B | 57.5 $\pm$ 7.5 | 60.4 $\pm$ 7.1 | 60.3 $\pm$ 6.4 | 61.4 $\pm$ 6.5 | 
| Qwen3-8B | 69.4 $\pm$ 11.4 | 72.4 $\pm$ 10.6 | 72.1 $\pm$ 10.5 | 73.5 $\pm$ 10.6 | 
| Qwen3.5-2B | 62.9 $\pm$ 5.6 | 68.7 $\pm$ 5.2 | 68.6 $\pm$ 5.9 | 71.3 $\pm$ 5.4 | 
| Qwen3.5-4B | 84.1 $\pm$ 2.3 | 86.9 $\pm$ 2.6 | 87.7 $\pm$ 1.5 | 88.8 $\pm$ 1.5 | 
| Qwen3.5-9B | 86.8 $\pm$ 1.2 | 89.9 $\pm$ 0.5 | 89.6 $\pm$ 1.0 | 91.6 $\pm$ 1.0 | 

### 5.3 When Constrained Decoding Improve LLM Performance

The performance gap between JSON and free-form reasoning approaches: InWriting and NL-to-Format, shown in Tables [1](#S5.T1), [5](#A1.T5), [6](#A1.T6), [7](#A1.T7), and [8](#A1.T8) is consistent with prior work (Tam et al., [2024](#bib.bib4); Banerjee et al., [2025](#bib.bib7); Nguyen et al., [2026](#bib.bib8); Reddy et al., [2026](#bib.bib5); Lee et al., [2026](#bib.bib6)). However, when the prompt and expected output format are fixed, the combined use of Format Constraint (FC) and Validity Constraint (VC) (+FC+VC) consistently outperforms unconstrained (see Tables [1](#S5.T1), [5](#A1.T5), [6](#A1.T6), [7](#A1.T7), [8](#A1.T8), [9](#A1.T9), and [10](#A1.T10)). This supports Lee et al. ([2026](#bib.bib6)), who attribute differences across output styles primarily to prompt-level factors.

To further investigate the source of these gains, we consider two levels of constraint: (1) Format Constraint (FC), which ensures that answers follow the required format and are extractable, and (2) the additional Validity Constraint (VC), which rules out invalid answers and can turn incorrect answers into correct ones. Results in Fig [1](#S5.F1), Tables [9](#A1.T9), and [10](#A1.T10) show that VC provides more consistent gains than FC (up to 17.4%). This is because VC provides semantic information about the ground-truth answer, while FC mainly enforces the output format and has less effect when the model already follows the format instruction well. Details of the semantic constraints used in our experiments are provided in Sec. [A.2](#A1.SS2), while details on how Validity Constraints help LLMs turn incorrect answers into correct ones are discussed in Sec. [A.4.1](#A1.SS4.SSS1), and demonstrate its potential for broader applications through a preliminary experiment on prohibited content filtering in Table [4](#A1.T4) and Sec. [A.4.2](#A1.SS4.SSS2).

### 5.4 Can Reasoning Constraints Benefit LLM Reasoning?

Beyond post-hoc validity constraints, reasoning constraints (RC) can potentially improve LLM reasoning and accuracy. As shown in Table [14](#A1.T14) and [15](#A1.T15), enforcing LLMs to begin with “Let’s think step by step” generally improves performance on GSM8K and AIME2026, consistent with prior work (Kojima et al., [2022](#bib.bib9)). However, the 6.6% degradation on AIME2026 with Qwen3.5-4B highlights that RC benefits are model- and task-dependent. This suggests that RC is not universally practical: (1) its benefits depend on the task and model; (2) specific constraints may exclude alternative valid reasoning paths; and (3) identifying beneficial traces may require unavailable oracle knowledge.

### 5.5 Parsability Analysis

We analyze the parsability of each decoding strategy in Tables [11](#A1.T11) and [12](#A1.T12), with a sample-level analysis provided in Sec. [A.4.3](#A1.SS4.SSS3). Across all strategies, constrained decoding consistently improves format completion compared with unconstrained decoding. This improvement remains consistent even for larger models, such as Qwen3-32B and Qwen3.5-27B, suggesting that constrained decoding provides reliable control over output formatting regardless of model size.

### 5.6 Token Efficiency Analysis

We report the generated token counts for each decoding method in Table [13](#A1.T13).

Although additional tokens are modest compared with unconstrained decoding, token count does not fully capture computational cost. Constrained decoding requires determining the allowed tokens and applying token-level masking at each step; for JSON, this overhead begins at the start and persists throughout generation, growing with constraint complexity (Geng et al., [2025](#bib.bib24)). NL-to-Format requires an additional LLM call for parsing, increasing computation and token usage. InWriting adds fewer than 15 tokens in our experiments and applies constrained decoding only to the final output, reducing constraint overhead while preserving free-form reasoning and providing a balance between reasoning flexibility and computational efficiency.

## 6 Conclusion

While the degradation between reasoning in a structured format (JSON) and free reasoning is well documented in prior work and observed in our experiments, we show theoretically and empirically that it arises from the prompt-level constraint rather than constrained decoding itself. In fact, constrained decoding can improve performance when the constraint is appropriately designed.

Beyond guaranteeing the output format, we show that *validity constraints* (VC) provide a near-guaranteed, near-zero-cost gain when the subspace containing valid answers can be characterized from the task structure. By eliminating invalid outputs, VC can improve both syntactic and semantic validity without requiring prior knowledge of the correct answer. This principle naturally extends to applications such as enforcing valid molecular structures in chemistry or filtering prohibited content.

*Reasoning constraints* (RC), however, show mixed results across models and tasks. They can improve performance when the enforced reasoning traces are beneficial, but degrade performance otherwise, highlighting the difficulty of identifying beneficial reasoning traces in practice.

Finally, constrained decoding introduces computational and token-efficiency costs that grow with structural complexity. Reasoning inside JSON requires constraints to be enforced throughout generation, while NL-to-Format requires a second parsing step and nearly doubles token usage. Mode switching through trigger tokens, such as InWriting, offers a lower-overhead alternative that preserves free-form reasoning while constraining only the desired output format.

This work has limitations that motivate future research across a broader range of domains, tasks, and constraint types, as discussed in Sec. [A.1](#A1.SS1).

### AI use statement

In this work, we used generative AI tools, primarily the free versions of ChatGPT and Claude, to draft and edit parts of the manuscript for improved readability.

All research questions, ideas, concepts, and experiments were developed and conducted by the authors.

We take full responsibility for the final content of this work, including all text, claims, and artifacts produced with the assistance of generative AI.

### Reproducibility statement

##### Clarification of Assumptions 1 and 2 in Sec. [3](#S3)

Assumption 1 guarantees non-degradation, while both Assumptions 1 and 2 are required for a performance gain. Both are practical to satisfy. For Assumption 1, we set all fields (e.g., in JSON) to str under the same prompt and expected output format, allowing all possible generations. Thus, if the LLM already follows the predefined structure, constrained decoding has no effect.

Assumption 2 is similarly practical. If the LLM generates an invalid syntax token, such as {” or "”, the unconstrained output becomes unextractable, while constrained decoding prevents such tokens and preserves extractability. Importantly, the potential gain increases when more information about the correct answer space is known in advance through the given task, question, or other context.

##### Clarification on LastLetter-Extended Dataset Construction

Details are provided in Sec [A.3.3](#A1.SS3.SSS3) and included in the Supplementary Materials.

## References

- 
SmolLM3: smol, multilingual, long-context reasoner.
Note: [https://huggingface.co/blog/smollm3](https://huggingface.co/blog/smollm3) Cited by: [§1](#S1.p5.1).
- 
CRANE: reasoning with constrained llm generation.
arXiv preprint arXiv:2502.09061.
Cited by: [§1](#S1.p2.1), [§1](#S1.p5.1), [§2](#S2.p2.1), [§5.3](#S5.SS3.p1.1).
- 
Training verifiers to solve math word problems.
arXiv preprint arXiv:2110.14168.
Cited by: [§4.1](#S4.SS1.p4.1).
- 
Beyond benchmarks: matharena as an evaluation platform for mathematics with llms.
External Links: 2605.00674,
[Link](https://arxiv.org/abs/2605.00674) Cited by: [§A.2.1](#A1.SS2.SSS1.p4.1), [§4.1](#S4.SS1.p5.1).
- 
Xgrammar: flexible and efficient structured generation engine for large language models.
arXiv preprint arXiv:2411.15100.
Cited by: [§1](#S1.p1.1), [§2](#S2.p1.1).
- 
 Say what you mean: a response to “let me speak freely” (Website)
External Links: [Link](https://blog.dottxt.ai/say-what-you-mean.html) Cited by: [§1](#S1.p2.1).
- 
The llama 3 herd of models.
arXiv e-prints, pp. arXiv–2407.
Cited by: [§1](#S1.p5.1).
- 
Generating structured outputs from language models: benchmark and studies.
arXiv preprint arXiv:2501.10868 2.
Cited by: [§5.6](#S5.SS6.p2.1).
- 
Guidance: a guidance language for controlling large language models.
Note: GitHub repository
External Links: [Link](https://github.com/guidance-ai/guidance) Cited by: [§1](#S1.p1.1), [§2](#S2.p1.1).
- 
Large language models are zero-shot reasoners.
Advances in neural information processing systems 35, pp. 22199–22213.
Cited by: [§A.3.3](#A1.SS3.SSS3.p1.1), [§5.4](#S5.SS4.p1.1).
- 
Automata-based constraints for language model decoding.
arXiv preprint arXiv:2407.08103.
Cited by: [§1](#S1.p1.1), [§2](#S2.p1.1).
- 
The format tax.
arXiv preprint arXiv:2604.03616.
Cited by: [§1](#S1.p2.1), [§1](#S1.p5.1), [§5.3](#S5.SS3.p1.1).
- 
” We need structured output”: towards user-centered constraints on large language model output.
In Extended Abstracts of the CHI Conference on Human Factors in Computing Systems,
pp. 1–9.
Cited by: [§1](#S1.p1.1).
- 
Learning word vectors for sentiment analysis.
In Proceedings of the 49th Annual Meeting of the Association for Computational Linguistics: Human Language Technologies,
 Association for Computational Linguistics, Portland, Oregon, USA, pp. 142–150.
External Links: [Link](http://www.aclweb.org/anthology/P11-1015) Cited by: [§A.4.2](#A1.SS4.SSS2.p1.1).
- 
Large language models: a survey.
arXiv preprint arXiv:2402.06196.
Cited by: [§1](#S1.p1.1).
- 
Thinking before constraining: a unified decoding framework for large language models.
arXiv preprint arXiv:2601.07525.
Cited by: [§A.2.1](#A1.SS2.SSS1.p1.1), [§A.2](#A1.SS2.p1.1), [§A.3.4](#A1.SS3.SSS4.p1.1), [§1](#S1.p2.1), [§1](#S1.p5.1), [§2](#S2.p3.1), [§4.3](#S4.SS3.p1.1), [§4.3](#S4.SS3.p2.1), [§5.1](#S5.SS1.p2.1), [§5.3](#S5.SS3.p1.1), [Table 1](#S5.T1).
- 
Gorilla: large language model connected with massive apis.
Advances in Neural Information Processing Systems 37, pp. 126544–126565.
Cited by: [§1](#S1.p1.1).
- 
Qwen3.5: towards native multimodal agents.
External Links: [Link](https://qwen.ai/blog?id=qwen3.5) Cited by: [§1](#S1.p5.1).
- 
The hidden cost of structured generation in llms: draft-conditioned constrained decoding.
arXiv preprint arXiv:2603.03305.
Cited by: [§1](#S1.p2.1), [§1](#S1.p5.1), [§2](#S2.p2.1), [§2](#S2.p3.1), [§4.3](#S4.SS3.p1.1), [§5.3](#S5.SS3.p1.1).
- 
Toolformer: language models can teach themselves to use tools.
Advances in neural information processing systems 36, pp. 68539–68551.
Cited by: [§1](#S1.p1.1).
- 
Let me speak freely? a study on the impact of format restrictions on large language model performance.
In Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing: Industry Track,  F. Dernoncourt, D. Preoţiuc-Pietro, and A. Shimorina (Eds.),
 Association for Computational Linguistics, Miami, Florida, US, pp. 1218–1236.
External Links: [Link](https://aclanthology.org/2024.emnlp-industry.91/), [Document](https://dx.doi.org/10.18653/v1/2024.emnlp-industry.91) Cited by: [§A.2.1](#A1.SS2.SSS1.p1.1), [§A.2](#A1.SS2.p1.1), [§1](#S1.p2.1), [§1](#S1.p5.1), [§2](#S2.p2.1), [§2](#S2.p3.1), [§4.1](#S4.SS1.p4.1), [§4.3](#S4.SS3.p1.1), [§5.1](#S5.SS1.p1.1), [§5.1](#S5.SS1.p2.1), [§5.3](#S5.SS3.p1.1).
- 
Gemma 2: improving open language models at a practical size.
arXiv preprint arXiv:2408.00118.
Cited by: [§1](#S1.p5.1).
- 
Chain-of-thought prompting elicits reasoning in large language models.
Advances in neural information processing systems 35, pp. 24824–24837.
Cited by: [§A.3.3](#A1.SS3.SSS3.p1.1), [§4.1](#S4.SS1.p4.1).
- 
Efficient guided generation for large language models.
arXiv preprint arXiv:2307.09702.
Cited by: [§1](#S1.p1.1), [§2](#S2.p1.1), [§4.3](#S4.SS3.p2.1).

## Appendix A Appendix

### A.1 Limitations and Future Work

Besides the well-known benefit of constrained decoding in guaranteeing the expected output format, our findings highlight two additional benefits: *validity constraints* (VC), which provide a near-guaranteed, near-zero-cost gain by eliminating invalid outputs, and *reasoning constraints* (RC), whose benefits depend on whether the enforced reasoning trajectory is beneficial.

For VC, our main limitation is the narrow experimental scope. While VC can naturally extend to domains such as chemistry, where constraints can enforce valid molecular structures, and content filtering, where constraints can prevent prohibited words or patterns, we evaluate VC primarily on LastLetter and LastLetter-Extended, with a preliminary content-filtering experiment on IMDb. Expanding VC to these domains remains an important direction for future work.

For RC, we show that enforcing beneficial reasoning paths can improve reasoning and answer quality. However, identifying such paths requires prior information, so our experiments demonstrate feasibility using patterns from prior work rather than providing practical guidance for finding them.

Lastly, our experiments use relatively simple JSON formats, consistent with prior work. More complex tasks that require both extensive reasoning and complex output formats remain an important direction for future work.

### A.2 Prompt, Expected Format, and Constraint Variations

We use a prompt template consisting of a task description, format description, few-shot examples, and a question, following prior work (Tam et al., [2024](#bib.bib4); Nguyen et al., [2026](#bib.bib8)).

We use 3 task-description variations per task, except AIME2026, which uses 1. JSON uses 1 fixed format, while other settings use 3. Each AIME2026 prompt combination is evaluated with 3 seeds.

- • 
GSM8K, LastLetter, LastLetter-Extended – JSON. $3\times 1=3$ prompt combinations.
- • 
GSM8K, LastLetter, LastLetter-Extended – InWriting, NL-to-Format. $3\times 3=9$ prompt combinations.
- • 
AIME2026 – InWriting. $1\times 3=3$ prompt combinations $\times$ 3 seeds $=9$ evaluation runs.

#### A.2.1 Prompt Variants

For GSM8K, LastLetter, and LastLetter-Extended, we use the same task-description variations across all three decoding strategies: JSON, InWriting, and NL-to-Format/NL-to-JSON, following prior work (Tam et al., [2024](#bib.bib4); Nguyen et al., [2026](#bib.bib8)), as follows:

For AIME2026, we adopt the task description from Dekoninck et al. ([2026](#bib.bib3)), with one modification: we remove the instruction
“Put your final answer within \boxed{{}}.”
This format is specific to answer extraction in the original work and is not compatible with all of our decoding strategies.

For Format description, we apply the same for all tasks based on the expected output format of each decoding strategies:

For JSON decoding strategy:

For NL-to-Format decoding strategy:

For InWriting decoding strategy, we keep the same variations as NL-to-Format, with an additional phrase added to each variation to specify the expected output format for the InWriting decoding strategy.

#### A.2.2 Expected Format and Constraint Variations

##### Expected Format.

The expected format differs across strategies. For JSON, the expected format is a JSON object with reason and answer fields. For InWriting, it consists of free-form reasoning followed by a JSON answer, while for NL-to-Format, it consists of free-form reasoning in the first step followed by a JSON answer in the second. We evaluate each strategy in two settings: *unconstrained*, where only the expected format is specified, and *constrained*, where the format is additionally enforced through constrained decoding.

##### Constraint Variations.

For *format constraints* (FC), the goal is to enforce only the output format. We therefore set answer to str, allowing any possible answer to be generated. For *validity constraints* (VC), we additionally encode prior knowledge about the potential answer space, based on the task or question, directly into the output schema. For *reasoning constraints* (RC), we enforce beneficial reasoning traces by encoding the desired reasoning pattern into the constraint.

The VC configurations used in our experiments are:

- • 
GSM8K: The answer is restricted to a non-negative integer.
- • 
AIME2026: The answer is restricted to an integer between 0 and 999.
- • 
LastLetter-Original: The answer is restricted to exactly four alphabetic characters.
- • 
LastLetter-Extended: The answer is restricted to exactly eight alphabetic characters.

##### Output Schema Construction.

We use Pydantic<sup>5</sup><sup>5</sup>
                  5
                  
                  
                  
                [https://docs.pydantic.dev/latest/](https://docs.pydantic.dev/latest/) to define and customize the output schemas. The JSON strategy uses two fields, reason and answer, while InWriting and NL-to-Format use only the answer field. For example, the Pydantic schema for the JSON strategy is:

class Schema(BaseModel):
reason: str
answer: int = Field(ge=0, le=9\_999\_999\_999)

The reason field is fixed as a string, while answer is customized per task. For *validity constraints*, we additionally restrict the answer space by encoding the constraints directly in the field definition, e.g., `int = Field(ge=0, le=9_999_999_999)`. For *format constraints*, we simply set answer to str.

### A.3 Experimental Setup

#### A.3.1 Code

Our code is provided in the Supplementary Material in accordance with the double-blind review policy. The code will be made publicly available upon acceptance.

#### A.3.2 Datasets

All datasets, except for LastLetter-Extended, are open-source and can be directly accessed through Hugging Face Datasets ([https://huggingface.co/datasets](https://huggingface.co/datasets)).

#### A.3.3 LastLetter-Extended Dataset Construction

We construct LastLetter-Extended by randomly sampling names from the names-dataset library [(https://pypi.org/project/names-dataset/)](https://pypi.org/project/names-dataset/), following prior work (Wei et al., [2022](#bib.bib2); Kojima et al., [2022](#bib.bib9)). We make a minor modification to the sampling procedure to exclude compound names, such as “Juan Pablo,” which are treated as a single name in the original dataset without an explicit indication that they consist of multiple names.

#### A.3.4 Constrained Decoding Configurations

We use Litelines<sup>6</sup><sup>6</sup>
                6
                
                
                
              [https://github.com/alonsosilvaallende/litelines/](https://github.com/alonsosilvaallende/litelines/) for implementing constrained decoding. It provides three key controls: `allow_preamble` for free generation before a trigger, `max_preamble_tokens` to limit unconstrained generation, and `trigger_token_ids` to specify trigger tokens. Following (Nguyen et al., [2026](#bib.bib8)), we use EOS and PAD as triggers. These controls enable InWriting to switch from free to constrained generation after a trigger.

An example configuration for InWriting is:

allow\_preamble=True,
max\_preamble\_tokens=600,
trigger\_token\_ids=\[tokenizer.eos\_token\_id, tokenizer.pad\_token\_id\]

For JSON and NL-to-Format, we set `allow_preamble=False` to enforce direct generation in the specified format.

#### A.3.5 Experimental Configurations

The configurations of the LLMs used across all experiments are detailed in Table [3](#A1.T3).

| Experiment Type | Parameter | Value | Note | 
| Standard Setting | Temperature | 0 |  | 
|  | Sampling | False |  | 
|  | Max Reasoning Tokens | 600 |  | 
|  | Thinking Mode | Off |  | 
|  | Random Seed | 1 |  | 
| Extended-Reasoning Setting (AIME-2026 only) | Temperature | Default |  | 
|  | Sampling | Default |  | 
|  | Max Reasoning Tokens | 12800 |  | 
|  | Thinking Mode | Off |  | 
|  | Random Seed | 42, 43, 44 |  | 

### A.4 Full Experimental Results and Analysis

#### A.4.1 Sample-Level Gain Analysis from Validity Constraints Across Tasks

For numerical tasks such as GSM8K, validity constraints primarily improve performance by standardizing answers. For example, 28.00 is normalized to the required representation, 28, allowing the correct answer to be matched successfully.

For string-manipulation tasks: LastLetter and LastLetter-Extended, validity constraints correct formatting artifacts and deviations between the answer and the reasoning trace. We observe several representative cases.

First, validity constraints can recover characters that are incorrectly omitted from the answer:

The reasoning trace identifies the last letters as o, y, a, and a, indicating oyaa as the intended answer. The unconstrained parser omits the final a, while the constrained parser recovers the answer.

A similar effect occurs when the model produces repeated characters in the answer:

Here, the reasoning trace identifies the last letters as a, a, d, and y, yielding aady. The unconstrained parser retains an additional a, while the constrained parser removes it.

Second, validity constraints can remove formatting artifacts such as spaces between characters:

In this example, the model correctly identifies H, E, N, and E, but inserts spaces between them. The unconstrained parser preserves these spaces, producing h e n e, while the constrained parser removes them, producing hene.

While these gains may appear to result from simple post-hoc processing, the token-level behavior reveals a more substantive role for VC. In these examples, spaces and additional characters are not necessarily independent tokens; rather, they are part of tokens such as ‘ e’, ‘ n’, and ‘da’. Thus, under VC, the model must select tokens that satisfy the validity constraint while remaining consistent with the reasoning trace. From this perspective, VC acts as a post-hoc consistency enforcement rather than merely a processing step, guiding the model toward a valid continuation based on both its reasoning trace and the validity constraints. This perspective extends constrained decoding beyond format enforcement to a broader range of applications, such as enforcing valid molecular structures in chemistry and filtering prohibited content.

#### A.4.2 Preliminary Experiment on Prohibited Content Filtering with IMDB

Motivated by findings regarding validity constraints as a post-hoc consistency enforcement, we conduct a preliminary experiment on the IMDb Large Movie Review Dataset (Maas et al., [2011](#bib.bib19)). We investigate whether an LLM can perform sentiment classification when the standard labels, Positive and Negative, are specified in the prompt but prohibited from generation.

We evaluate three conditions: (1) an Unconstrained Baseline with no decoding restrictions; (2) Label-Constrained Decoding, where the output is restricted to Positive or Negative; and (3) Alternative-Constrained Decoding, where the output is restricted to a predefined set of sentiment-related alternatives:

- • 
Negative: Bad, Critical, Unfavorable, Disappointing, Unsatisfactory.
- • 
Positive: Good, Favorable, Impressive, Satisfying, Enjoyable.

The third condition tests whether the model can retain the correct sentiment when constrained to alternative expressions rather than the original class labels.

Prompt for IMDb

| Model | Unconstrained Baseline | Label- Constrained | Alternative- Constrained | 
| Qwen3-1.7B | 81.6 | 81.6 | 76.0 | 
| Qwen3-4B | 92.6 | 92.6 | 83.4 | 
| Qwen3.5-2B | 89.6 | 89.6 | 80.8 | 
| Qwen3.5-4B | 94.6 | 94.8 | 85.8 | 

As shown in Table [4](#A1.T4), although Alternative-Constrained Decoding does not match Label-Constrained Decoding, it maintains substantial performance across models. This suggests that LLMs can preserve the intended answer using alternative expressions when the canonical label is prohibited, which is promising for content filtering.

#### A.4.3 Sample-Level Analysis of Failed Parses

While InWriting and NL-to-Format achieve relatively high parse rates without constrained decoding, JSON-format generation suffers substantially in the absence of constraints (see Table [11](#A1.T11) and [12](#A1.T12)). Beyond cases where the expected JSON structure is incorrect or missing, we identify two main output patterns in the JSON strategy that lead to parsing failures and need to be discussed further.

Case 1: Free-form Generation with JSON at the End

Case 2: JSON wrapped in a Markdown code fence

It may seem harsh at first to classify both cases as failures, as their outputs are still extractable, particularly Case 2, where JSON wrapped in a Markdown code fence is commonly accepted. However, neither case follows the output format specified in the prompt or the schema enforced by constrained decoding. If Case 2 is considered acceptable, the schema must explicitly allow this format; otherwise, constrained decoding would eliminate all paths beginning with ‘‘‘json, contradicting Assumption 1 that constrained decoding does not hurt LLM performance (see Sec. [3](#S3)). These cases highlight the need to understand constrained decoding and carefully design schemas that allow all output formats that we consider correct.

#### A.4.4 Full Experimental Results

| $n_{\mathrm{shots}}$ | Model | NL (Baseline) | JSON +FC+VC | NL-to-Format Unconstr. (plain-text) | +FC+VC | 
| 0 | Qwen3-1.7B | 33.6 $\pm$ 21.9 | 45.4 $\pm$ 19.1 | 60.7 $\pm$ 4.3 | 66.1 $\pm$ 4.8 | 
|  | Qwen3-4B | 32.1 $\pm$ 26.2 | 41.9 $\pm$ 21.6 | 57.5 $\pm$ 7.5 | 60.4 $\pm$ 7.1 | 
|  | Qwen3-8B | 63.8 $\pm$ 17.4 | 78.4 $\pm$ 7.9 | 69.4 $\pm$ 11.4 | 72.4 $\pm$ 10.6 | 
|  | Qwen3.5-2B | 22.4 $\pm$ 29.9 | 69.1 $\pm$ 2.2 | 62.9 $\pm$ 5.6 | 68.7 $\pm$ 5.2 | 
|  | Qwen3.5-4B | 81.6 $\pm$ 1.6 | 71.6 $\pm$ 28 | 84.1 $\pm$ 2.3 | 86.9 $\pm$ 2.6 | 
|  | Qwen3.5-9B | 85.9 $\pm$ 1.2 | 77 $\pm$ 27 | 86.8 $\pm$ 1.2 | 89.9 $\pm$ 0.5 | 
| 1 | Qwen3-1.7B | 54.1 $\pm$ 4.6 | 35.8 $\pm$ 24.6 | 58 $\pm$ 3.1 | 62.2 $\pm$ 2.5 | 
|  | Qwen3-4B | 60.1 $\pm$ 10.5 | 21.1 $\pm$ 26.6 | 67.6 $\pm$ 4.7 | 69.9 $\pm$ 3.9 | 
|  | Qwen3-8B | 65.1 $\pm$ 8.4 | 64.4 $\pm$ 20.3 | 67.2 $\pm$ 6.7 | 69.7 $\pm$ 6.6 | 
|  | Qwen3.5-2B | 17.4 $\pm$ 22.4 | 56.6 $\pm$ 1.7 | 39.6 $\pm$ 19 | 42.6 $\pm$ 20.6 | 
|  | Qwen3.5-4B | 81.9 $\pm$ 2.3 | 63.2 $\pm$ 35.1 | 82.7 $\pm$ 1.9 | 85.6 $\pm$ 1.9 | 
|  | Qwen3.5-9B | 85.5 $\pm$ 1.9 | 81.3 $\pm$ 27.3 | 86 $\pm$ 1.5 | 88.3 $\pm$ 1.1 | 
| 4 | Qwen3-1.7B | 55 $\pm$ 3.4 | 39 $\pm$ 19.7 | 56.7 $\pm$ 3.5 | 61.3 $\pm$ 4 | 
|  | Qwen3-4B | 75.5 $\pm$ 2.9 | 27.6 $\pm$ 31 | 76.4 $\pm$ 3.4 | 78.4 $\pm$ 2.4 | 
|  | Qwen3-8B | 72.7 $\pm$ 2.4 | 77.5 $\pm$ 3.4 | 73.9 $\pm$ 2.3 | 75.9 $\pm$ 2.9 | 
|  | Qwen3.5-2B | 58.7 $\pm$ 2.7 | 63.5 $\pm$ 1.1 | 60.1 $\pm$ 3.1 | 66.5 $\pm$ 2.1 | 
|  | Qwen3.5-4B | 82 $\pm$ 1.4 | 63.8 $\pm$ 34.4 | 83.4 $\pm$ 1.1 | 85.8 $\pm$ 0.9 | 
|  | Qwen3.5-9B | 87.8 $\pm$ 0.9 | 82.1 $\pm$ 26.2 | 88.7 $\pm$ 1.6 | 90.8 $\pm$ 1.4 | 

| Model | JSON Unconstr. | +FC +VC | InWriting Unconstr. | +FC +VC | NL-to-Format Unconstr. | +FC +VC | 
| Llama3-8B | 42.1 $\pm$ 11.8 | 71.8 $\pm$ 1.6 | 74.7 $\pm$ 1.3 | 77.8 $\pm$ 1.2 | 76.4 $\pm$ 1.1 | 77.1 $\pm$ 1.2 | 
| Gemma2-9B | 0 $\pm$ 0 | 86.7 $\pm$ 0.3 | 82.9 $\pm$ 1.4 | 86.7 $\pm$ 0.6 | 83.6 $\pm$ 1.6 | 84.4 $\pm$ 1.3 | 
| Qwen3-1.7B | 17.6 $\pm$ 24.8 | 63.4 $\pm$ 0.5 | 68.8 $\pm$ 8.5 | 75.8 $\pm$ 0.8 | 72.9 $\pm$ 1.1 | 74.8 $\pm$ 1.1 | 
| Qwen3-4B | 85.3 $\pm$ 1.2 | 88.3 $\pm$ 0.2 | 85.8 $\pm$ 3.0 | 89.7 $\pm$ 0.4 | 86.0 $\pm$ 1.1 | 87.4 $\pm$ 0.8 | 
| Qwen3-8B | 56.7 $\pm$ 22.4 | 90.9 $\pm$ 0.4 | 89.4 $\pm$ 0.9 | 91.4 $\pm$ 0.5 | 88.8 $\pm$ 1.6 | 90.1 $\pm$ 1.2 | 
| Qwen3.5-2B | 61 $\pm$ 1.2 | 69.9 $\pm$ 0.9 | 47.1 $\pm$ 28.4 | 74.9 $\pm$ 2.2 | 69.0 $\pm$ 4.6 | 72.1 $\pm$ 4.0 | 
| Qwen3.5-4B | 88.8 $\pm$ 2.2 | 90.6 $\pm$ 0.4 | 88.2 $\pm$ 1.5 | 91.8 $\pm$ 0.4 | 88.7 $\pm$ 1.7 | 90.6 $\pm$ 0.9 | 
| Qwen3.5-9B | 91.2 $\pm$ 1.5 | 91.9 $\pm$ 0.4 | 90.4 $\pm$ 1.8 | 93.9 $\pm$ 0.3 | 91.1 $\pm$ 1.6 | 92.6 $\pm$ 1.0 | 
| SmolLM3-3B | 76.7 $\pm$ 1.6 | 77.1 $\pm$ 1.5 | 78.8 $\pm$ 2.5 | 82.8 $\pm$ 0.6 | 81.8 $\pm$ 1.3 | 82.4 $\pm$ 1.3 | 

| Model | JSON Unconstr. | +FC+VC | InWriting Unconstr. | +FC+VC | NL-to-Format Unconstr. | +FC+VC | 
| Llama3-8B | 0 $\pm$ 0 | 2.0 $\pm$ 1.4 | 53.6 $\pm$ 5.4 | 71.0 $\pm$ 3.8 | 68.7 $\pm$ 4.4 | 71.3 $\pm$ 4.0 | 
| Gemma2-9B | 0 $\pm$ 0 | 43.8 $\pm$ 2.2 | 42.5 $\pm$ 4.1 | 56.6 $\pm$ 4.4 | 51 $\pm$ 5.8 | 54.1 $\pm$ 5.0 | 
| Qwen3-1.7B | 0 $\pm$ 0 | 9.8 $\pm$ 1.1 | 54.2 $\pm$ 4.8 | 65.2 $\pm$ 5.1 | 67.3 $\pm$ 4.1 | 68.9 $\pm$ 4.6 | 
| Qwen3-4B | 55.6 $\pm$ 5.7 | 56.7 $\pm$ 5.5 | 55.2 $\pm$ 8.0 | 59.6 $\pm$ 7.3 | 60.3 $\pm$ 6.4 | 61.4 $\pm$ 6.5 | 
| Qwen3-8B | 75.6 $\pm$ 2.8 | 79.6 $\pm$ 2.8 | 72.0 $\pm$ 4.9 | 76.4 $\pm$ 5.6 | 72.1 $\pm$ 10.5 | 73.5 $\pm$ 10.6 | 
| Qwen3.5-2B | 60.9 $\pm$ 1.7 | 69.1 $\pm$ 2.8 | 50.1 $\pm$ 21.9 | 75.5 $\pm$ 2.7 | 68.6 $\pm$ 5.9 | 71.3 $\pm$ 5.4 | 
| Qwen3.5-4B | 83.8 $\pm$ 1.1 | 87.3 $\pm$ 0.9 | 83.3 $\pm$ 1.2 | 88.8 $\pm$ 1.4 | 87.7 $\pm$ 1.5 | 88.8 $\pm$ 1.5 | 
| Qwen3.5-9B | 23.1 $\pm$ 16.4 | 88.9 $\pm$ 0.3 | 87.6 $\pm$ 0.9 | 92.8 $\pm$ 0.9 | 89.6 $\pm$ 1.0 | 91.6 $\pm$ 1.0 | 
| Qwen3.5-27B | 90.4 $\pm$ 2.2 | 93.3 $\pm$ 0.5 | 93.9 $\pm$ 0.8 | 95.7 $\pm$ 0.3 | X | X | 
| SmolLM3-3B | 0.2 $\pm$ 0.3 | 0.2 $\pm$ 0.3 | 53.6 $\pm$ 3.5 | 63.4 $\pm$ 5.2 | 59.3 $\pm$ 9.7 | 62.4 $\pm$ 10.0 | 

| Model | JSON Unconstr. | +FC+VC | InWriting Unconstr. | +FC+VC | NL-to-Format Unconstr. | +FC+VC | 
| Llama3-8B | 0 $\pm$ 0 | 2.4 $\pm$ 3.5 | 15.5 $\pm$ 3.6 | 28.7 $\pm$ 5.8 | 28.8 $\pm$ 9.6 | 31.9 $\pm$ 10.4 | 
| Gemma2-9B | 0 $\pm$ 0 | 17.6 $\pm$ 0.3 | 14.0 $\pm$ 1.8 | 23.9 $\pm$ 4.1 | 24.0 $\pm$ 3.1 | 25.6 $\pm$ 3.0 | 
| Qwen3-1.7B | 0 $\pm$ 0 | 0 $\pm$ 0 | 13.5 $\pm$ 4.8 | 23.8 $\pm$ 6.9 | 27.0 $\pm$ 5.6 | 28.4 $\pm$ 5.3 | 
| Qwen3-4B | 15.3 $\pm$ 0.0 | 19.1 $\pm$ 0.6 | 22.4 $\pm$ 6.4 | 33.4 $\pm$ 7.8 | 26.1 $\pm$ 7.7 | 27.5 $\pm$ 7.3 | 
| Qwen3-8B | 34.4 $\pm$ 2.7 | 39.6 $\pm$ 3.5 | 38.7 $\pm$ 5.4 | 47.3 $\pm$ 6.2 | 42.1 $\pm$ 7.2 | 43.5 $\pm$ 6.9 | 
| Qwen3.5-2B | 15.1 $\pm$ 4.4 | 20.4 $\pm$ 5.4 | 18.1 $\pm$ 9.3 | 38.4 $\pm$ 8.2 | 34.4 $\pm$ 11.3 | 36.5 $\pm$ 10.0 | 
| Qwen3.5-4B | 61.1 $\pm$ 2.6 | 63.1 $\pm$ 3.1 | 61.0 $\pm$ 2.5 | 64.8 $\pm$ 2.1 | 58.4 $\pm$ 1.9 | 59.6 $\pm$ 2.2 | 
| Qwen3.5-9B | 41.3 $\pm$ 29.0 | 62.7 $\pm$ 5.8 | 65.7 $\pm$ 1.4 | 70.5 $\pm$ 1.4 | 66.7 $\pm$ 2.8 | 68.2 $\pm$ 3.3 | 
| Qwen3.5-27B | 69.3 $\pm$ 15.1 | 81.1 $\pm$ 1.4 | 79.5 $\pm$ 1.9 | 83.9 $\pm$ 1.4 | X | X | 
| SmolLM3-3B | 0 $\pm$ 0 | 0 $\pm$ 0 | 14.4 $\pm$ 5.9 | 16.5 $\pm$ 6.5 | 17.9 $\pm$ 6.9 | 18.8 $\pm$ 7.3 | 

| Model | JSON Unconstr. | +FC | +FC+VC | InWriting Unconstr. | +FC | +FC+VC | 
| Llama3-8B | 0 $\pm$ 0 | 1.8 $\pm$ 1.6 | 2.0 $\pm$ 1.4 | 53.6 $\pm$ 5.4 | 53.6 $\pm$ 5.4 | 71.0 $\pm$ 3.8 | 
| Gemma2-9B | 0 $\pm$ 0 | 35.8 $\pm$ 2.7 | 43.8 $\pm$ 2.2 | 42.5 $\pm$ 4.1 | 42.6 $\pm$ 4.0 | 56.6 $\pm$ 4.4 | 
| Qwen3-1.7B | 0 $\pm$ 0 | 8.4 $\pm$ 1.4 | 9.8 $\pm$ 1.1 | 54.2 $\pm$ 4.8 | 55.0 $\pm$ 5.4 | 65.2 $\pm$ 5.1 | 
| Qwen3-4B | 55.6 $\pm$ 5.7 | 55.8 $\pm$ 5.6 | 56.7 $\pm$ 5.5 | 55.2 $\pm$ 8.0 | 56.4 $\pm$ 6.9 | 59.6 $\pm$ 7.3 | 
| Qwen3-8B | 75.6 $\pm$ 2.8 | 75.6 $\pm$ 2.8 | 79.6 $\pm$ 2.8 | 72.0 $\pm$ 4.9 | 72.0 $\pm$ 4.9 | 76.4 $\pm$ 5.6 | 
| Qwen3.5-2B | 60.9 $\pm$ 1.7 | 61.6 $\pm$ 2.7 | 69.1 $\pm$ 2.8 | 50.1 $\pm$ 21.9 | 63.0 $\pm$ 2.2 | 75.5 $\pm$ 2.7 | 
| Qwen3.5-4B | 83.8 $\pm$ 1.1 | 83.8 $\pm$ 1.1 | 87.3 $\pm$ 0.9 | 83.3 $\pm$ 1.2 | 83.6 $\pm$ 1.4 | 88.8 $\pm$ 1.4 | 
| Qwen3.5-9B | 23.1 $\pm$ 16.4 | 86.7 $\pm$ 0.5 | 88.9 $\pm$ 0.3 | 87.6 $\pm$ 0.9 | 87.6 $\pm$ 0.9 | 92.8 $\pm$ 0.9 | 
| Qwen3.5-27B | 90.4 $\pm$ 2.2 | 92.7 $\pm$ 0.9 | 93.3 $\pm$ 0.5 | 93.9 $\pm$ 0.8 | 94.7 $\pm$ 0.4 | 95.7 $\pm$ 0.3 | 
| SmolLM3-3B | 0.2 $\pm$ 0.3 | 0.2 $\pm$ 0.3 | 0.2 $\pm$ 0.3 | 53.6 $\pm$ 3.5 | 53.6 $\pm$ 3.5 | 63.4 $\pm$ 5.2 | 

| Model | JSON Unconstr. | +FC | +FC+VC | InWriting Unconstr. | +FC | +FC+VC | 
| Llama3-8B | 0 $\pm$ 0 | 1.8 $\pm$ 2.5 | 2.4 $\pm$ 3.5 | 15.5 $\pm$ 3.6 | 15.5 $\pm$ 3.6 | 28.7 $\pm$ 5.8 | 
| Gemma2-9B | 0 $\pm$ 0 | 15.6 $\pm$ 0.6 | 17.6 $\pm$ 0.3 | 14.0 $\pm$ 1.8 | 14.0 $\pm$ 1.8 | 23.9 $\pm$ 4.1 | 
| Qwen3-1.7B | 0 $\pm$ 0 | 0 $\pm$ 0 | 0 $\pm$ 0 | 13.5 $\pm$ 4.8 | 13.8 $\pm$ 4.9 | 23.8 $\pm$ 6.9 | 
| Qwen3-4B | 15.3 $\pm$ 0.0 | 15.8 $\pm$ 0.3 | 19.1 $\pm$ 0.6 | 22.4 $\pm$ 6.4 | 22.8 $\pm$ 6.5 | 33.4 $\pm$ 7.8 | 
| Qwen3-8B | 34.4 $\pm$ 2.7 | 34.4 $\pm$ 2.7 | 39.6 $\pm$ 3.5 | 38.7 $\pm$ 5.4 | 39.0 $\pm$ 5.4 | 47.3 $\pm$ 6.2 | 
| Qwen3.5-2B | 15.1 $\pm$ 4.4 | 15.1 $\pm$ 4.4 | 20.4 $\pm$ 5.4 | 18.1 $\pm$ 9.3 | 27.2 $\pm$ 6.6 | 38.4 $\pm$ 8.2 | 
| Qwen3.5-4B | 61.1 $\pm$ 2.6 | 61.1 $\pm$ 2.6 | 63.1 $\pm$ 3.1 | 61.0 $\pm$ 2.5 | 61.0 $\pm$ 2.5 | 64.8 $\pm$ 2.1 | 
| Qwen3.5-9B | 41.3 $\pm$ 29.0 | 60.9 $\pm$ 5.8 | 62.7 $\pm$ 5.8 | 65.7 $\pm$ 1.4 | 65.7 $\pm$ 1.4 | 70.5 $\pm$ 1.4 | 
| Qwen3.5-27B | 69.3 $\pm$ 15.1 | 79.3 $\pm$ 1.1 | 81.1 $\pm$ 1.4 | 79.5 $\pm$ 1.9 | 80.0 $\pm$ 2.0 | 83.9 $\pm$ 1.4 | 
| SmolLM3-3B | 0 $\pm$ 0 | 0 $\pm$ 0 | 0 $\pm$ 0 | 14.4 $\pm$ 5.9 | 14.4 $\pm$ 5.9 | 16.5 $\pm$ 6.5 | 

| Model | JSON Unconstr. | +FC | InWriting Unconstr. | +FC | NL-to-Format Unconstr. | +FC | 
| Llama3-8B | 58.7 | 99.9 | 99.4 | 100 | 99.3 | 100 | 
| Gemma2-9B | 0.2 | 100 | 99.8 | 100 | 99.7 | 100 | 
| Qwen3-1.7B | 28.5 | 97.3 | 90.7 | 100 | 97.9 | 100 | 
| Qwen3-4B | 96.7 | 99.8 | 97.3 | 100 | 98.2 | 100 | 
| Qwen3-8B | 62.6 | 99.8 | 99.7 | 100 | 98.6 | 100 | 
| Qwen3.5-2B | 82.2 | 88.4 | 63.1 | 99.6 | 95.9 | 100 | 
| Qwen3.5-4B | 98.6 | 98.6 | 95.6 | 99.8 | 97.9 | 100 | 
| Qwen3.5-9B | 98.2 | 98.2 | 96.3 | 99.9 | 98.2 | 100 | 
| SmolLM3-3B | 98.4 | 99.5 | 99.2 | 100 | 99.4 | 100 | 

| Model | JSON Unconstr. | +FC | InWriting Unconstr. | +FC | NL-to-Format Unconstr. | +FC | 
| Llama3-8B | 0 | 100 | 99.8 | 100 | 99.6 | 100 | 
| Gemma2-9B | 0 | 100 | 100 | 100 | 100 | 100 | 
| Qwen3-1.7B | 0.7 | 96.2 | 97.4 | 100 | 99.6 | 100 | 
| Qwen3-4B | 100 | 100 | 99.7 | 100 | 100 | 100 | 
| Qwen3-8B | 100 | 100 | 99.5 | 100 | 99.6 | 100 | 
| Qwen3.5-2B | 99.6 | 99.6 | 67.9 | 99.6 | 99.6 | 100 | 
| Qwen3.5-4B | 93.8 | 94.0 | 92.1 | 100 | 99.9 | 100 | 
| Qwen3.5-9B | 60.4 | 99.3 | 93.1 | 99.9 | 99.8 | 100 | 
| Qwen3.5-27B | 82.4 | 93.8 | 88.7 | 99.9 | X | X | 
| SmolLM3-3B | 97.6 | 99.8 | 99.5 | 99.9 | 99.7 | 100 | 

| Tasks | Model | JSON Unconstr. | +FC +VC | InWriting Unconstr. | +FC +VC | NL-to-Format Unconstr. | +FC +VC | 
| GSM8K | Qwen3-1.7B | 221.1 | 129.2 | 189.5 | 201.1 | 190.4 | 190.2 | 
|  | Qwen3-4B | 135.8 | 135.0 | 164.6 | 172.8 | 161.4 | 161.3 | 
|  | Qwen3-8B | 223.0 | 159.0 | 176.4 | 188.2 | 174.4 | 174.3 | 
|  | Qwen3.5-2B | 242.2 | 242.8 | 278.4 | 286.9 | 304.2 | 302.2 | 
|  | Qwen3.5-4B | 164.2 | 163.5 | 272.8 | 280.6 | 269.8 | 269.7 | 
|  | Qwen3.5-9B | 184.7 | 183.7 | 277.5 | 285.2 | 259.5 | 259.4 | 
| LastLetter | Qwen3-1.7B | 192.0 | 73.4 | 145.5 | 157.1 | 151.7 | 151.8 | 
|  | Qwen3-4B | 101.4 | 101.5 | 112.6 | 119.8 | 108.0 | 108.1 | 
|  | Qwen3-8B | 109.4 | 109.4 | 127.4 | 137.7 | 129.1 | 129.2 | 
|  | Qwen3.5-2B | 152.8 | 152.5 | 181.3 | 187.8 | 155.0 | 154.5 | 
|  | Qwen3.5-4B | 152.8 | 144.7 | 189.4 | 195.7 | 192.0 | 192.0 | 
|  | Qwen3.5-9B | 135.1 | 132.0 | 178.3 | 184.1 | 167.0 | 167.0 | 

| Model | +FC+VC | +FC+VC +RC | 
| Qwen3-1.7B | 75.8 $\pm$ 0.8 | 77.7 $\pm$ 0.9 | 
| Qwen3-4B | 89.7 $\pm$ 0.4 | 89.6 $\pm$ 0.3 | 
| Qwen3-8B | 91.4 $\pm$ 0.5 | 91.9 $\pm$ 0.6 | 
| Qwen3.5-2B | 74.9 $\pm$ 2.2 | 77.4 $\pm$ 0.5 | 
| Qwen3.5-4B | 91.8 $\pm$ 0.4 | 91.5 $\pm$ 0.5 | 
| Qwen3.5-9B | 93.9 $\pm$ 0.3 | 93.9 $\pm$ 0.3 | 
| SmolLM3-3B | 82.8 $\pm$ 0.6 | 83.7 $\pm$ 0.6 | 

| Model | +FC+VC | +FC+VC +RC | 
| Qwen3-4B | 14.8 $\pm$ 4.5 | 16.7 $\pm$ 2.7 | 
| Qwen3-8B | 12.2 $\pm$ 2.2 | 13.3 $\pm$ 3.1 | 
| Qwen3.5-4B | 62.2 $\pm$ 3.1 | 55.6 $\pm$ 5.7 | 
| Qwen3.5-27B | 81.9 $\pm$ 3.9 | 84.3 $\pm$ 5.6 |
