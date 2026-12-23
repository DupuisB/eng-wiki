---
title: Contrastive Chain-of-Thought Prompting
url: https://ar5iv.labs.arxiv.org/html/2311.09277
published_at: '2020-01-01'
fetched_at: '2026-12-08T00:02:18.274411+00:00'
tier: 1
research_tag: effective-agent-prompting-2026-12-07
---

# Contrastive Chain-of-Thought Prompting

###### Abstract

Despite the success of chain of thought in enhancing language model reasoning, the underlying process remains less well understood.
Although logically sound reasoning appears inherently crucial for chain of thought, prior studies surprisingly reveal minimal impact when using invalid demonstrations instead.
Furthermore, the conventional chain of thought does not inform language models on what mistakes to avoid, which potentially leads to more errors.
Hence, inspired by how humans can learn from both positive and negative examples, we propose contrastive chain of thought to enhance language model reasoning.
Compared to the conventional chain of thought, our approach provides both valid and invalid reasoning demonstrations, to guide the model to reason step-by-step while reducing reasoning mistakes.
To improve generalization, we introduce an automatic method to construct contrastive demonstrations.
Our experiments on
reasoning benchmarks demonstrate that contrastive chain of thought can serve as a general enhancement of chain-of-thought prompting.<sup>1</sup><sup>1</sup>
          1
          
          
          
        Our code implementation will be released at 
[https://github.com/DAMO-NLP-SG/contrastive-cot](https://github.com/DAMO-NLP-SG/contrastive-cot)

## 1 Introduction

With the trend of large language models (LLMs), massively scaling the model size has enabled greater generalization Brown et al. ([2020](#bib.bib1)) and the emergent ability to perform new tasks when given suitable prompts Wei et al. ([2022a](#bib.bib23)).
However, solely increasing the model size cannot solve complex reasoning tasks Rae et al. ([2022](#bib.bib19)).
To this end, chain-of-thought prompting was proposed to unlock the reasoning ability of LLMs by generating intermediate reasoning steps Wei et al. ([2022b](#bib.bib24)).
In practice, most methods based on chain of thought leverage in-context learning Brown et al. ([2020](#bib.bib1))by prompting the model with demonstrations of the input, chain-of-thought, and output Chu et al. ([2023](#bib.bib3)).

However, despite its success, we lack a thorough understanding of the chain of thought Cooper et al. ([2021](#bib.bib5)).
For example, it was shown that even demonstrations with invalid reasoning can lead to similar performance compared to valid demonstrations Wang et al. ([2023](#bib.bib21))<sup>2</sup><sup>2</sup>
            2
            
            
            
          Note that while chain-of-thought can be performed in a zero-shot fashion with prompts, we focus on the few-shot setting, as it was originally proposed in Wei et al. ([2022b](#bib.bib24))..
Hence, it is not clear how language models learn to reason effectively based on the chain-of-thought demonstrations.
On the other hand,
mistakes in the intermediate steps can compound and derail the reasoning process Ling et al. ([2023](#bib.bib13)).
Any potential error in the reasoning process not only affects the accuracy of the final result but also undermines the trustworthiness of the language model Turpin et al. ([2023](#bib.bib20)).
Thus, it is also important to reduce mistakes in intermediate reasoning steps.

To address the challenges of chain of thought, we are inspired by how humans can learn from positive as well as negative examples.
For instance, when solving a complex task where the intermediate steps are not well-defined, it is useful to learn the correct steps from positive demonstrations, as well as avoiding faults in negative demonstrations.
Hence, we propose contrastive chain of thought, which provides both positive and negative demonstrations to enhance the reasoning of language models.
Naturally, this raises the question of how to design effective negative demonstrations, as well as whether they can be generalized to diverse tasks.
Through our analysis of multiple invalid reasoning types, we design a simple and effective method that can automatically generate contrastive demonstrations from existing valid reasoning chains.
Furthermore, as contrastive chain-of-thought is task-agnostic and compatible with methods such as self-consistency Wang et al. ([2022](#bib.bib22)), we believe that it can serve as a general enhancement of chain of thought.

To measure the effectiveness of contrastive chain of thought, we present evaluations on a wide range of reasoning benchmarks, and find significant benefits.
Notably, compared to conventional chain of thought, we observe improvements of 9.8 and 16.0 points for GSM-8K Cobbe et al. ([2021](#bib.bib4)) and Bamboogle Press et al. ([2023](#bib.bib18)) respectively when using GPT-3.5-Turbo<sup>3</sup><sup>3</sup>
            3
            
            
            
          [https://platform.openai.com/docs/models](https://platform.openai.com/docs/models), a widely used LLM.
Further analysis of the reasoning chains generated from our method also shows significant reduction in errors.

In summary, our main contributions include: (1) We analyse various invalid reasoning types and find that combining positive and negative demonstrations generally boost the effectiveness of chain-of-thought. (2) Based on the analysis above, we propose contrastive chain of thought to enhance language model reasoning. To improve generalization, we also propose an automatic method to construct contrastive demonstrations. (3) Evaluations on multiple reasoning benchmarks demonstrate significant improvements compared to conventional chain of thought.

## 2 Preliminary Study: Effect of Different Types of Contrastive Demonstrations

While chain of thought (CoT) prompting has enhanced the reasoning of large language models, it remains less well understood.
For instance, while sound reasoning seems intuitively important to effective chain of thought, previous work has shown that there is little effect when using invalid demonstrations.
On the other hand, previous works in contrastive learning Khosla et al. ([2020](#bib.bib10)) and alignment Ouyang et al. ([2022](#bib.bib16)) have demonstrated how language models can learn more effectively from both valid and invalid examples.
Hence, we conduct a preliminary study with the following research question: Can invalid reasoning demonstrations be instead used to enhance chain of thought?
Specifically, we aim to study the effect of providing chain-of-thought demonstrations in a “contrastive” manner, i.e., demonstrations containing both valid and invalid rationales.

### 2.1 Components of Chain of Thought

Compared to standard prompting with in-context demonstrations Brown et al. ([2020](#bib.bib1)), chain-of-thought (CoT) prompting Wei et al. ([2022b](#bib.bib24)) includes a rationale for each demonstration example.
Each rationale consists of a series of intermediate reasoning steps, guiding the language model to solve tasks in a step-by-step manner.
Following the formulation of Wang et al. ([2023](#bib.bib21)), we identify two distinct components of each CoT rationale:

- • 
Bridging objects are the symbolic items that the model traverses in order to reach the final solution. For example, the objects could be numbers and equations in arithmetic tasks, or the names of entities in factual tasks.
- • 
Language templates are the textual hints that guide the language model to derive and contextualize the correct bridging objects during the reasoning process.

### 2.2 What is Invalid Chain of Thought?

Given the distinct components of chain of thought, we are now able to systematically identify the aspects which lead to invalid rationales. Concretely there are two main aspects which are applicable to both the language and object components:

- • 
Coherence refers to the correct ordering of steps in a rationale, and is necessary for successful chain of thought. Specifically, as chain of thought is a sequential reasoning process, it is not possible for later steps to be pre-conditions of earlier steps.
- • 
Relevance refers to whether the rationale contains corresponding information from the question. For instance, if the question mentions a person named Leah eating chocolates, it would be irrelevant to discuss a different person cutting their hair.

In addition, following Wang et al. ([2023](#bib.bib21)), we include invalid reasoning as a category of invalid chain of thought, which is neither incoherent nor irrelevant, but contains logical mistakes.
Hence, we aim to study the five main categories of invalid chain-of-thought, as shown in Figure [2](#S1.F2).

### 2.3 Experimental Setup

To conduct the experiments for the preliminary study, we leverage the GSM8K Cobbe et al. ([2021](#bib.bib4)) and Bamboogle Press et al. ([2023](#bib.bib18)) datasets for arithmetic and factual reasoning respectively.
We use the OpenAI Chat Completions API<sup>4</sup><sup>4</sup>
              4
              
              
              
            [https://platform.openai.com/docs/api-reference](https://platform.openai.com/docs/api-reference) which is one of the most popular and well-performing language models with reasonable cost.
Specifically, we use the GPT-3.5-Turbo (0301) version.
To study the effect of contrastive demonstrations under various settings, we evaluate the five main invalid categories as shown in Figure [2](#S1.F2).
Note that we use 4-shot prompting for each dataset, and the chain-of-thought demonstrations are manually constructed by previous works Wei et al. ([2022b](#bib.bib24)); Wang et al. ([2023](#bib.bib21)).
To standardize the prompting process, we use a simplified chain-of-thought prompt format, as shown in Figure [1](#S0.F1).

### 2.4 Preliminary Results

| Prompting Method | GSM8K | Bamboogle | Avg. | 
|---|---|---|---|
| Standard | 27.4 | 11.2 | 19.3 | 
| Chain-of-Thought | 69.2 | 40.8 | 55.0 | 
| w/ Invalid Reasoning | 76.0 | 45.6 | 60.8 | 
| w/ Incoherent Objects | 79.6 | 53.6 | 66.6 | 
| w/ Incoherent Language | 78.8 | 52.8 | 65.8 | 
| w/ Irrelevant Objects | 79.8 | 48.8 | 64.3 | 
| w/ Irrelevant Language | 80.2 | 49.6 | 64.9 | 

| Prompting Method | Arithmetic Reasoning |  |  |  |  | Factual QA |  | 
|---|---|---|---|---|---|---|---|
|  | GSM8K | AQuA | GSM-Hard | SVAMP | ASDIV | Bamboogle | StrategyQA | 
| Standard | 27.4 | 29.5 | 11.2 | 69.3 | 75.8 | 12.0 | 59.4 | 
| CoT | 69.2 | 53.5 | 33.8 | 67.2 | 70.8 | 40.8 | 55.8 | 
| Contrastive CoT | 79.0 (+9.8) | 57.5 (+3.9) | 44.2 (+10.4) | 81.6 (+14.4) | 84.4 (+13.6) | 56.8 (+16.0) | 66.2 (+10.4) | 
| Standard-SC | 28.0 | 29.9 | 11.0 | 69.0 | 76.0 | 11.2 | 59.6 | 
| CoT-SC | 71.0 | 55.9 | 34.0 | 71.6 | 74.0 | 40.8 | 57.0 | 
| Contrastive CoT-SC | 86.2 (+15.2) | 71.7 (+15.7) | 50.0 (+16.0) | 85.2 (+13.6) | 89.6 (+15.6) | 58.4 (+17.6) | 69.6 (+12.6) | 

| Dataset | Type | $\|$Train$\|$ | $\|$Test$\|$ | 
|---|---|---|---|
| GSM8K | Arithmetic Reasoning | 4 | 500 | 
| AQuA | Arithmetic Reasoning | 4 | 254 | 
| GSM-Hard | Arithmetic Reasoning | 4 | 500 | 
| SVAMP | Arithmetic Reasoning | 4 | 500 | 
| ASDIV | Arithmetic Reasoning | 4 | 500 | 
| Bamboogle | Factual QA | 4 | 125 | 
| StrategyQA | Factual QA | 4 | 500 | 

Based on the preliminary results in Table [1](#S2.T1), we observe significant gains across all invalid rationale categories compared to conventional chain-of-thought.
Notably, leveraging chain of thought with contrastive demonstrations containing incoherent objects yields
the highest average performance on GSM8K and Bamboogle.
This suggests that language models are better able to learning step-by-step reasoning when provided with both valid and invalid rationales.
Hence, we believe that contrastive demonstrations have the potential to greatly enhance language model reasoning ability.

## 3 Contrastive Chain of Thought

Chain-of-thought (CoT) prompting, as evidenced by prior research, has indeed elevated the reasoning capabilities of large language models Wei et al. ([2022b](#bib.bib24)).
However, a comprehensive understanding of this phenomenon is still lacking.
Although logically sound reasoning appears to be inherently crucial for chain of thought, prior studies surprisingly reveal minimal impact when employing invalid demonstrations.
To this end, based on our preliminary study in Section [2](#S2), we found that providing both valid and invalid reasoning demonstrations in a “contrastive” manner greatly improves reasoning performance.
However, this approach may not generalize well to new tasks, as it requires manual construction of the invalid rationales.

Thus, we propose a general prompting method known as contrastive chain of thought, which includes automatic construction of contrastive demonstrations.
Figure [3](#S2.F3) presents an overview of our approach.
Specifically, the language model is provided with the question, ground truth answer explanation and incorrect answer explanation.
Compared to standard prompting, our method enables models to perform more complex reasoning by decomposing problems into intermediate steps. Compared to conventional chain-of-thought prompting, our method contrasts the valid and invalid answer explanations, guiding the model to generate more accurate reasoning chains.

Concretely, given a small set of $n$ in-context demonstration examples $D=\{E_{1},\ldots,E_{|n|}\}$, and a query $Q$, the goal of the model is to generate a suitable answer $A$. For standard prompting, the demonstration examples consist of just the question and answer, i.e., $E_{j}=(Q_{j},A_{j})$. On the other hand, chain-of-thought is a more advanced prompting method that guides the model with intermediate reasoning steps $T$. As shown in the figure above, the reasoning steps $T$ typically consist of multiple sentences where each sentence describes one reasoning step. Hence, chain-of-thought prompting examples consist of the question, reasoning steps, and final answer, i.e., $E_{j}=(Q_{j},T_{j},A_{j})$. However, the model does not know what faults to avoid in conventional chain-of-thought, which could lead to increased mistakes and error propagation. Hence, our contrastive chain of thought method provides both the correct and incorrect reasoning steps in the demonstration examples, i.e., $E_{j}=(Q_{j},T_{j,+},A_{j,+},T_{j,-},A_{j,-})$.

To obtain the correct reasoning steps $T_{+}$ for the demonstration examples, we use the annotated examples from the previous chain-of-thought works.
For the incorrect reasoning steps $T_{-}$, we automatically construct it from the correct reasoning steps $T_{+}$, based on the "Incoherent Objects" category in Section [2](#S2).
Concretely, we use an existing entity recognition model<sup>5</sup><sup>5</sup>
            5
            
            
            
          [https://spacy.io/models/en#en\_core\_web\_trf](https://spacy.io/models/en#en_core_web_trf) to extract the object spans such as numbers, equations, or persons from a given chain-of-thought rationale.
Consequently, we randomly shuffle the position of the objects within the rationale, thus constructing a rationale with incoherent bridging objects.
Note that when testing with a new question, only the question and demonstration examples are provided to the model, and the model must generate its own reasoning steps before producing the final answer.

## 4 Experiments

### 4.1 Experimental Setup

We focus our study on two main types of reasoning tasks: arithmetic reasoning and factual question answering (QA).
For arithmetic reasoning, we conduct experiments on a range of datasets including GSM8K Cobbe et al. ([2021](#bib.bib4)), AQuA Ling et al. ([2017](#bib.bib12)), GSM-Hard Gao et al. ([2023](#bib.bib7)), SVAMP Patel et al. ([2021](#bib.bib17)), and ASDIV Miao et al. ([2020](#bib.bib15)).
For factual QA, we include two datasets: Bamboogle Press et al. ([2023](#bib.bib18)) and StrategyQA Geva et al. ([2021](#bib.bib8)).
To maintain a reasonable computing budget, we limit each dataset to a maximum of 500 test samples through random sampling.
For datasets that contain less than 500 test samples, we instead use all available test samples.
The datasets’ details are included in Table [3](#S2.T3).
Regarding model and prompting details, we use the same experimental setup as for our preliminary study in Section [2](#S2).

### 4.2 Main Results

To assess the effectiveness of our method, we evaluate on several reasoning tasks and report the main results in Table [2](#S2.T2).
Our main findings are as follows:

#### Contrastive CoT demonstrates consistent improvements over conventional CoT.

Contrastive CoT consistently outperforms conventional CoT across the datasets in both arithmetic and factual reasoning categories. Notably, we observe substantial gains of more than 10 points on GSM-Hard, SVAMP, ASDIV, Bamboogle and StrategyQA. Thus, the consistent and significant performance improvements demonstrate the general effectiveness of our proposed method. As contrastive chain of thought can be automatically constructed from existing rationales, the annotation cost is the same as conventional chain of thought. Hence, it can be viewed as a general enhancement of chain of thought.

#### Contrastive CoT is more effective when applied with self-consistency.

As self-consistency Wang et al. ([2022](#bib.bib22)) is a popular decoding strategy to boost the chain-of-thought performance of large language models, we are interested to see if contrastive chain of thought can benefit similarly from self-consistency.
In general, we observe that self-consistency further enhances the performance of contrastive CoT. This enhancement is particularly evident in the case of the AQuA dataset. While contrastive CoT alone results in a modest performance improvement of 4.0%, applying self-consistency amplifies this gain significantly, achieving an additional improvement of 14.2%.

## 5 Related Work

#### Large Language Models

Recent developments in large language models have shown that massively scaling the size and training data of models can greatly improve generalization Kaplan et al. ([2020](#bib.bib9)).
Notably, large language models have been shown to generalize to new tasks when given suitable prompts and demonstrations Brown et al. ([2020](#bib.bib1)).
This has brought about a new paradigm of leveraging language models for tasks without the need for additional training Liu et al. ([2023](#bib.bib14)).
However, simply scaling language models has not been sufficient to attain good performance on challenging tasks such as arithmetic reasoning and factual question answering Wei et al. ([2022b](#bib.bib24)).
Hence, in this work, we focus on enhancing the reasoning ability of large language models through prompts.

#### Chain of Thought

Chain-of-thought prompting was introduced by Wei et al. ([2022b](#bib.bib24)) to enhance language model reasoning by generating intermediate steps.
Notably, this has inspired numerous works that build upon this direction of step-by-step reasoning.
For instance, automatic chain-of-thought Zhang et al. ([2023](#bib.bib25)) was proposed to address the challenges in manually annotating chain-of-thought demonstrations.
On the other hand, it was shown that specific prompts such as “Let’s think step-by-step” can enable language models to perform chain-of-thought in a zero-shot manner, without any demonstrations Kojima et al. ([2022](#bib.bib11)).
In addition, challenging problems can be decomposed into multiple sub-problems Zhou et al. ([2023](#bib.bib26)), or even into code programs that can be automatically executed Gao et al. ([2023](#bib.bib7)).
Despite the progress in chain-of-thought on multiple fronts, we still lack a rigorous understanding of the underlying mechanism Turpin et al. ([2023](#bib.bib20)); Feng et al. ([2023](#bib.bib6)).
In this work, inspired by the findings of previous works regarding invalid demonstrations, we propose contrastive chain-of-thought to enhance language model reasoning.
As contrastive chain-of-thought leverages both valid and invalid reasoning demonstrations, we believe this may encourage other researchers to fundamentally rethink the chain-of-thought process.

#### Learning from Negative Examples

While chain-of-thought prompting typically involves only valid demonstrations, it is not clear whether invalid demonstrations can also benefit the reasoning process Wang et al. ([2023](#bib.bib21)).
On the other hand, learning from negative or invalid samples is not new.
For instance, contrastive learning is a well-established deep learning approach that encourages models to distinguish between “positive” and “negative” samples, thus learning better representations Khosla et al. ([2020](#bib.bib10)).
Similarly, reinforcement learning from human feedback (RLHF) trains a reward model based on positive and negative samples of human preference data Ouyang et al. ([2022](#bib.bib16)); Christiano et al. ([2017](#bib.bib2)).
Hence, inspired by the previous approaches, we propose contrastive chain-of-thought, a general enhancement of chain-of-thought prompting, by enabling models to learn from both valid and invalid reasoning demonstrations.

## 6 Conclusions

In this work, we have explored the effect of leveraging invalid reasoning demonstrations for enhancing chain of thought. Through our preliminary study on different invalid chain-of-thought categories, we found that providing both valid and invalid demonstrations in a contrastive manner greatly improves reasoning ability in language models. To overcome the challenge of manually annotating invalid rationales, we propose contrastive chain of thought, a general prompting method which can automatically construct contrastive demonstrations from existing rationales. Through experiments on several reasoning tasks, we find contrastive chain of thought to be a general enhancement of chain-of-thought prompting. Further investigation into alternative forms of chain-of-thought prompting will hopefully inspire future advancements in language-based reasoning.

## References

- Brown et al. (2020)
Tom Brown, Benjamin Mann, Nick Ryder, Melanie Subbiah, Jared D Kaplan, Prafulla Dhariwal, Arvind Neelakantan, Pranav Shyam, Girish Sastry, Amanda Askell, Sandhini Agarwal, Ariel Herbert-Voss, Gretchen Krueger, Tom Henighan, Rewon Child, Aditya Ramesh, Daniel Ziegler, Jeffrey Wu, Clemens Winter, Chris Hesse, Mark Chen, Eric Sigler, Mateusz Litwin, Scott Gray, Benjamin Chess, Jack Clark, Christopher Berner, Sam McCandlish, Alec Radford, Ilya Sutskever, and Dario Amodei. 2020.
[Language models are few-shot learners](https://proceedings.neurips.cc/paper_files/paper/2020/file/1457c0d6bfcb4967418bfb8ac142f64a-Paper.pdf).
In *Advances in Neural Information Processing Systems*, volume 33, pages 1877–1901. Curran Associates, Inc.
- Christiano et al. (2017)
Paul F Christiano, Jan Leike, Tom Brown, Miljan Martic, Shane Legg, and Dario Amodei. 2017.
[Deep reinforcement learning from human preferences](https://proceedings.neurips.cc/paper_files/paper/2017/file/d5e2c0adad503c91f91df240d0cd4e49-Paper.pdf).
In *Advances in Neural Information Processing Systems*, volume 30. Curran Associates, Inc.
- Chu et al. (2023)
Zheng Chu, Jingchang Chen, Qianglong Chen, Weijiang Yu, Tao He, Haotian Wang, Weihua Peng, Ming Liu, Bing Qin, and Ting Liu. 2023.
[A survey of chain of thought reasoning: Advances, frontiers and future](http://arxiv.org/abs/2309.15402).
- Cobbe et al. (2021)
Karl Cobbe, Vineet Kosaraju, Mohammad Bavarian, Mark Chen, Heewoo Jun, Lukasz Kaiser, Matthias Plappert, Jerry Tworek, Jacob Hilton, Reiichiro Nakano, Christopher Hesse, and John Schulman. 2021.
[Training verifiers to solve math word problems](http://arxiv.org/abs/2110.14168). *CoRR*, abs/2110.14168.
- Cooper et al. (2021)
Nathan Cooper, Carlos Bernal-Cárdenas, Oscar Chaparro, Kevin Moran, and Denys Poshyvanyk. 2021.
[It takes two to tango: Combining visual and textual information for detecting duplicate video-based bug reports](http://arxiv.org/abs/2101.09194). *CoRR*, abs/2101.09194.
- Feng et al. (2023)
Guhao Feng, Bohang Zhang, Yuntian Gu, Haotian Ye, Di He, and Liwei Wang. 2023.
[Towards revealing the mystery behind chain of thought: A theoretical perspective](https://openreview.net/forum?id=qHrADgAdYu).
In *Thirty-seventh Conference on Neural Information Processing Systems*.
- Gao et al. (2023)
Luyu Gao, Aman Madaan, Shuyan Zhou, Uri Alon, Pengfei Liu, Yiming Yang, Jamie Callan, and Graham Neubig. 2023.
[PAL: Program-aided language models](https://proceedings.mlr.press/v202/gao23f.html).
In *Proceedings of the 40th International Conference on Machine Learning*, volume 202 of *Proceedings of Machine Learning Research*, pages 10764–10799. PMLR.
- Geva et al. (2021)
Mor Geva, Daniel Khashabi, Elad Segal, Tushar Khot, Dan Roth, and Jonathan Berant. 2021.
[Did aristotle use a laptop? a question answering benchmark with implicit reasoning strategies](https://doi.org/10.1162/tacl_a_00370). *Transactions of the Association for Computational Linguistics*, 9:346–361.
- Kaplan et al. (2020)
Jared Kaplan, Sam McCandlish, Tom Henighan, Tom B. Brown, Benjamin Chess, Rewon Child, Scott Gray, Alec Radford, Jeffrey Wu, and Dario Amodei. 2020.
[Scaling laws for neural language models](http://arxiv.org/abs/2001.08361). *CoRR*, abs/2001.08361.
- Khosla et al. (2020)
Prannay Khosla, Piotr Teterwak, Chen Wang, Aaron Sarna, Yonglong Tian, Phillip Isola, Aaron Maschinot, Ce Liu, and Dilip Krishnan. 2020.
[Supervised contrastive learning](https://proceedings.neurips.cc/paper_files/paper/2020/file/d89a66c7c80a29b1bdbab0f2a1a94af8-Paper.pdf).
In *Advances in Neural Information Processing Systems*, volume 33, pages 18661–18673. Curran Associates, Inc.
- Kojima et al. (2022)
Takeshi Kojima, Shixiang Shane Gu, Machel Reid, Yutaka Matsuo, and Yusuke Iwasawa. 2022.
[Large language models are zero-shot reasoners](https://openreview.net/forum?id=e2TBb5y0yFf).
In *Advances in Neural Information Processing Systems*.
- Ling et al. (2017)
Wang Ling, Dani Yogatama, Chris Dyer, and Phil Blunsom. 2017.
[Program induction by rationale generation: Learning to solve and explain algebraic word problems](https://doi.org/10.18653/v1/P17-1015).
In *Proceedings of the 55th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*, pages 158–167, Vancouver, Canada. Association for Computational Linguistics.
- Ling et al. (2023)
Zhan Ling, Yunhao Fang, Xuanlin Li, Zhiao Huang, Mingu Lee, Roland Memisevic, and Hao Su. 2023.
[Deductive verification of chain-of-thought reasoning](https://openreview.net/forum?id=I5rsM4CY2z).
In *Thirty-seventh Conference on Neural Information Processing Systems*.
- Liu et al. (2023)
Pengfei Liu, Weizhe Yuan, Jinlan Fu, Zhengbao Jiang, Hiroaki Hayashi, and Graham Neubig. 2023.
[Pre-train, prompt, and predict: A systematic survey of prompting methods in natural language processing](https://doi.org/10.1145/3560815). *ACM Comput. Surv.*, 55(9).
- Miao et al. (2020)
Shen-yun Miao, Chao-Chun Liang, and Keh-Yih Su. 2020.
[A diverse corpus for evaluating and developing English math word problem solvers](https://doi.org/10.18653/v1/2020.acl-main.92).
In *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics*, pages 975–984, Online. Association for Computational Linguistics.
- Ouyang et al. (2022)
Long Ouyang, Jeffrey Wu, Xu Jiang, Diogo Almeida, Carroll Wainwright, Pamela Mishkin, Chong Zhang, Sandhini Agarwal, Katarina Slama, Alex Gray, John Schulman, Jacob Hilton, Fraser Kelton, Luke Miller, Maddie Simens, Amanda Askell, Peter Welinder, Paul Christiano, Jan Leike, and Ryan Lowe. 2022.
[Training language models to follow instructions with human feedback](https://openreview.net/forum?id=TG8KACxEON).
In *Advances in Neural Information Processing Systems*.
- Patel et al. (2021)
Arkil Patel, Satwik Bhattamishra, and Navin Goyal. 2021.
[Are NLP models really able to solve simple math word problems?](https://doi.org/10.18653/v1/2021.naacl-main.168) In *Proceedings of the 2021 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies*, pages 2080–2094, Online. Association for Computational Linguistics.
- Press et al. (2023)
Ofir Press, Muru Zhang, Sewon Min, Ludwig Schmidt, Noah A. Smith, and Mike Lewis. 2023.
[Measuring and narrowing the compositionality gap in language models](https://openreview.net/forum?id=PUwbwZJz9dO).
- Rae et al. (2022)
Jack W. Rae, Sebastian Borgeaud, Trevor Cai, Katie Millican, Jordan Hoffmann, Francis Song, John Aslanides, Sarah Henderson, Roman Ring, Susannah Young, Eliza Rutherford, Tom Hennigan, Jacob Menick, Albin Cassirer, Richard Powell, George van den Driessche, Lisa Anne Hendricks, Maribeth Rauh, Po-Sen Huang, Amelia Glaese, Johannes Welbl, Sumanth Dathathri, Saffron Huang, Jonathan Uesato, John Mellor, Irina Higgins, Antonia Creswell, Nat McAleese, Amy Wu, Erich Elsen, Siddhant Jayakumar, Elena Buchatskaya, David Budden, Esme Sutherland, Karen Simonyan, Michela Paganini, Laurent Sifre, Lena Martens, Xiang Lorraine Li, Adhiguna Kuncoro, Aida Nematzadeh, Elena Gribovskaya, Domenic Donato, Angeliki Lazaridou, Arthur Mensch, Jean-Baptiste Lespiau, Maria Tsimpoukelli, Nikolai Grigorev, Doug Fritz, Thibault Sottiaux, Mantas Pajarskas, Toby Pohlen, Zhitao Gong, Daniel Toyama, Cyprien de Masson d’Autume, Yujia Li, Tayfun Terzi, Vladimir Mikulik, Igor Babuschkin, Aidan Clark, Diego de Las Casas, Aurelia Guy, Chris Jones,
James Bradbury, Matthew Johnson, Blake Hechtman, Laura Weidinger, Iason Gabriel, William Isaac, Ed Lockhart, Simon Osindero, Laura Rimell, Chris Dyer, Oriol Vinyals, Kareem Ayoub, Jeff Stanway, Lorrayne Bennett, Demis Hassabis, Koray Kavukcuoglu, and Geoffrey Irving. 2022.
[Scaling language models: Methods, analysis & insights from training gopher](http://arxiv.org/abs/2112.11446).
- Turpin et al. (2023)
Miles Turpin, Julian Michael, Ethan Perez, and Samuel R. Bowman. 2023.
[Language models don’t always say what they think: Unfaithful explanations in chain-of-thought prompting](https://openreview.net/forum?id=bzs4uPLXvi).
In *Thirty-seventh Conference on Neural Information Processing Systems*.
- Wang et al. (2023)
Boshi Wang, Sewon Min, Xiang Deng, Jiaming Shen, You Wu, Luke Zettlemoyer, and Huan Sun. 2023.
[Towards understanding chain-of-thought prompting: An empirical study of what matters](https://doi.org/10.18653/v1/2023.acl-long.153).
In *Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*, pages 2717–2739, Toronto, Canada. Association for Computational Linguistics.
- Wang et al. (2022)
Xuezhi Wang, Jason Wei, Dale Schuurmans, Quoc Le, Ed Huai hsin Chi, and Denny Zhou. 2022.
[Self-consistency improves chain of thought reasoning in language models](https://api.semanticscholar.org/CorpusID:247595263). *ArXiv*, abs/2203.11171.
- Wei et al. (2022a)
Jason Wei, Yi Tay, Rishi Bommasani, Colin Raffel, Barret Zoph, Sebastian Borgeaud, Dani Yogatama, Maarten Bosma, Denny Zhou, Donald Metzler, Ed Huai hsin Chi, Tatsunori Hashimoto, Oriol Vinyals, Percy Liang, Jeff Dean, and William Fedus. 2022a.
[Emergent abilities of large language models](https://api.semanticscholar.org/CorpusID:249674500). *Trans. Mach. Learn. Res.*, 2022.
- Wei et al. (2022b)
Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, brian ichter, Fei Xia, Ed H. Chi, Quoc V Le, and Denny Zhou. 2022b.
[Chain of thought prompting elicits reasoning in large language models](https://openreview.net/forum?id=_VjQlMeSB_J).
In *Advances in Neural Information Processing Systems*.
- Zhang et al. (2023)
Zhuosheng Zhang, Aston Zhang, Mu Li, and Alex Smola. 2023.
[Automatic chain of thought prompting in large language models](https://openreview.net/forum?id=5NTt8GFjUHkr).
In *The Eleventh International Conference on Learning Representations*.
- Zhou et al. (2023)
Denny Zhou, Nathanael Schärli, Le Hou, Jason Wei, Nathan Scales, Xuezhi Wang, Dale Schuurmans, Claire Cui, Olivier Bousquet, Quoc V Le, and Ed H. Chi. 2023.
[Least-to-most prompting enables complex reasoning in large language models](https://openreview.net/forum?id=WZH7099tgfM).
In *The Eleventh International Conference on Learning Representations*.
