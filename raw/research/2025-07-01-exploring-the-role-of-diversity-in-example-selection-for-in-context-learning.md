---
title: Exploring the Role of Diversity in Example Selection for In-Context Learning
url: https://ar5iv.labs.arxiv.org/html/2505.01842
published_at: '2025-07-01'
fetched_at: '2026-12-08T00:02:17.996304+00:00'
tier: 1
research_tag: effective-agent-prompting-2026-12-07
---

# Exploring the Role of Diversity in Example Selection for In-Context Learning

###### Abstract.

In-Context Learning (ICL) has gained prominence due to its ability to perform tasks without requiring extensive training data and its robustness to noisy labels. A typical ICL workflow involves selecting localized examples relevant to a given input using sparse or dense embedding-based similarity functions. However, relying solely on similarity-based selection may introduce topical biases in the retrieved contexts, potentially leading to suboptimal downstream performance.
We posit that reranking the retrieved context to enhance topical diversity can improve downstream task performance. To achieve this, we leverage maximum marginal relevance (MMR) which balances topical similarity with inter-example diversity. Our experimental results demonstrate that diversifying the selected examples leads to consistent improvements in downstream performance across various context sizes and similarity functions. The implementation of our approach is made available at [https://github.com/janak11111/Diverse-ICL](https://github.com/janak11111/Diverse-ICL).

###### Keywords:

Diversity, In-Context Learning, Large Language Models
## 1. Introduction

Recent advances in large language models (LLMs) – such as Mistral \[[8](#bib.bib8)\], LLaMA \[[7](#bib.bib7), [22](#bib.bib22)\], and various GPT variants \[[1](#bib.bib1), [2](#bib.bib2)\]—have significantly accelerated progress in natural language processing. The increasing scale of these models has also given rise to emergent capabilities \[[2](#bib.bib2)\], notably the ability to perform tasks using only a small number of labeled examples provided in the input context, commonly known as in-context learning (ICL). ICL is conceptually similar to non-parametric learning, where instead of learning parameters during the training phase, inferences are made on unseen instances by leveraging the information from similar instances of a training set.
The performance of ICL mainly relies on the choice of localized examples relevant to a given query, especially in retrieval tasks \[[20](#bib.bib20)\]. A common approach involves selecting localized examples based on their similarity to the test instance using sparse or dense similarity based functions. However, this strategy often introduces topical bias by selecting examples that are also similar to each other, limiting the diversity of knowledge necessary for accurate predictions \[[13](#bib.bib13), [19](#bib.bib19)\].

The effectiveness of ICL can potentially be influenced not only by the number of examples \[[5](#bib.bib5)\] but also their diversity. With examples related to a diverse set of topics, there is a high likelihood as per the cluster hypothesis \[[17](#bib.bib17)\] that some of them should turn out to be of positive utility, i.e., lead to gains in downstream performance relative to zero-shot results \[[21](#bib.bib21)\].
In contrast, a homogeneous set of examples with high inter-document similarity may lead to a “hit or miss” scenario, with the risk that none of them turn out to be beneficial for contextual generation.
To obtain diverse examples, we propose to rerank a top-retrieved set of candidate examples with maximal marginal relevance (MMR) \[[3](#bib.bib3)\], which is a greedy algorithm that seeks to maximize the similarity of the selected examples with the input, while simultaneously minimizing the similarity between the selected examples.

## 2. Related Work

Recent advances in in-context learning (ICL) primarily aim to enhance downstream performance. For instance, Rubin et al. \[[18](#bib.bib18)\] propose a dense retrieval model for selecting relevant examples, while Parry et al. \[[14](#bib.bib14)\] and Chandra et al. \[[5](#bib.bib5)\] explore dynamic adjustments using unsupervised rank-cutoff and variable example strategies. Additionally, Ye et al. \[[24](#bib.bib24)\] and Zhang et al. \[[25](#bib.bib25)\] improve candidate diversity through Determinantal Point Processes and Q-learning. However, these approaches require model training before ICL, increasing computational overhead.

Several studies emphasize the importance of diversity in ICL. Parry et al. \[[14](#bib.bib14)\] compares ICL with faceted IR, whereas Li and Qiu \[[10](#bib.bib10)\] proposes to filter candidates based on informativeness followed by a stochastic beam search to reduce input order sensitivity.
Zhang et al. \[[26](#bib.bib26)\] proposes a clustering-based method, selecting examples from each cluster to induce diversity among the selected examples. Similarly, Levy et al. \[[9](#bib.bib9)\] highlights that selecting diverse examples improves semantic parsing by encompassing all the structured patterns required for parsing. Furthermore, Pickett et al. \[[15](#bib.bib15)\] proposed an information gain strategy to minimize redundancy in question-answering with few-shot prompts, which implicitly functions as a diversity-based example selection method. Unlike these approaches, which often require auxiliary training with diversity-focused objectives, our method directly applies the MMR approach to rerank a top-retrieved set of candidate examples. This approach inherently promotes topical diversity without additional training, offering a more efficient and scalable solution.

## 3. Diversity-based In-Context Learning (DICL)

We propose a diversity-based ICL (DICL) method that balances the relevance of examples (similarity with input instance) and their diversity. We now describe the key steps in our proposed approach.

### Standard ICL

In ICL, an LLM is used to predict the posterior distribution over target classes, which is a function of a) the embedding $\mathbf{x}$ of a test instance, b) the (frozen) decoder parameters $\phi$ of a pre-trained LLM, c) the prompt instruction, and, more importantly, d) a set – $\mathcal{N}_{k}(\mathbf{x};\theta)$ – of $k$ labeled examples from a training set. Formally, $P(y|\mathbf{x};\phi,\theta)=f(\mathbf{x},\mathcal{N}_{k}(\mathbf{x};\theta);\phi)$, where $\theta$ denotes a similarity function used to induce an ordering on each training set instance prior to selecting the top candidates. This can either be a lexical similarity function that relies on exact term matches, defined on bag-of-words representation of text, e.g., tf-idf, or a semantic similarity function, as defined over dense vector representations of text, which is not restricted to strict word matches.

### Selecting candidate examples

Since the proposed diversity-based approach involves reranking a set of local neighborhood of most similar examples - $\mathcal{N}(\mathbf{x};\theta)$, we first start with retrieving a pool of candidate examples that is larger in size than the number of examples eventually used in ICL inference. Specifically, for $k$-shot inference, the idea is to first obtain a candidate set of $K=nk$ examples, where $n$ is a small integer.
We denote this larger neighborhood with the notation $\mathcal{N}_{K}(\mathbf{x};\theta)\supset\mathcal{N}_{k}(\mathbf{x};\theta)$, e.g., Figure [1](#S1.F1) depicts this larger neighborhood of candidates with a square, whereas the smaller (interior) one is shown with a circle.

Specifically, we set $n=3$ in all our experiments as this value balances between ensuring a sufficiently large and diverse pool while avoiding the inclusion of non-relevant examples.

### MMR for DICL

To re-rank the set of size $K=nk$ candidates with an objective to balance train-test similarity and diversity, we apply the MMR algorithm \[[4](#bib.bib4)\]. Specifically, MMR is an iterative algorithm which maintains an incrementally growing list of selected instances, and the score is a function of
a) the step count $i$ ($i<k$ - the number of instances to be selected), b) the set of instances selected till the $(i-1)^{\text{th}}$ step, denoted by $S_{i-1}=\{\mathbf{s}_{1},\ldots,\mathbf{s}_{i-1}\}$, and c) $\alpha\in[0,1]$, a hyper-parameter that controls the relative importance of relevance with respect to diversity.
Formally,

|  | $$ \theta_{\text{MMR}}(\mathbf{x},\mathbf{u},S_{i-1};\alpha)=\alpha\theta(\mathbf{x},\mathbf{u})-(1-\alpha)\max_{\mathbf{s}\in S_{i-1}}\theta(\mathbf{u},\mathbf{s}),\,\,\forall\mathbf{u}\in\mathcal{N}_{K}(\mathbf{x}), $$ |  | (1) | 

where $\theta$ is a similarity function (lexical or semantic) between instances. Executing Equation [1](#S3.E1) for $k$ steps yields the desired reranked list of $k$ examples from a larger candidate set of size $K=nk$. The working principle of Equation [1](#S3.E1) is illustrated in Figure [1](#S1.F1).

| Dataset | Method | Phi2-2.7B |  |  |  | Mistral-7B |  |  |  | LLaMA3-8B |  |  |  | 
|  |  | $K$ | $\alpha$ | F1 | $\Delta(\%)$ | $K$ | $\alpha$ | F1 | $\Delta(\%)$ | $K$ | $\alpha$ | F1 | $\Delta(\%)$ | 
| RTE | 0-Shot | 0 | N/A | 0.4870 | N/A | 0 | N/A | 0.5211 | N/A | 0 | N/A | 0.5860 | N/A | 
|  | TFIDF | 1 | N/A | 0.5503 | N/A | 9 | N/A | 0.7515 <sup>$a$</sup> | N/A | 5 | N/A | 0.7074 <sup>$a$</sup> | N/A | 
|  | TFIDF-MMR | 1 | 0.9 | 0.5649 | $\uparrow$ 2.7 | 7 | 0.8 | 0.7484 <sup>$a$</sup> | $\downarrow$ 0.4 | 9 | 0.9 | 0.7173 <sup>$a$</sup> | $\uparrow$ 1.4 | 
|  | SBERT | 1 | N/A | 0.5464 | N/A | 5 | N/A | 0.7161 <sup>$a$</sup> | N/A | 10 | N/A | 0.6919 <sup>$a$</sup> | N/A | 
|  | SBERT-MMR | 1 | 0.9 | 0.5464 | 0.0 | 10 | 0.5 | 0.7320 <sup>$a$</sup> | $\uparrow$ 2.2 | 9 | 0.7 | 0.7133 <sup>$a$</sup> | $\uparrow$ 3.1 | 
| COLA | 0-Shot | 0 | N/A | 0.3261 | N/A | 0 | N/A | 0.5566 | N/A | 0 | N/A | 0.5734 | N/A | 
|  | TFIDF | 1 | N/A | 0.3244 <sup>$a$</sup> | N/A | 7 | N/A | 0.7729 <sup>$a$</sup> | N/A | 10 | N/A | 0.6841 <sup>$a$</sup> | N/A | 
|  | TFIDF-MMR | 10 | 0.5 | 0.3531 <sup>$a,b$</sup> | $\uparrow$ 8.8 | 7 | 0.7 | 0.7670 <sup>$a$</sup> | $\downarrow$ 0.8 | 10 | 0.8 | 0.6751 <sup>$a$</sup> | $\downarrow$ 1.3 | 
|  | SBERT | 1 | N/A | 0.3278 <sup>$a$</sup> | N/A | 7 | N/A | 0.7643 <sup>$a$</sup> | N/A | 9 | N/A | 0.6909 <sup>$a$</sup> | N/A | 
|  | SBERT-MMR | 10 | 0.5 | 0.3598 <sup>$a,b$</sup> | $\uparrow$ 9.7 | 7 | 0.8 | 0.7851 <sup>$a,b$</sup> | $\uparrow$ 2.7 | 7 | 0.5 | 0.6925 <sup>$a$</sup> | $\uparrow$ 0.2 | 
| SST2 | 0-Shot | 0 | N/A | 0.8587 | N/A | 0 | N/A | 0.8904 | N/A | 0 | N/A | 0.7509 | N/A | 
|  | TFIDF | 7 | N/A | 0.9151 <sup>$a$</sup> | N/A | 9 | N/A | 0.9426 <sup>$a$</sup> | N/A | 9 | N/A | 0.8842 <sup>$a$</sup> | N/A | 
|  | TFIDF-MMR | 7 | 0.9 | 0.9151 <sup>$a$</sup> | 0.0 | 9 | 0.4 | 0.9438 <sup>$b$</sup> | $\uparrow$ 0.1 | 3 | 0.5 | 0.8853 <sup>$a$</sup> | $\uparrow$ 0.1 | 
|  | SBERT | 9 | N/A | 0.9255 <sup>$a$</sup> | N/A | 9 | N/A | 0.9484 <sup>$a$</sup> | N/A | 7 | N/A | 0.9220 <sup>$a$</sup> | N/A | 
|  | SBERT-MMR | 9 | 0.9 | 0.9220 <sup>$a$</sup> | $\downarrow$ 0.4 | 9 | 0.4 | 0.9472 <sup>$a$</sup> | $\downarrow$ 0.1 | 9 | 0.4 | 0.9335 <sup>$a$</sup> | $\uparrow$ 1.2 | 
| TREC | 0-Shot | 0 | N/A | 0.4967 | N/A | 0 | N/A | 0.1955 | N/A | 0 | N/A | 0.5935 | N/A | 
|  | TFIDF | 7 | N/A | 0.8446 <sup>$a$</sup> | N/A | 7 | N/A | 0.8780 <sup>$a$</sup> | N/A | 7 | N/A | 0.7599 <sup>$a$</sup> | N/A | 
|  | TFIDF-MMR | 10 | 0.8 | 0.8222 <sup>$a$</sup> | $\downarrow$ 2.6 | 7 | 0.9 | 0.9066 <sup>$a,b$</sup> | $\uparrow$ 3.2 | 10 | 0.9 | 0.8268 <sup>$a,b$</sup> | $\uparrow$ 8.8 | 
|  | SBERT | 5 | N/A | 0.8070 <sup>$a$</sup> | N/A | 9 | N/A | 0.8418 <sup>$a$</sup> | N/A | 10 | N/A | 0.7606 <sup>$a$</sup> | N/A | 
|  | SBERT-MMR | 10 | 0.8 | 0.8304 <sup>$a$</sup> | $\uparrow$ 2.9 | 10 | 0.6 | 0.8459 <sup>$a$</sup> | $\uparrow$ 0.5 | 9 | 0.9 | 0.7283 <sup>$a$</sup> | $\downarrow$ 4.2 | 

## 4. Experiment Setup

### Research Questions

We conducted experiments to answer the following research questions.

- • 
RQ1: Does the Diversity-based ICL (DICL) method lead to better downstream performance than standard ICL methods involving lexical or semantic similarities?
- • 
RQ2: How sensitive is DICL to its hyper-parameters, i.e., $\alpha$ - the relevance:diversity preference, and $k$ - the number of labeled examples?
- • 
RQ3: Does DICL exhibit consistent improvements across LLMs of different families and sizes?

### Datasets

For our experiments, we employed four datasets: RTE, COLA, SST2, and TREC with the former three
(corresponding to the tasks of textual entailment, grammatical acceptability, and sentiment classification) being a part of the GLUE benchmark \[[23](#bib.bib23)\]. In contrast,
the TREC dataset corresponds to the task of open-domain question classification \[[12](#bib.bib12)\].

### Methods Investigated

We compare the following methods.

- • 
Zero-Shot: This method does not leverage examples for predictions, and relies on the internal knowledge representation capabilities of an LLM.
- • 
TFIDF: Uses tf-idf as the similarity function $\theta$ to construct the neighborhood of $k$ most similar examples from the training set.
- • 
SBERT: Similar to TF-IDF, the only difference being that as similarity function it uses cosine similarities computed over dense vectors (Sentence-BERT embeddings \[[16](#bib.bib16)\])
- • 
TFIDF-MMR: The DICL variant of standard ICL where the initial set of candidate examples are obtained with the tf-idf similarity, subsequently reranked by Equation [1](#S3.E1).
- • 
SBERT-MMR: Similar to TF-IDF MMR, the difference being dense vectors are used for similarity computation during the initial step and MMR reranking.

### Parameters and Configurations

We employ LLMs from three different model families: Mistral-7B-v0.3 \[[8](#bib.bib8)\], LLaMA-3.1-8B \[[7](#bib.bib7)\] and
Phi-2-2.7B \[[11](#bib.bib11)\]. These models differ in their architecture, size and pretraining corpus. All models were used in their quantized 4-bit versions \[[6](#bib.bib6)\].
All hyper-parameters ($\alpha$ and $k$ in DICL, vs. only $k$ in ICL) were tuned by conducting a grid search on the validation splits of each respective dataset.
In particular, for grid search we considered $\alpha\in\{0,0.1,\ldots,0.9\}$ ($\alpha=1$ degenerates to standard ICL), and $k\in\{1,3,5,7,9,10\}$.
These optimal settings for each method were then used to evaluate and report the results on the test splits.

## 5. Results and Discussions

Table [1](#S3.T1) reports our main findings across a range of different experiment configurations as defined by the choice of the LLMs, similarity functions, and whether or not diversity was used in ICL.
We now present the observations aligned with our research questions.

### RQ1: DICL Downstream Performance

For RQ-1, it can be observed that the MMR-based approach consistently outperforms or matches the baseline similarity-based retrieval in 17 out of 24 such settings, indicating that incorporating diversity enhances or at least preserves performance in approximately 70% of the cases.

### RQ2: DICL Hyperparameter Sensitivity

On the RTE dataset, nearly all configurations either improve or maintain performance when enhanced with MMR-based diversity. As shown in Figures [2(a)](#S4.F2.sf1), [2(f)](#S4.F2.sf6) and [2(g)](#S4.F2.sf7), the inclusion of both lexical and semantic diversity helps the models better handle relational inference tasks by providing complementary contextual signals.

For the COLA dataset, SBERT-MMR consistently outperforms TFIDF-MMR, likely due to the richer semantic representations offered by SBERT. These embeddings provide more meaningful context, which appears beneficial for tasks requiring judgments on grammatical acceptability, as shown in Figures [2(b)](#S4.F2.sf2) and [2(e)](#S4.F2.sf5).

In sentiment classification on SST2, where sentiment cues are often strong and unambiguous, the MMR-based diversity approach offers only marginal gains. As shown in Figure [2(h)](#S4.F2.sf8), the baseline similarity-based retrieval already provides sufficient context, leaving limited room for improvement through additional diversity.

For the TREC dataset, TFIDF-MMR, when paired with larger models such as Mistral-7B and LLaMA3-8B, yields substantial improvements over SBERT-MMR. As shown in Figures [2(c)](#S4.F2.sf3) and [2(d)](#S4.F2.sf4), this can be attributed to the nature of open-domain question classification, where exact term overlap between questions and training examples plays a key role in identifying the correct category. In such scenarios, TFIDF’s emphasis on word frequency and term specificity proves more effective than SBERT’s dense semantic representations, which may abstract away critical lexical distinctions. In contrast, the smaller Phi-2 2.7B model benefits more from SBERT-MMR, likely due to its limited capacity to resolve ambiguity without additional semantic context.

In most cases where MMR-based methods outperform their similarity-only counterparts, i) the he relevance coefficient $\alpha$ is relatively high (typically $\alpha\geq 0.5$ which means that relative importance of diversity is lower), and ii) the number of labeled examples is relatively on the higher side, e.g., $k\geq 7$. This trend suggests that diversity becomes more impactful when the prompt includes a sufficiently large example set, as smaller sets inherently limit the scope for incorporating varied information. Figures [2(a)](#S4.F2.sf1), [2(b)](#S4.F2.sf2), [2(d)](#S4.F2.sf4), and [2(f)](#S4.F2.sf6) support this pattern, and the corresponding values of $K$ and $\alpha$ are reported in Table [1](#S3.T1).

### RQ3: DICL Sensitivity on LLM Family and Scale

For both Mistral and LLaMA, F1-scores generally improve with increasing values of $k$ before plateauing, an effect observed in both standard ICL and diversity-based ICL settings. This indicates that larger models benefit from broader context, but the marginal gains diminish beyond a certain number of examples. This can be seen both on Mistral (Figures [2(a)](#S4.F2.sf1) and [2(c)](#S4.F2.sf3)), and Llama (Figures [2(d)](#S4.F2.sf4), [2(e)](#S4.F2.sf5), and [2(f)](#S4.F2.sf6)).
A similar trend is observed for the smaller class of model - Phi2 2.7B on the TREC and SST2 tasks, as shown in Figure [2(h)](#S4.F2.sf8). In contrast, on
the RTE and COLA datasets the Phi-2 model shows improvements with either a small or a large number of examples with noticeable decrease in performance in the middle range (Figures [2(g)](#S4.F2.sf7) and [2(b)](#S4.F2.sf2)).

### Concluding Remarks

We explored diversity-based approaches for In-Context Learning (ICL), and our experiments revealed consistent enhancements in model generalization.
Smaller diversity preferences ($\alpha\geq 0.5$) and larger number of ICL examples ($k\geq 7$) turned out to be effective for scaling model performance, especially in larger architectures. In contrast, smaller models were more sensitive to noise, underscoring the need to carefully balance diversity and dataset size relative to model capacity.
In future, we plan to explore the role of diversity for unlabeled contexts, as encountered in retrieval augmented generation (RAG) tasks, such as question answering \[[15](#bib.bib15), [21](#bib.bib21)\].

### Acknowledgments

The first author is supported by Research Ireland under Grant Number SFI/12/RC/2289\_P2 (Insight), co-funded by the European Regional Development Fund. We acknowledge the use of generative AI to improve the text quality.

## References

- \[1\]
Josh Achiam, Steven Adler, Sandhini Agarwal, Lama Ahmad, Ilge Akkaya, Florencia Leoni Aleman, Diogo Almeida, Janko Altenschmidt, Sam Altman, Shyamal Anadkat, et al. 2023.
Gpt-4 technical report.
*ArXiv preprint* abs/2303.08774 (2023). [https://arxiv.org/abs/2303.08774](https://arxiv.org/abs/2303.08774)
- \[2\]
Tom B. Brown, Benjamin Mann, Nick Ryder, Melanie Subbiah, Jared Kaplan, Prafulla Dhariwal, Arvind Neelakantan, Pranav Shyam, Girish Sastry, Amanda Askell, Sandhini Agarwal, Ariel Herbert-Voss, Gretchen Krueger, Tom Henighan, Rewon Child, Aditya Ramesh, Daniel M. Ziegler, Jeffrey Wu, Clemens Winter, Christopher Hesse, Mark Chen, Eric Sigler, Mateusz Litwin, Scott Gray, Benjamin Chess, Jack Clark, Christopher Berner, Sam McCandlish, Alec Radford, Ilya Sutskever,
and Dario Amodei. 2020.
Language Models are Few-Shot Learners. In *Advances in Neural Information Processing Systems 33: Annual Conference on Neural Information Processing Systems 2020, NeurIPS 2020, December 6-12, 2020, virtual*, Hugo Larochelle, Marc’Aurelio Ranzato, Raia Hadsell, Maria-Florina Balcan, and Hsuan-Tien Lin (Eds.). [https://proceedings.neurips.cc/paper/2020/hash/1457c0d6bfcb4967418bfb8ac142f64a-Abstract.html](https://proceedings.neurips.cc/paper/2020/hash/1457c0d6bfcb4967418bfb8ac142f64a-Abstract.html)
- \[3\]
Jaime Carbonell and Jade Goldstein. 1998a.
The use of MMR, diversity-based reranking for reordering documents and producing summaries. In *Proceedings of the 21st annual international ACM SIGIR conference on Research and development in information retrieval*. 335–336.
- \[4\]
Jaime Carbonell and Jade Goldstein. 1998b.
The use of MMR, diversity-based reranking for reordering documents and producing summaries. In *Proceedings of the 21st Annual International ACM SIGIR Conference on Research and Development in Information Retrieval* (Melbourne, Australia) *(SIGIR ’98)*. Association for Computing Machinery, New York, NY, USA, 335–336. [doi:10.1145/290941.291025](https://doi.org/10.1145/290941.291025)
- \[5\]
Manish Chandra, Debasis Ganguly, and Iadh Ounis. 2025.
One Size Doesn’t Fit All: Predicting the Number of Examples for In-Context Learning. In *ECIR (1) (Lecture Notes in Computer Science, Vol. 15572)*. Springer, 67–84.
- \[6\]
Tim Dettmers, Artidoro Pagnoni, Ari Holtzman, and Luke Zettlemoyer. 2023.
QLoRA: Efficient Finetuning of Quantized LLMs. In *Advances in Neural Information Processing Systems 36: Annual Conference on Neural Information Processing Systems 2023, NeurIPS 2023, New Orleans, LA, USA, December 10 - 16, 2023*, Alice Oh, Tristan Naumann, Amir Globerson, Kate Saenko, Moritz Hardt, and Sergey Levine (Eds.). [http://papers.nips.cc/paper\_files/paper/2023/hash/1feb87871436031bdc0f2beaa62a049b-Abstract-Conference.html](http://papers.nips.cc/paper_files/paper/2023/hash/1feb87871436031bdc0f2beaa62a049b-Abstract-Conference.html)
- \[7\]
Abhimanyu Dubey, Abhinav Jauhri, Abhinav Pandey, Abhishek Kadian, Ahmad Al-Dahle, Aiesha Letman, Akhil Mathur, Alan Schelten, Amy Yang, Angela Fan, et al. 2024.
The llama 3 herd of models.
*ArXiv preprint* abs/2407.21783 (2024). [https://arxiv.org/abs/2407.21783](https://arxiv.org/abs/2407.21783)
- \[8\]
Albert Q Jiang, Alexandre Sablayrolles, Arthur Mensch, Chris Bamford, Devendra Singh Chaplot, Diego de las Casas, Florian Bressand, Gianna Lengyel, Guillaume Lample, Lucile Saulnier, et al. 2023.
Mistral 7B.
*ArXiv preprint* abs/2310.06825 (2023). [https://arxiv.org/abs/2310.06825](https://arxiv.org/abs/2310.06825)
- \[9\]
Itay Levy, Ben Bogin, and Jonathan Berant. 2023.
Diverse Demonstrations Improve In-context Compositional Generalization. In *Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*, Anna Rogers, Jordan Boyd-Graber, and Naoaki Okazaki (Eds.). Association for Computational Linguistics, Toronto, Canada, 1401–1422. [doi:10.18653/v1/2023.acl-long.78](https://doi.org/10.18653/v1/2023.acl-long.78)
- \[10\]
Xiaonan Li and Xipeng Qiu. 2023.
Finding Support Examples for In-Context Learning. In *Findings of the Association for Computational Linguistics: EMNLP 2023*, Houda Bouamor, Juan Pino, and Kalika Bali (Eds.). Association for Computational Linguistics, Singapore, 6219–6235. [doi:10.18653/v1/2023.findings-emnlp.411](https://doi.org/10.18653/v1/2023.findings-emnlp.411)
- \[11\]
Yuanzhi Li, Sébastien Bubeck, Ronen Eldan, Allie Del Giorno, Suriya Gunasekar, and Yin Tat Lee. 2023.
Textbooks are all you need ii: phi-1.5 technical report.
*ArXiv preprint* abs/2309.05463 (2023). [https://arxiv.org/abs/2309.05463](https://arxiv.org/abs/2309.05463)
- \[12\]
Huan Ma, Changqing Zhang, Yatao Bian, Lemao Liu, Zhirui Zhang, Peilin Zhao, Shu Zhang, Huazhu Fu, Qinghua Hu, and Bingzhe Wu. 2023.
Fairness-guided Few-shot Prompting for Large Language Models. In *Advances in Neural Information Processing Systems 36: Annual Conference on Neural Information Processing Systems 2023, NeurIPS 2023, New Orleans, LA, USA, December 10 - 16, 2023*, Alice Oh, Tristan Naumann, Amir Globerson, Kate Saenko, Moritz Hardt, and Sergey Levine (Eds.). [http://papers.nips.cc/paper\_files/paper/2023/hash/8678da90126aa58326b2fc0254b33a8c-Abstract-Conference.html](http://papers.nips.cc/paper_files/paper/2023/hash/8678da90126aa58326b2fc0254b33a8c-Abstract-Conference.html)
- \[13\]
David Maxwell, Leif Azzopardi, and Yashar Moshfeghi. 2019.
The impact of result diversification on search behaviour and performance.
*Information Retrieval Journal* 22, 5 (2019), 422–446.
- \[14\]
Andrew Parry, Debasis Ganguly, and Manish Chandra. 2024.
“In-Context Learning” or: How I learned to stop worrying and love “Applied Information Retrieval”. In *Proceedings of the 47th International ACM SIGIR Conference on Research and Development in Information Retrieval (SIGIR 2024)*. ACM. [doi:10.1145/3626772.3657842](https://doi.org/10.1145/3626772.3657842)
- \[15\]
Marc Pickett, Jeremy Hartman, Ayan Kumar Bhowmick, Raquib-ul Alam, and Aditya Vempaty. 2024.
Better RAG using Relevant Information Gain.
*ArXiv preprint* abs/2407.12101 (2024). [https://arxiv.org/abs/2407.12101](https://arxiv.org/abs/2407.12101)
- \[16\]
Nils Reimers and Iryna Gurevych. 2019.
Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. In *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)*, Kentaro Inui, Jing Jiang, Vincent Ng, and Xiaojun Wan (Eds.). Association for Computational Linguistics, Hong Kong, China, 3982–3992. [doi:10.18653/v1/D19-1410](https://doi.org/10.18653/v1/D19-1410)
- \[17\]
Dwaipayan Roy, Debasis Ganguly, Mandar Mitra, and Gareth J. F. Jones. 2019.
Estimating Gaussian mixture models in the local neighbourhood of embedded word vectors for query performance prediction.
*Inf. Process. Manag.* 56, 3 (2019), 1026–1045.
- \[18\]
Ohad Rubin, Jonathan Herzig, and Jonathan Berant. 2022.
Learning To Retrieve Prompts for In-Context Learning. In *Proceedings of the 2022 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies*, Marine Carpuat, Marie-Catherine de Marneffe, and Ivan Vladimir Meza Ruiz (Eds.). Association for Computational Linguistics, Seattle, United States, 2655–2671. [doi:10.18653/v1/2022.naacl-main.191](https://doi.org/10.18653/v1/2022.naacl-main.191)
- \[19\]
Rodrygo L. T. Santos, Craig Macdonald, and Iadh Ounis. 2010.
Exploiting query reformulations for web search result diversification. In *Proceedings of the 19th International Conference on World Wide Web, WWW 2010, Raleigh, North Carolina, USA, April 26-30, 2010*, Michael Rappa, Paul Jones, Juliana Freire, and Soumen Chakrabarti (Eds.). ACM, 881–890. [doi:10.1145/1772690.1772780](https://doi.org/10.1145/1772690.1772780)
- \[20\]
Nilanjan Sinhababu, Andrew Parry, Debasis Ganguly, Debasis Samanta, and Pabitra Mitra. 2024.
Few-shot Prompting for Pairwise Ranking: An Effective Non-Parametric Retrieval Model.
*ArXiv preprint* abs/2409.17745 (2024). [https://arxiv.org/abs/2409.17745](https://arxiv.org/abs/2409.17745)
- \[21\]
Fangzheng Tian, Debasis Ganguly, and Craig Macdonald. 2025.
Is Relevance Propagated from Retriever to Generator in RAG?. In *ECIR (1) (Lecture Notes in Computer Science, Vol. 15572)*. Springer, 32–48.
- \[22\]
Hugo Touvron, Louis Martin, Kevin Stone, Peter Albert, Amjad Almahairi, Yasmine Babaei, Nikolay Bashlykov, Soumya Batra, Prajjwal Bhargava, Shruti Bhosale, et al. 2023.
Llama 2: Open foundation and fine-tuned chat models.
*ArXiv preprint* abs/2307.09288 (2023). [https://arxiv.org/abs/2307.09288](https://arxiv.org/abs/2307.09288)
- \[23\]
Alex Wang, Amanpreet Singh, Julian Michael, Felix Hill, Omer Levy, and Samuel R. Bowman. 2019.
GLUE: A Multi-Task Benchmark and Analysis Platform for Natural Language Understanding. In *7th International Conference on Learning Representations, ICLR 2019, New Orleans, LA, USA, May 6-9, 2019*. OpenReview.net. [https://openreview.net/forum?id=rJ4km2R5t7](https://openreview.net/forum?id=rJ4km2R5t7)
- \[24\]
Jiacheng Ye, Zhiyong Wu, Jiangtao Feng, Tao Yu, and Lingpeng Kong. 2023.
Compositional Exemplars for In-context Learning. In *International Conference on Machine Learning, ICML 2023, 23-29 July 2023, Honolulu, Hawaii, USA (Proceedings of Machine Learning Research, Vol. 202)*, Andreas Krause, Emma Brunskill, Kyunghyun Cho, Barbara Engelhardt, Sivan Sabato, and Jonathan Scarlett (Eds.). PMLR, 39818–39833. [https://proceedings.mlr.press/v202/ye23c.html](https://proceedings.mlr.press/v202/ye23c.html)
- \[25\]
Yiming Zhang, Shi Feng, and Chenhao Tan. 2022.
Active Example Selection for In-Context Learning. In *Proceedings of the 2022 Conference on Empirical Methods in Natural Language Processing*, Yoav Goldberg, Zornitsa Kozareva, and Yue Zhang (Eds.). Association for Computational Linguistics, Abu Dhabi, United Arab Emirates, 9134–9148. [doi:10.18653/v1/2022.emnlp-main.622](https://doi.org/10.18653/v1/2022.emnlp-main.622)
- \[26\]
Zhuosheng Zhang, Aston Zhang, Mu Li, and Alex Smola. 2023.
Automatic Chain of Thought Prompting in Large Language Models. In *The Eleventh International Conference on Learning Representations, ICLR 2023, Kigali, Rwanda, May 1-5, 2023*. OpenReview.net. [https://openreview.net/pdf?id=5NTt8GFjUHkr](https://openreview.net/pdf?id=5NTt8GFjUHkr)
