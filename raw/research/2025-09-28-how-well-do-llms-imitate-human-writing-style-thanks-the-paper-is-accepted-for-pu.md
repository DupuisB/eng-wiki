---
title: 'How Well Do LLMs Imitate Human Writing Style? Thanks: The paper is accepted
  for publication at IEEE UEMCON 2025. More at https://github.com/rajeshjnu2006/writing-style-uemcon2025'
url: https://arxiv.org/html/2509.24930v1
published_at: '2025-09-28'
fetched_at: '2026-11-30T19:05:06.802316+00:00'
tier: 1
research_tag: prose-style
---

# How Well Do LLMs Imitate Human Writing Style? Thanks: The paper is accepted for publication at IEEE UEMCON 2025. 

More at https://github.com/rajeshjnu2006/writing-style-uemcon2025

###### Abstract

Large language models (LLMs) can generate fluent text, but their ability to replicate the distinctive style of a specific human author remains unclear. We present a fast, training-free framework for authorship verification and style imitation analysis. The method integrates TF-IDF character n-grams with transformer embeddings and classifies text pairs through empirical distance distributions, eliminating the need for supervised training or threshold tuning. It achieves $97.5\%$ accuracy on academic essays and $94.5\%$ in cross-domain evaluation, while reducing training time by $91.8\%$ and memory usage by $59\%$ relative to parameter-based baselines. Using this framework, we evaluate five LLMs from three separate families (Llama, Qwen, Mixtral) across four prompting strategies: zero-shot, one-shot, few-shot, and text completion. Results show that the prompting strategy has a more substantial influence on style fidelity than model size: few-shot prompting yields up to $23.5$x higher style-matching accuracy than zero-shot, and completion prompting reaches $99.9\%$ agreement with the original author’s style. Crucially, high-fidelity imitation does not imply human-like unpredictability: human essays average a perplexity of $29.5$, whereas matched LLM outputs average only $15.2$. These findings demonstrate that stylistic fidelity and statistical detectability are separable, establishing a reproducible basis for future work in authorship modeling, detection, and identity-conditioned generation.

###### Index Terms:

Authorship verification, LLM Style Imitation, Prompt Engineering
## I Introduction

Large language models (LLMs) now generate text that is fluent, coherent, and adaptable across a wide range of domains \[[1](#bib.bib1)\]. Their ability to mimic style and tone creates both opportunities and risks. Personalized generation can enhance education, accessibility, and creativity; however, the same ability also threatens authorship integrity in scholarly work, fuels misinformation, and complicates forensic investigations. These tensions motivate a central question: can an LLM reproduce the stylistic fingerprint of a human author while remaining statistically detectable as machine-generated?

Style imitation goes beyond topical accuracy. It involves recurring author-specific cues such as consistent sentence length, characteristic punctuation habits (for example, heavy use of semicolons), lexical preferences, or syntactic constructions. These signals form the basis of stylometry and authorship analysis, which have long been applied in forensics, plagiarism detection, and literary studies \[[2](#bib.bib2), [3](#bib.bib3)\]. Parallel to this, a separate line of work addresses machine-generated text detection using perplexity \[[4](#bib.bib4), [5](#bib.bib5)\], fine-tuned classifiers, and watermarking methods \[[6](#bib.bib6)\]. However, detectors often fail across domains, and humans themselves frequently misclassify LLM text as human-authored \[[1](#bib.bib1)\].

These two literatures—stylometry and text detection—have rarely been combined. Stylometry focuses on distinguishing among human authors, whereas detection targets the boundary between human and machine-generated texts. Recent work suggests that these perspectives can converge: LLM detection may be framed as an authorship verification problem rather than a pure attribution problem \[[7](#bib.bib7)\]. Yet, what is missing is a reproducible, model-agnostic framework that directly quantifies how closely LLM-generated text matches a target author’s style and relates this fidelity to detectability.

This study aims to fill that gap. We pursue four research questions:
$q_{1}$: How can we design a reproducible and scalable protocol that quantifies stylistic similarity between human-authored and LLM-generated texts without subjective judgments or task-specific training?
$q_{2}$: How do different LLMs and prompting strategies compare in style imitation fidelity under matched experimental conditions?
$q_{3}$: Does high-fidelity imitation also yield human-like unpredictability, or do generated texts remain statistically identifiable as synthetic \[[6](#bib.bib6), [5](#bib.bib5)\]?
$q_{4}$: What verifier design enables efficient, large-scale experimentation on commodity hardware while preserving accuracy across domains \[[8](#bib.bib8)\]? We answer these questions with four contributions:

- • 
First, we present a reproducible framework for measuring LLM style imitation accuracy ($q_{1}$). The framework is training-free and model-agnostic, combining TF–IDF character n-grams with transformer embeddings \[[9](#bib.bib9), [10](#bib.bib10)\]. It scales to thousands of text pairs, avoids threshold tuning, and situates comparisons within intra- and inter-author distributions.
- • 
Second, we conduct a comparative evaluation of LLMs and prompting strategies ($q_{2}$). Using the framework, we benchmark two Llama variants \[[11](#bib.bib11), [12](#bib.bib12)\], two Qwen variants \[[13](#bib.bib13)\], and one Mixtral model \[[14](#bib.bib14)\] across zero-shot, one-shot, few-shot, and text-completion prompts. The results show that the prompting strategy has a greater impact on stylistic fidelity than model size, with few-shot and completion settings achieving nearly perfect matches.
- • 
Third, we analyze AI detectability in high-fidelity imitation scenarios ($q_{3}$). Although LLM outputs can closely reproduce human style, they remain statistically more regular than human text. Across $1,000$ essays, human-authored text averaged a perplexity of $29.5$, compared to $15.1$ for LLM outputs, confirming that stylistic fidelity and statistical detectability are separable.
- • 
Finally, we introduce a lightweight, training-free authorship verifier ($q_{4}$). The verifier constructs in under five seconds, reduces memory use by about 60 percent compared to supervised pipelines, and integrates interpretable stylometric features with contextual embeddings, enabling efficient and scalable experimentation.

The rest of the paper is organized as follows. Section §[II](#S2) related work; §[III](#S3) describes data, features, the distribution-based verifier, metrics, and prompting protocols; §[IV](#S4) reports verification, imitation, completion, and detectability results; followed by discussion on the results in §[V](#S5), with §[VI](#S6) listing limitations and §[VII](#S7) concluding the paper.

## II Related Work

Authorship analysis has a long history in computational linguistics, traditionally framed as attribution (assigning text to one of several candidate authors) or verification (deciding whether two texts come from the same author) \[[15](#bib.bib15), [2](#bib.bib2)\]. Early approaches relied on stylometric features such as character and word n-grams, function word frequencies, punctuation habits, and syntactic patterns \[[3](#bib.bib3), [16](#bib.bib16), [17](#bib.bib17), [18](#bib.bib18)\]. These cues capture unconscious linguistic choices and have proven effective in forensics and plagiarism detection. More recent work has explored neural approaches, ranging from syntactic recurrent networks \[[19](#bib.bib19)\] to convolutional classifiers for script style \[[20](#bib.bib20)\], BERT-based fine-tuning \[[21](#bib.bib21)\], attention-based similarity learning \[[22](#bib.bib22)\], and vector-difference methods designed for open-world verification \[[23](#bib.bib23)\]. Shared evaluation campaigns such as Plagiarism Analysis, Authorship Identification, and Near-Duplicate Detection (PAN) have further standardized authorship verification benchmarks and highlighted the continued utility of character n-grams in combination with deep contextual embeddings \[[8](#bib.bib8)\].

In parallel, a growing literature examines the detection of machine-generated text. Early efforts focused on statistical metrics, such as perplexity \[[4](#bib.bib4), [5](#bib.bib5)\], with later work introducing curvature-based detectors, including DetectGPT \[[6](#bib.bib6)\]. Empirical studies confirm that perplexity remains a strong signal, with human text averaging substantially higher unpredictability than model outputs \[[24](#bib.bib24)\]. A recent survey consolidates these developments, emphasizing both the necessity and limitations of current LLM detection methods \[[1](#bib.bib1)\]. Importantly, detection and authorship verification share methodological ground: both seek to quantify stylistic distinctiveness, but differ in whether the boundary of interest is between humans or between humans and machines.

With the advent of LLMs, a new body of work has begun to ask whether LLMs themselves can perform authorship tasks or reliably imitate writing styles. Studies have shown that prompting alone can guide models toward reproducing an individual’s stylistic cues \[[25](#bib.bib25), [26](#bib.bib26)\], though performance varies sharply with prompt design. Hung et al. \[[27](#bib.bib27)\] demonstrated that prompting LLMs can yield competitive results for authorship verification, while Hu et al. \[[28](#bib.bib28)\] proposed instruction fine-tuning to improve robustness further. Huang et al. \[[29](#bib.bib29)\] investigated whether LLMs can act as verifiers of authorship, and Scius-Bertrand et al. \[[30](#bib.bib30)\] extended prompt-based evaluations to document classification, highlighting the general methodological relevance of zero- and few-shot prompting strategies. Beyond individual case studies, Bevendorff et al. \[[7](#bib.bib7)\] argued that LLM detection itself may be best framed as an authorship verification problem rather than as pure attribution, unifying two previously separate lines of research.

Taken together, prior work has advanced authorship modeling, machine-generated text detection, and LLM prompting strategies, but each in isolation. What remains missing is a systematic and reproducible framework that directly measures how closely LLM outputs match a target author’s style and how this fidelity interacts with detectability. Our work addresses this gap by combining stylometric verification techniques with LLM evaluation under controlled prompting conditions.

## III Materials and methods

### III-A Protocol overview

As summarized in Fig. [1](#S2.F1), our framework is a training-free authorship verification pipeline.
The method integrates two complementary feature streams: shallow stylistic cues from TF–IDF character $n$-grams and dense contextual embeddings from a transformer encoder.
Pairwise texts are projected into these representations and compared using cosine distance, a metric chosen for its robustness across text length regimes.
The resulting distances are not passed into a parameterized classifier, but rather stored in empirical distributions of same-author and different-author pairs.
Classification is then performed by non-parametric comparison against these distributions, thereby avoiding the need for hand-tuned thresholds or model training.

Beyond the core verifier, the pipeline is extended to evaluate the capacity of large language models (LLMs) to imitate authorial style. We test style fidelity under four prompting conditions: zero-shot, one-shot, few-shot, and text-completion. Finally, we assess whether such generated texts remain statistically distinguishable from human writing by applying a perplexity-based detector. Together, these components form a complete experimental protocol for style-based authorship verification and imitation analysis.

### III-B Datasets and preprocessing

In Fig. [1](#S2.F1), the pipeline begins with textual input, which is drawn from two complementary corpora.

Corpora:
For same-domain evaluation, we utilize the IvyPanda Essay corpus \[[31](#bib.bib31)\], which contains approximately 128,000 academic essays.
For cross-domain evaluation, we utilize the EssayForum dataset \[[32](#bib.bib32)\], which comprises conversational-style essays. This combination enables us to test both domain-consistent verification (academic–academic) and cross-domain robustness (academic–conversational).

Cleaning pipeline:
Before entering the feature extraction modules of Fig. [1](#S2.F1), all texts are subjected to a deterministic filtering process designed to remove noise and artifacts.
The criteria are: length greater than $500$ words; fewer than 10% numeric characters; fewer than $5\%$ misspelled tokens flagged by Pyspellchecker \[[33](#bib.bib33)\] after lowercasing and punctuation stripping; no single token type exceeding $10\%$ frequency; fewer than $5\%$ non-punctuation symbols (e.g., \*, %, $); and removal of paratextual content such as headers, footers, page numbers, and bibliographies.
After filtering, the IvyPanda set yielded $94,942$ essays (mean length $1,561$ words), split $60/40$ into construction and evaluation partitions. The EssayForum set, after filtering, contributed $7,711$ items.

Pair construction and materialization:
To generate pairs as depicted in Fig. [1](#S2.F1) ("Text 1" and "Text 2" inputs), each essay was segmented into two non-adjacent $500$-word blocks (first and last).
This segmentation reduces topical adjacency and encourages reliance on stylistic cues.
All segments were encoded once into embeddings and stored, preventing repeated encoder calls during experiments. Balanced pair sets were then created: $100,000$ construction pairs ($50k$ positive, $50k$ negative), $50,000$ same-domain evaluation pairs ($25k/25k$), and $10,000$ cross-domain pairs ($5k/5k$).

As shown later in Fig. [2](#S3.F2), performance remains stable across text lengths from $200$ to over $1000$ words, confirming that the preprocessing pipeline preserves stylistic signals while discarding irrelevant noise.

### III-C Feature representations and distance

Once the corpora are preprocessed and segmented, Fig. [1](#S2.F1) illustrates that each input passes through two complementary feature extraction branches: one based on surface-level $n$-grams and the other on contextual embeddings. Their outputs are then compared within the distance module.

Character $n$-grams (TF–IDF)
The left-hand feature branch in Fig. [1](#S2.F1) captures shallow stylistic cues using character $n$-grams, a feature set consistently successful in PAN authorship competitions \[[3](#bib.bib3), [8](#bib.bib8)\].
From the entire training corpus, we extract the top $10^{4}$ character $3\textendash 5$ grams and represent each document as a sparse TF–IDF vector $\mathbf{v}_{d}\in\mathbb{R}^{10^{4}}$:

|  | $$ \text{tfidf}(g,d)=\frac{f(g,d)}{\|d\|}\cdot\log\!\left(\frac{N}{\|\{d^{\prime}\in\mathcal{D}:g\in d^{\prime}\}\|}\right), $$ |  | 

where $f(g,d)$ is the frequency of $n$-gram $g$ in document $d$, $|d|$ is the total character count, and $N$ is the corpus size. This representation encodes frequency-based regularities such as punctuation patterns, repeated substrings, and orthographic habits, providing a surface-level lens on style.

Transformer embeddings
In parallel, the right-hand branch in Fig. [1](#S2.F1) derives dense contextual representations using the transformer encoder all-MiniLM-L6-v2 \[[9](#bib.bib9), [10](#bib.bib10)\].
Given a sequence of tokens $(w_{1},\ldots,w_{T})$, the model produces hidden states $\mathbf{h}_{i}\in\mathbb{R}^{384}$, which are aggregated by mean pooling:

|  | $$ \mathbf{e}_{t}=\frac{1}{T}\sum_{i=1}^{T}\mathbf{h}_{i}. $$ |  | 

These embeddings implicitly encode authorial markers such as syntax preferences, lexical rhythm, and functional word usage \[[21](#bib.bib21)\].
Together with TF–IDF vectors, they provide complementary views: one explicit and frequency-based, the other implicit and distributional.

Cosine vs. Euclidean distance
As illustrated in the central “Distance Computation” module of Fig. [1](#S2.F1), the two feature representations are compared using a similarity function.
We tested cosine distance.

|  | $$ d_{\text{cos}}(\mathbf{x},\mathbf{y})=1-\frac{\mathbf{x}\cdot\mathbf{y}}{\\|\mathbf{x}\\|\\|\mathbf{y}\\|}, $$ |  | 

against Euclidean distance

|  | $$ d_{\text{eucl}}(\mathbf{x},\mathbf{y})=\\|\mathbf{x}-\mathbf{y}\\|_{2}. $$ |  | 

Experiments across five length regimes ($50$–$1000+$ words) demonstrated that cosine similarity consistently yields sharper separation between same- and different-author pairs (Fig. [2](#S3.F2)). This robustness arises because the cosine function normalizes for vector magnitude, thereby mitigating biases from text length and frequency scaling. Accordingly, cosine distance was adopted as the standard metric throughout the framework.

### III-D Training-free distribution verifier

After pairwise distances are computed, Fig. [1](#S2.F1) shows that they feed into the distribution-based verification module.
Instead of training a classifier with learnable parameters, the verifier stores empirical distance distributions for same-author and different-author pairs, enabling classification without thresholds or gradient updates.

#### III-D1 Construction

During construction, distances are computed for all labeled training pairs. Formally, for $(t_{i},t_{j})\in\mathcal{P}^{+}$ (same-author) and $(t_{i},t_{j})\in\mathcal{P}^{-}$ (different-author), we calculate:

|  | $$ d_{ij}=d_{\text{cos}}(\mathbf{e}_{t_{i}},\mathbf{e}_{t_{j}}). $$ |  | 

These values populate two empirical distributions:

|  | $\displaystyle\mathcal{D}^{+}$ | $\displaystyle=\{d_{ij}:(t_{i},t_{j})\in\mathcal{P}^{+}\},$ |  | 
|  | $\displaystyle\mathcal{D}^{-}$ | $\displaystyle=\{d_{ij}:(t_{i},t_{j})\in\mathcal{P}^{-}\}.$ |  | 

As indicated by the saved distances block in Fig. [1](#S2.F1), this step produces reference baselines against which all test pairs are later compared.
No weights, thresholds, or parameter updates are learned.

#### III-D2 Decision rule and confidence

During inference, a test pair $(t_{a},t_{b})$ yields distance $d^{*}$.
As shown in the “Nonparametric Similarity Classifier” block of Fig. [1](#S2.F1), the verifier evaluates:

|  | $$ S=\Pr_{\delta\sim\mathcal{D}^{+}}[\delta>d^{*}],\qquad D=\Pr_{\delta\sim\mathcal{D}^{-}}[\delta<d^{*}]. $$ |  | 

The rule is simple: if $S>D$, classify as same-author; otherwise, different-author. A confidence score quantifies the separation:

|  | $$ \text{Confidence}=\frac{\|S-D\|}{\max(S,D)}. $$ |  | 

This measure reflects how decisively the test distance lies within one distribution rather than the other.

#### III-D3 Relation to nonparametrics and ablation

This design generalizes nonparametric classifiers such as $k$-NN \[[34](#bib.bib34)\].
However, instead of local neighborhood voting, it leverages global distance distributions, eliminating hyperparameters such as $k$ or threshold tuning.
Ablation experiments confirm the value of this approach: a handcrafted 16-feature Siamese network built on spaCy \[[35](#bib.bib35)\] achieved only $57\%$ accuracy, whereas the distributional verifier—driven by TF–IDF $n$-grams and transformer embeddings (Fig. [1](#S2.F1), dual feature inputs)—achieved substantially higher performance.

### III-E LLM Style imitation setup

Beyond human-authored corpora, Fig. [1](#S2.F1) illustrates a second pathway where large language models (LLMs) generate candidate texts, which are then fed into the same feature-extraction and verification pipeline. This component evaluates whether modern LLMs can replicate an individual author’s style closely enough to deceive the distribution-based verifier.

#### III-E1 Models and common prompt preamble

We selected five LLMs from three different families: Llama-$3.3$-$70$B-Instruct \[[11](#bib.bib11)\], Llama-$4$-Scout-$17$B-$16$E-Instruct \[[12](#bib.bib12)\], Mixtral $8$x$7$B \[[14](#bib.bib14)\], Qwen $2.5$ $14$B Instruct \[[36](#bib.bib36)\], and Qwen $2.5$ $32$B Instruct \[[36](#bib.bib36)\].
These models differ in scale, architecture, and generation, allowing us to test a diverse set of LLMs and determine universal trends.
To standardize outputs, every experiment included the same preamble in the system prompt:

> “Output only the requested content. No prefaces, disclaimers, or explanations.”

This prevented models from adding meta-text and ensured compatibility with the pipeline in Fig. [1](#S2.F1), where synthetic outputs enter the same feature branches (TF–IDF and transformer embeddings) as human texts.

#### III-E2 Prompting conditions

We tested four prompting conditions, each designed to separate style imitation from topical overlap:

- • 
Zero-shot: the model receives only a statistical profile of the target author (syntax counts, punctuation ratios, common bigrams). It generates a $300-500$ word essay on any topic, relying solely on style-level cues.
- • 
One-shot: the model is given a single longest paragraph from the target author as an anchor. It is explicitly instructed to write on a different topic, ensuring that imitation cannot be achieved through simple topical continuation.
- • 
Few-shot: the two longest paragraphs are supplied as anchors. This richer context allows models to form a clearer stylistic template.
- • 
Completion: Each human essay is split in half by length. The model is asked to continue the first half with a passage of similar length, without repetition or explicit reference to the original passage. This scenario reflects realistic use cases for co-writing or auto-completion.

For each condition, $1,000$ held-out authors were sampled per model. The generated texts were stored and subsequently fed through the same verification pipeline (Fig. [1](#S2.F1), "Text $1$" and "Text $2$" inputs).
This design ensured that comparisons between human and machine-authored essays were performed under the same feature and decision rules described in §[III-C](#S3.SS3) and §[III-D](#S3.SS4).

### III-F Evaluation metrics

Let $\{(x_{i},y_{i})\}_{i=1}^{n}$ denote the test set, where $x_{i}$ is a pair of texts and $y_{i}\in\{0,1\}$ is the ground-truth label ($1=$ same-author, $0=$ different-author). The verifier outputs a predicted label $\hat{y}_{i}$ and a confidence score $s_{i}\in[0,1]$.

Accuracy: Accuracy is the proportion of test pairs for which the predicted label matches the ground truth:

|  | $$ \text{Acc}=\frac{1}{n}\sum_{i=1}^{n}\mathbb{1}[\hat{y}_{i}=y_{i}], $$ |  | 

where $\mathbb{1}[\cdot]$ is the indicator function, equal to $1$ if the condition holds and $0$ otherwise. This corresponds to the fraction of correctly identified pairs, whether same-author (true positives) or different-author (true negatives).

ROC AUC: Let $\mathcal{S}^{+}=\{s_{i}:y_{i}=1\}$ be the confidence scores for same-author pairs and $\mathcal{S}^{-}=\{s_{i}:y_{i}=0\}$ the scores for different-author pairs. For a decision threshold $\tau\in[0,1]$, the true positive rate (TPR) and false positive rate (FPR) are

|  | $\displaystyle\text{TPR}(\tau)$ | $\displaystyle=\frac{\|\{s\in\mathcal{S}^{+}:s\geq\tau\}\|}{\|\mathcal{S}^{+}\|},$ |  | 
|  | $\displaystyle\text{FPR}(\tau)$ | $\displaystyle=\frac{\|\{s\in\mathcal{S}^{-}:s\geq\tau\}\|}{\|\mathcal{S}^{-}\|}.$ |  | 

The ROC curve plots TPR against FPR as $\tau$ varies. The area under the curve (AUC) is

|  | $$ \text{AUC}=\Pr(s^{+}>s^{-}),\quad s^{+}\sim\mathcal{S}^{+},\;s^{-}\sim\mathcal{S}^{-}, $$ |  | 

which is the probability that a randomly chosen same-author pair receives a higher confidence score than a randomly chosen different-author pair. In this setting, AUC quantifies how well the verifier distinguishes genuine stylistic matches from non-matches, including LLM-generated imitations.

Confusion matrix: The verifier’s predictions can be summarized as follows:

|  | $$ \begin{array}[]{c\|c\|c}&\text{Pred.\ Same}&\text{Pred.\ Diff.}\\ \hline\cr\text{Actual Same}&\text{TP}&\text{FN}\\ \text{Actual Diff.}&\text{FP}&\text{TN}\end{array} $$ |  | 

Formally and in context:

|  | $$ \text{TP}=\|\{i:y_{i}=1,\hat{y}_{i}=1\}\| $$ |  | 

(same-author pairs correctly identified as same; e.g., two human essays or a human essay with its LLM continuation),

|  | $$ \text{TN}=\|\{i:y_{i}=0,\hat{y}_{i}=0\}\| $$ |  | 

(different-author pairs correctly identified as different; e.g., two humans or a human and unrelated LLM output),

|  | $$ \text{FP}=\|\{i:y_{i}=0,\hat{y}_{i}=1\}\| $$ |  | 

(different-author pairs misclassified as the same; overestimation of stylistic similarity, e.g., an LLM imitation mistaken for the author),

|  | $$ \text{FN}=\|\{i:y_{i}=1,\hat{y}_{i}=0\}\| $$ |  | 

(same-author pairs misclassified as different; underestimation of genuine stylistic consistency).

McNemar’s test: This test evaluates whether two systems (e.g., TF–IDF vs. transformer embeddings) show a significant difference in verification accuracy.

Formally, let $A(x_{i})$ and $B(x_{i})$ denote the predictions of two systems on input pair $x_{i}$ with ground truth $y_{i}$:

|  | $$ n_{01}=\|\{i:A(x_{i})\neq y_{i},\;B(x_{i})=y_{i}\}\| $$ |  | 

(pairs misclassified by $A$ but correctly classified by $B$),

|  | $$ n_{10}=\|\{i:A(x_{i})=y_{i},\;B(x_{i})\neq y_{i}\}\| $$ |  | 

(pairs correctly classified by $A$ but misclassified by $B$).

The McNemar statistic is

|  | $$ \chi^{2}=\frac{(\|n_{01}-n_{10}\|-1)^{2}}{n_{01}+n_{10}}, $$ |  | 

which follows a $\chi^{2}$ distribution with one degree of freedom under the null hypothesis of no performance difference. A significant result ($p<0.05$) indicates that one system captures authorial style more faithfully than the other.

Verifier confidence:
For a test pair with distance $d^{*}$, let $\mathcal{D}^{+}$ and $\mathcal{D}^{-}$ denote the empirical distributions of same-author and different-author distances (§[III-D](#S3.SS4)). We compute

|  | $$ S(d^{*})=\Pr_{\delta\sim\mathcal{D}^{+}}[\delta>d^{*}] $$ |  | 

(prob. that $d^{*}$ is closer to the same-author distribution),

|  | $$ D(d^{*})=\Pr_{\delta\sim\mathcal{D}^{-}}[\delta<d^{*}] $$ |  | 

(prob. that $d^{*}$ is closer to the different-author distrib).

The decision rule is

|  | $$ \hat{y}=\begin{cases}1&\text{if }S(d^{*})>D(d^{*})\quad\text{(predicted same-author)}\\ 0&\text{otherwise}\quad\text{(predicted different-author)}\end{cases} $$ |  | 

with confidence score

|  | $$ \text{Conf}(d^{*})=\frac{\|S(d^{*})-D(d^{*})\|}{\max(S(d^{*}),D(d^{*}))}. $$ |  | 

This scalar quantifies how decisively the test distance aligns with one distribution. High values indicate a clear separation (the pair is well inside one distribution), while low values reflect overlap or ambiguity. In practice, this measures how strongly the verifier supports its decision about whether an LLM output matches or deviates from a human author’s style.

## IV Results

### IV-A Authorship verification results

The distribution-based verifier achieved consistently strong results across both same-domain (IvyPanda) and cross-domain (EssayForum) evaluations. As summarized in Table [I](#S4.T1), same-domain accuracy reached $97.49\%$ with a ROC AUC of $0.997$, indicating near-perfect separation of same- and different-author pairs. The corresponding F1 score of $0.975$ reflects balanced precision and recall, while the mean confidence of $97.1\%$ ($\pm 11$) confirms that most distances fell deep inside the correct distribution.

Cross-domain testing naturally reduced performance due to a distributional shift, resulting in a decrease in accuracy to $94.48\%$ and F1 to $0.870$, while the mean confidence dropped to $88.4\%$ ($\pm 4\%$). Nevertheless, ROC AUC remained high at $0.981$, demonstrating that the verifier maintained strong discriminative power even when generalizing across domains.

| Metric | Same | Cross | Interpretation | 
| Accuracy | 97.49 | 94.48 | Overall correctness | 
| ROC AUC | 0.997 | 0.981 | Discriminability | 
| F1 Score | 0.975 | 0.870 | Precision–recall balance | 
| Confidence | 97.1% $\pm$ 11 | 88.4% $\pm$ 4 | Avg. separation strength | 
| McNemar $\chi^{2}$ | 627.0 ($p<0.05$) | 1349.0 ($p<0.05$) | Significant | 

The distance distributions in Fig. [3](#S4.F3) explain these results. In the same-domain setting, same-author pairs cluster tightly around low cosine distances (around $0.25$), while different-author pairs concentrate near higher distances (around $0.65$). The small overlap region accounts for the symmetric errors observed in the confusion matrix (Table [II](#S4.T2), FN = $627$, FP = $628$).

In contrast, the cross-domain evaluation reveals a marked asymmetry: $1,349$ false negatives versus only $113$ false positives. This pattern suggests that stylistic drift in conversational essays draws genuine same-author pairs closer to the distribution of different authors, thereby reducing recall while preserving precision.

|  |  | Pred. Same | Pred. Diff. | 
|---|---|---|---|
| Same | Actual Same | 24,373 (97.5%) | 627 (2.5%) | 
|  | Actual Different | 628 (2.5%) | 24,372 (97.5%) | 
| Cross | Actual Same | 3651 (73.0%) | 1349 (27.0%) | 
|  | Actual Different | 113 (2.3%) | 4887 (97.7%) | 

### IV-B LLM Style imitation: full-text generation

Prompting strategy emerged as the dominant factor in style imitation. As shown in Table [III](#S4.T3), all models failed in the zero-shot condition (accuracy below $7\%$) with a few texts fooling the verification model. Additionally, the verifier reported high confidence ($>95\%$) for all its predictions, cementing that zero-shot prompts are indeed incapable of style mimicry. This suggests that the statistical style summaries provided in prompts were not effective anchors for imitation. One-shot results in Table [III](#S4.T3) improve drastically, but intra-prompting-strategy accuracies varied wildly ($67.6\%$ to $94.7\%$). This sparsity in accuracy shows no clear correlation to model generation architecture or alignment strategy, indicating that prompting strategy, rather than underlying model design, dominates style fidelity outcomes. This is concurred by the few-shot results, which, while they vary slightly between models, show a strong upward trend from one-shot results.

| Model | Zero | One | Few | Comp | 
|---|---|---|---|---|
| Mixtral 8x7B | 6% | 74% | 91% | 100% | 
| Qwen 2.5 14B | 5.26% | 94.7% | 100% | 99% | 
| Qwen 2.5 32B | 3.1% | 89.9% | 96.6% | 96.9% | 
| Llama-3.3-70B | 6.9% | 78.2% | 95% | 99.9% | 
| Llama-4-Scout-17B | 4.2% | 67.6% | 98.8% | 99.9% | 

### IV-C LLM style imitation: text completion

The continuation scenario produced the strongest results. As shown in Table [III](#S4.T3), four out of five models achieved at least $99.9\%$ accuracy with verifier confidence saturated at $100\%$. Because the first half of each essay establishes a strong stylistic manifold, both models remain within it during continuation, rendering their outputs virtually indistinguishable from the original author. This finding has direct implications for forensic analysis: once a stylistic context is provided, continuation tasks may evade detection by stylometric means.

| Strategy | 3.3-70B | 4-Scout-17B | Interpretation | 
|---|---|---|---|
| Zero-shot | 8.90 | 10.46 | Most predictable | 
| One-shot | 17.45 | 19.87 | Higher variability | 
| Few-shot | 16.43 | 15.16 | Model-dependent shift | 

### IV-D AI detectability: Perplexity analysis

Despite their stylistic fidelity, LLM outputs remain substantially more predictable than human writing. As shown in Figure [4](#S4.F4), IvyPanda essays average a perplexity of $29.5$, while generated texts average only $16.07$. At thresholds $\leq 20$, nearly $90\%$ of AI outputs fall below compared to just $15\%$ of human essays, indicating a clear detectability gap.

Detectability shows no clear correlation with prompting strategy or style fidelity. Other than four out of five zero-shot averages having noticeably lower perplexity scores, the remainder are scattered seemingly at random. So while LLM text in general is algorithmically predictable, this doesn’t appear to correlate to style-mimicry-quality.

## V Discussion

The experiments provide a comprehensive view of how authorship verification and style imitation interact under controlled conditions. Several findings stand out.

First, the distribution-based verifier demonstrated both effectiveness and efficiency. On IvyPanda, it reached $97.5\%$ accuracy, ROC AUC of $0.997$, and an F1 of $0.975$, with confidence concentrated around $97.1\%$ ($\pm$11). These values indicate that the empirical distance distributions accurately capture authorial consistency with minimal overlap. The confusion matrix confirmed this balance, with nearly identical false positives ($628$) and false negatives ($627$), suggesting that errors stemmed primarily from the natural overlap in writing styles rather than systematic bias. Cross-domain evaluation on EssayForum, although reduced to $94.5\%$ accuracy and $0.870$ F1, still achieved an AUC of $0.981$, underscoring its robustness. Here, the asymmetry in errors—$1349$ false negatives but only $113$ false positives—highlights a key challenge: conversational writing by the same author is often judged to be more distant from their academic writing than essays from other authors within the same domain. This pattern suggests that robustness to genre and register remains a limiting factor in real-world deployment.

Second, the imitation experiments clarify the role of prompting. In zero-shot settings, accuracy dropped below $7\%$ for all five models, despite confidence exceeding $90\%$, implying that stylistic profiles alone were insufficient anchors. Accuracy improved in one-shot prompts ($67.6\textendash 94.7\%$), but with significant variance, reflecting unstable style reproduction. Few-shot prompting showed further improvements from one-shot prompts from all models. Completion prompts proved strongest, with four-fifths of the models achieving $99.9\%$ accuracy and verifier confidence saturated at $100\%$. This indicates that once a human-authored prefix establishes the stylistic manifold, models can maintain it with remarkable fidelity. Forensic implications are immediate: completion scenarios blur the line between co-writing and imitation, making detection far more difficult.

Third, perplexity analysis shows that fidelity and detectability are separable. Human essays averaged $29.5$ perplexity, compared to $16.07$ for LLM outputs. At thresholds $\leq 20$, about $90\%$ of generated texts fell below, versus only $15\%$ of human essays. Prompting strategy and stylistic fidelity appear not to influence the algorithmic predictability. Ultimately, even as models achieve near-perfect imitation, their outputs remain algorithmically regular.

Taken together, these results highlight both the promise and risk of current LLMs. On the one hand, training-free verification is reliable, scalable, and interpretable, with performance rivaling supervised baselines at a fraction of the cost. On the other hand, LLMs equipped with exemplar-based prompts can achieve style imitation accuracy indistinguishable from human authorship, raising challenges for academic integrity and forensic attribution. Importantly, statistical predictability persists even in high-fidelity imitation, underscoring that authorship verification and AI detection should be treated as complementary rather than redundant tasks. Extending this analysis to broader genres, multilingual settings, and adversarial prompt designs represents the next frontier in understanding the stylistic capabilities and limitations of LLMs.

## VI Limitations and Future Work

This work was evaluated on English academic and conversational essays, leaving open questions about generality across creative, technical, and multilingual domains. Broader corpora are needed to test whether the observed results hold across diverse registers of authorial style.

Although the verifier is efficient and training-free, it remains retrospective and may be challenged by adversarial tactics such as paraphrasing or prompt manipulation. Likewise, perplexity-based detection, here anchored on GPT-$2$, offers only a partial view; newer detectors or multi-metric approaches that capture syntactic or discourse-level irregularities may reveal different boundaries between human and machine text.

Future work should extend evaluation to a wider range of LLM architectures and prompting methods, and explore proactive safeguards such as watermarking or identity-conditioned generation. Together, these directions will help establish more robust and preventive frameworks for authorship verification in the era of large-scale generative models.

## VII Conclusion

We introduced a training-free, distribution-based verifier that fuses TF–IDF character $n$-grams with transformer embeddings to quantify stylistic similarity without thresholds or supervised fitting, achieving reproducible, state-of-the-art performance—$97.49\%$ accuracy (AUC $0.997$, F1 $0.975$) in-domain and $94.48\%$ (AUC $0.981$, F1 $0.870$) cross-domain—while reducing construction time by $91.8\%$ and memory by $59\%$ relative to parameterized baselines; error patterns were interpretable (symmetric FP/FN in-domain; FN-heavy under genre drift), aligning with observed distance distributions. Leveraging this verifier, we showed that prompting strategy, not model size, primarily governs style imitation: zero-shot failed, one-shot improved substantially, few-shot reached near-perfect alignment, and 80% of models in text completion attained $99.9\%$ agreement once a human prefix established the stylistic manifold. Despite this fidelity, generated text remained more predictable than human writing (perplexity $16.07$ vs. $29.5$; at threshold $20$, $\sim 90\%$ of AI vs. $\sim 15\%$ of human texts fell below), demonstrating that *fidelity and detectability are separable*. These results provide a scalable, interpretable basis for style-aware evaluation, clarify the centrality of exemplar-based prompting for reliable imitation, and motivate dual-track safeguards that pair authorship verification with predictability-based detection in identity-conditioned generation.

## References

- \[1\]
J. Wu, S. Yang, R. Zhan, Y. Yuan, L. S. Chao, and D. F. Wong, “A survey on LLM-generated text detection: Necessity, methods, and future directions,” *Computational Linguistics*, 2025.
- \[2\]
Efstathios Stamatatos, “A survey of modern authorship attribution methods,” *Journal of the American Society for Information Science and Technology*, 2009.
- \[3\]
U. Sapkota, S. Bethard, M. Montes, and T. Solorio, “Not all character n-grams are created equal: A study in authorship attribution,” in *Proceedings of the 2015 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies*, R. Mihalcea, J. Chai, and A. Sarkar, Eds., 2015.
- \[4\]
F. Jelinek, R. L. Mercer, L. R. Bahl, and J. K. Baker, “Perplexity—a measure of the difficulty of speech recognition tasks,” *The Journal of the Acoustical Society of America*, 2005.
- \[5\] Tom B. Brown et al., “Language models are few-shot learners,” 2020. \[Online\]. Available: https://arxiv.org/abs/2005.14165
- \[6\]
E. Mitchell, Y. Lee, A. Khazatsky, C. D. Manning, and C. Finn, “Detectgpt: zero-shot machine-generated text detection using probability curvature,” in *Proceedings of the 40th International Conference on Machine Learning*, ser. ICML’23. JMLR.org, 2023.
- \[7\]
J. Bevendorff, M. Wiegmann, E. Richter, M. Potthast, and B. Stein, “The two paradigms of LLM detection: Authorship attribution vs. authorship verification,” in *Findings of the Association for Computational Linguistics: ACL 2025*, W. Che, J. Nabende, E. Shutova, and M. T. Pilehvar, Eds. Association for Computational Linguistics, Jul. 2025.
- \[8\] J. Bevendorff, M. Kestemont, E. Stamatatos, E. Manjavacas, M. Potthast, and B. Stein, “PAN20 Authorship Analysis: Authorship Verification,” 2020, dataset published March 19, 2020. Last modified November 13, 2023. \[Online\]. Available: https://doi.org/10.5281/zenodo.3716402
- \[9\]
N. Reimers and I. Gurevych, “Sentence-BERT: Sentence embeddings using Siamese BERT-networks,” in *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)*, K. Inui, J. Jiang, V. Ng, and X. Wan, Eds. Association for Computational Linguistics, Nov. 2019.
- \[10\]
W. Wang, F. Wei, L. Dong, H. Bao, N. Yang, and M. Zhou, “Minilm: deep self-attention distillation for task-agnostic compression of pre-trained transformers,” in *Proceedings of the 34th International Conference on Neural Information Processing Systems*, 2020.
- \[11\] M. AI, “meta-llama/llama-3.3-70b-instruct,” 2024.
- \[12\] Meta AI, “meta-llama/llama-4-scout-17b-16e-instruct,” 2024.
- \[13\] Bai et al., “Qwen technical report,” 2023.
- \[14\] Albert Q. Jiang et al., “Mixtral of experts,” 2024. \[Online\]. Available: https://arxiv.org/abs/2401.04088
- \[15\]
P. Juola, “Authorship attribution,” *Foundations and Trends in Information Retrieval*, 2006.
- \[16\]
S. Segarra, M. Eisen, and A. Ribeiro, “Authorship attribution using function words adjacency networks,” in *2013 IEEE International Conference on Acoustics, Speech and Signal Processing*, 2013.
- \[17\]
J. Schler, M. Koppel, S. Argamon, and J. W. Pennebaker, “Effects of age and gender on blogging.” in *AAAI spring symposium: Computational approaches to analyzing weblogs*. Stanford, CA, USA, 2006.
- \[18\]
F. Alonso-Fernandez, N. M. S. Belvisi, K. Hernandez-Diaz, N. Muhammad, and J. Bigun, “Writer identification using microblogging texts for social media forensics,” *IEEE Transactions on Biometrics, Behavior, and Identity Science*, 2021.
- \[19\]
F. Jafariakinabad, S. Tarnpradab, and K. A. Hua, “Syntactic neural model for authorship attribution,” in *Proceedings of the Thirty-Third International FLAIRS Conference (FLAIRS-33)*. AAAI Press, 2020, pp. 234–239. \[Online\]. Available: https://cdn.aaai.org/ocs/18439/18439-79379-1-PB.pdf
- \[20\]
B. Gambäck and U. K. Sikdar, “Using convolutional neural networks to classify hate-speech,” in *Proceedings of the First Workshop on Abusive Language Online*, Z. Waseem, W. H. K. Chung, D. Hovy, and J. Tetreault, Eds. Vancouver, BC, Canada: Association for Computational Linguistics, 2017.
- \[21\]
Fabien et al., “Bertaa: Bert fine-tuning for authorship attribution,” in *PICON*, 2020.
- \[22\]
B. T. Boenninghoff, “Explainable authorship verification in social media via attention-based similarity learning,” *2019 IEEE International Conference on Big Data (Big Data)*, pp. 36–45, 2019. \[Online\]. Available: https://api.semanticscholar.org/CorpusID:204788595
- \[23\]
J. Weerasinghe, R. Singh, and R. Greenstadt, “Feature vector difference based authorship verification for open-world settings: Notebook for pan at clef 2021,” in *Working Notes of CLEF 2021 – Conference and Labs of the Evaluation Forum*, ser. CEUR Workshop Proceedings, L. Cappellato, C. Eickhoff, N. Ferro, and A. Névéol, Eds., 2021.
- \[24\]
Alberto et al., “The influence of the perplexity score in the detection of machine-generated texts,” in *NLPAICS*, 2024.
- \[25\]
Z. Chen and S. Moscholios, “Using prompts to guide large language models in imitating a real person’s language style,” *arXiv preprint arXiv:2410.03848*, 2024.
- \[26\]
L. Reynolds and K. McDonell, “Prompt programming for large language models: Beyond the few-shot paradigm,” in *Extended Abstracts of the 2021 CHI Conference on Human Factors in Computing Systems*, ser. CHI EA ’21. Association for Computing Machinery, 2021.
- \[27\]
C.-Y. Hung, Z. Hu, Y. Hu, and R. Lee, “Who wrote it and why? prompting large-language models for authorship verification,” in *Findings of the Association for Computational Linguistics: EMNLP 2023*, H. Bouamor, J. Pino, and K. Bali, Eds., 2023.
- \[28\]
Y. Hu, Z. Hu, C. W. Seah, and R. K.-W. Lee, “InstructAV: Instruction fine-tuning large language models for authorship verification,” in *First Conference on Language Modeling*, 2024. \[Online\]. Available: https://openreview.net/forum?id=0UK8c2kg7c
- \[29\]
B. Huang, C. Chen, and K. Shu, “Can large language models identify authorship?” in *Findings of the Association for Computational Linguistics: EMNLP 2024*, Y. Al-Onaizan, M. Bansal, and Y.-N. Chen, Eds. Association for Computational Linguistics, 2024.
- \[30\]
A. Scius-Bertrand, M. Jungo, L. Vögtlin, J.-M. Spat, and A. Fischer, “Zero-shot prompting and few-shot fine-tuning: Revisiting document image classification using large language models,” in *Pattern Recognition*, A. Antonacopoulos, S. Chaudhuri, R. Chellappa, C.-L. Liu, S. Bhattacharya, and U. Pal, Eds. Springer Nature Switzerland, 2025.
- \[31\] IvyPanda, “Ivypanda essays dataset,” https://huggingface.co/datasets/qwedsacf/ivypanda-essays, 2025, accessed on 2025-09-28.
- \[32\] N. Bhavsar, “Essayfroum-dataset,” https://huggingface.co/datasets/nid989/EssayFroum-Dataset, 2022, accessed on 2025-9-29.
- \[33\] T. Barrus, “pyspellchecker,” https://pypi.org/project/pyspellchecker/, 2025, version 0.8.3, MIT License.
- \[34\]
T. Cover and P. Hart, “Nearest neighbor pattern classification,” *IEEE Transactions on Information Theory*, vol. 13, no. 1, pp. 21–27, 1967.
- \[35\] Explosion, “spacy,” 2015.
- \[36\] Qwen et al., “Qwen2.5 technical report,” 2025.
