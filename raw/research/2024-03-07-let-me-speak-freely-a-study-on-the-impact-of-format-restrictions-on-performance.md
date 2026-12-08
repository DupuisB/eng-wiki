---
title: Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance
  of Large Language Models
url: https://ar5iv.labs.arxiv.org/html/2408.02442
published_at: '2024-03-07'
fetched_at: '2026-12-08T00:02:19.144040+00:00'
tier: 1
research_tag: effective-agent-prompting-2026-12-07
---

# Let Me Speak Freely? A Study on the Impact of 

Format Restrictions on Performance of Large Language Models

###### Abstract

Structured generation, the process of producing content in standardized formats like JSON and XML, is widely utilized in real-world applications to extract key output information from large language models (LLMs).
This study investigates whether such constraints on generation space impact LLMs’ abilities, including reasoning and domain knowledge comprehension.
Specifically, we evaluate LLMs’ performance when restricted to adhere to structured formats versus generating free-form responses across various common tasks.
Surprisingly, we observe a significant decline in LLMs’ reasoning abilities under format restrictions.
Furthermore, we find that stricter format constraints generally lead to greater performance degradation in reasoning tasks. Our code and results are available online.<sup>1</sup><sup>1</sup>
          1
          
          
          
        [https://github.com/appier-research/structure-gen](https://github.com/appier-research/structure-gen)

## 1 Introduction

The few-shot in-context learning Brown et al. ([2020](#bib.bib1)) and instruction-following Wei et al. ([2021](#bib.bib24)) capabilities of large language models (LLMs) have allowed them to solve downstream tasks out of the box.
However, a major obstacle to incorporating LLMs into industrial applications is their lack of adherence to standardized output formats.
This inconsistency complicates output parsing and undermines the reliability of these models.

One common approach to overcoming this obstacle is structured generation, which involves providing output in standardized formats like JSON or XML through format restrictions.
These restrictions can be implemented in various ways, such as instructing LLMs to adhere to specified formats with format-restricting instructions, or using industrial solutions like JSON mode OpenAI ([2024](#bib.bib14)); Gemini ([2024](#bib.bib4)), Instructor Liu ([2024](#bib.bib10)), or Guardrails PrefectHQ ([2024](#bib.bib15)).
These strategies simplify parsing workflows and streamline the integration of LLMs into real-world applications.

Due to the growing demand for structured generation, the research community has shown increased interest in investigating LLMs’ format-following abilities.
For example, IFEval Zhou et al. ([2023](#bib.bib29)), INFOBENCH Qin et al. ([2024](#bib.bib16)), and FOFO Xia et al. ([2024](#bib.bib28)) focus on evaluating LLMs’ instruction-following capabilities, including format adherence.
However, these studies do not address a critical question for industrial applications: Do format-restricting instructions affect the quality of LLMs’ generated content?
In other words, they fail to explore whether format restrictions degrade LLMs’ performance, which has great business impacts.
This performance degradation is shown in Figure [1](#S1.F1).

In this work, we address the aforementioned research question through extensive empirical experiments. We present a comprehensive analysis of the potential impacts of format-restricting instructions on LLMs’ performance across a wide range of tasks. The formats studied include commonly used schemas such as JSON, XML, and YAML. To the best of our knowledge, this is the first systematic investigation into the relationship between format-restricting instructions and the quality of generated content. Our contributions are twofold:

- • 
We observe declines in LLMs’ reasoning abilities under format restrictions, with stricter constraints generally leading to greater performance degradation in reasoning tasks.
- • 
We offer insights into why performance degrades due to format constraints and propose simple approaches to mitigate these issues, thereby achieving both consistent formats and optimal performance.
- • 
We explore not only JSON but also other commonly used schemas like XML and YAML. Additionally, we test three different format-restricting strategies: constrained decoding, format-restricting instructions, and NL-to-Format, all of which are applicable to industrial settings.

## 2 Methodology for Structured Generation

To study different levels of format restrictions on downstream performance, we adopt the following three common methodologies in our experiments:

Constrained Decoding (JSON-mode):
Constrained decoding is a technique that limits the output of LLMs by enforcing predefined token space during the generation process.
Among mainstream LLM providers, JSON mode is a widely implemented instance of this technique, especially due to its extensive use in industrial settings.
This mode, available as a hyperparameter flag in OpenAI and Gemini APIs, ensures the output is valid JSON.
It is assumed that the implementation is similar to the constrained decoding methods described by (Willard and Louf, [2023](#bib.bib26); Koo et al., [2024](#bib.bib9)), and provided in Text-Generation-Inference<sup>2</sup><sup>2</sup>
            2
            
            
            
          [https://github.com/huggingface/text-generation-inference](https://github.com/huggingface/text-generation-inference).

Format-Restricting Instructions (FRI): They direct the LLM to generate responses in standardized formats such as JSON, XML, and YAML, adhering to specified schemas. These instructions ensure that the generated output follows a structured format, facilitating the extraction and evaluation of the final answer. This approach is more relaxed than constrained decoding, as it does not enforce a predefined token space.

NL-to-Format: This two-step process first instructs the LLM to answer the question in natural language, and then instructs it to convert its response into the target format schema. As the most relaxed version of structured generation, this method decouples content generation from format adherence, aiming to maintain the performance of unrestricted natural language responses while still providing structured output.

## 3 Experiments

### 3.1 Datasets

We adopt datasets from various domains, categorized by the primary skills they assess:

#### 3.1.1 Reasoning Tasks

GSM8K (Cobbe et al., [2021](#bib.bib3)): A collection of mathematical problems set in natural language contexts, reflecting daily life scenarios. This dataset challenges LLMs to generate necessary intermediate reasoning steps.

Last Letter Concatenation (Wei et al., [2022](#bib.bib25)): This task requires LLMs to produce a string by concatenating the last letters of a sequence of words, testing their ability to perform symbolic reasoning.

Shuffled Objects (Ghazal et al., [2013](#bib.bib5)): This evaluate set from BigBench evaluates the ability to infer the final state given an initial state and a sequence of shuffling events. We use the entire validation set in our experiments.

#### 3.1.2 Classification Tasks

DDXPlus (Tchango et al., [2022](#bib.bib18)): A multiple-choice medical diagnosis dataset where LLMs must select the most appropriate diagnosis from 49 possible diseases based on a given patient profile. We use a subset provided by StreamBench (Wu et al., [2024](#bib.bib27)) due to the extensive number of questions.

MultiFin (Jørgensen et al., [2023](#bib.bib7)): A multi-choice financial dataset that requires classifying a given paragraph into one of five categories.

Sports Understanding (Ghazal et al., [2013](#bib.bib5)): This task from BigBench tests LLMs’ ability to determine whether an artificially constructed sentence relating to sports is plausible or implausible.

### 3.2 Output Format

When designing the output format for each format, we wish to keep the schema simple; hence, we limit the number of key-value pairs for each dataset to 2: reasoning and answer fields. On top of this limitation, we permute the naming of the field names (e.g., "reasoning", "step-by-step reasoning").

While the outputs in our study may appear simplistic, converting Large Language Model (LLM) responses to a desired format is not trivial in practice. LLMs’ output often deviates from instructions, necessitating complex parsing code to handle various response variations and edge cases, particularly when separating reasoning from the final answer. This problem is exacerbated when switching between different LLMs, as each model may have its own preferred output format, potentially breaking existing parser code. We have encountered this issue numerous times when building LLM applications, often resorting to instructing LLMs to respond in structured formats (e.g., JSON) to reduce the complexity of our parser code.

Our choice of simple output structures (one reasoning and one final answer field) was deliberate, allowing us to focus on the impact of structural bias on LLM reasoning ability, which is the primary aim of our work. We acknowledge that exploring LLM robustness with more complex output structures would be valuable. We have noted this as an important direction for future research.

### 3.3 Model

For all experiments, we compare gpt-3.5-turbo-0125  OpenAI ([2023](#bib.bib13)), claude-3-haiku-20240307 (Team, [2024a](#bib.bib19)), gemini-1.5-flash (Team et al., [2023](#bib.bib20)). For open weights model we use LLaMA-3-8B-Instruct (Team, [2024b](#bib.bib22)) and Gemma-2-9B-Instruct (Team et al., [2024](#bib.bib21)) inference using Text-Generation-Server for its support in JSON mode<sup>3</sup><sup>3</sup>
                3
                
                
                
              [https://github.com/huggingface/text-generation-inference/pull/1938](https://github.com/huggingface/text-generation-inference/pull/1938).

### 3.4 Evaluation method

Metrics. To assess the performance of the models across the diverse range of tasks, we employ task-specific evaluation metrics. For the classification-based tasks (Sports Understanding, DDXPlus, Natural Instruction Task 280, and MultiFin), we use accuracy as the primary metric. For the Last Letter Concatenation and GSM8K, we utilize the exact match metric where the final answer must be the extact string match with the actual answer.

Perfect Text Parser.
To disentangle format errors from the actual performance of the generated content, we use an LLM prompted to extract the final answer from the text, rather than relying on regex or string parsers.
This approach acts as a perfect parser, minimizing errors introduced when switching between different models.
Our ablation study, comparing different models, found that claude-3-haiku-20240307 is the most consistent when using gpt-4-turbo as a human reference, compared to four other low-cost APIs. Detailed comparison between gpt-4-turbo between human parsed answers as well as comparison of other LLMs can be found in Appendix [B](#A2).

Consideration for Prompt Sensitivity.
Previous studies (Chen et al., [2023](#bib.bib2); Sclar et al., [2023](#bib.bib17); Zhu et al., [2023](#bib.bib30); Mizrahi et al., [2024](#bib.bib12)) have shown that LLMs are sensitive to slight variations in prompts.
To account for this, we evaluate our approach by nine prompt combinations: three task descriptions and three JSON, XML, and YAML schemas with slight variations in wording or format.
For natural language prompting, we include three variations in text formats (e.g., Give your reason first followed by your answers).
Details of the task description prompts and FRI prompts can be found in Appendix [G](#A7).

## 4 Main Results

### 4.1 Impact of Format Restriction on Final Results

We investigate the effects of format restrictions on LLM performance by examining three progressively relaxed prompting approaches: JSON-mode, FRI, and NL-to-Format conversion.

We evaluate these approaches on datasets with exact match scores: GSM8K and Last Letter Concatenation presented in Figure [2](#S3.F2). Surprisingly, JSON-mode performs significantly worse than FRI (JSON) on the Last Letter task. Upon inspection, we found that 100% of GPT 3.5 Turbo JSON-mode responses placed the "answer" key before the "reason" key, resulting in zero-shot direct answering instead of zero-shot chain-of-thought reasoning.

Comparing NL-to-Format with unrestricted Natural Language responses, we observe nearly identical performance across most models, as both derive answers from the same initial natural language response. However, NL-to-Format occasionally introduces generation errors, leading to slightly lower performance for LLaMA 3 8B Instruct, while other models maintain consistent scores across both settings.

These findings suggest that the degree and implementation of format restrictions can significantly impact LLM performance, particularly in reasoning tasks. The order of keys in structured outputs and the decoupling of reasoning from format adherence emerge as important factors in maintaining LLM capabilities while providing structured responses.

When evaluating classification datasets, we observe a different trend compared to reasoning tasks, as illustrated in Figure [3](#S3.F3). Notably, in the DDXPlus dataset, Gemini 1.5 Flash demonstrates a significant performance boost when JSON-mode is enabled. Across other classification datasets, JSON-mode performs competitively, and in some cases, surpasses the other three methodologies.

We hypothesize that JSON-mode improves classification task performance by constraining possible answers resulted in reducing errors in answer selection. Conversely, natural language responses may introduce distractions, leading to parsing errors. These findings suggest format restrictions’ impact on LLM performance is task-dependent: stringent formats may hinder reasoning-intensive tasks but enhance accuracy in classification tasks requiring structured outputs.

## 5 Discussion

### 5.1 Impact on looser format restriction

To further investigate the effects of format restrictions, we examine a variation of the Soft Restrict setting where we remove the schema restriction from the prompt description. Instead of providing a specific schema (e.g., "Reply your answer in JSON format with the following schema: { "reason": …, "answer": … }"), we simply instruct the LLM to output in the target format language (e.g., "Reply your answer in JSON format.").
Table [1](#S5.T1) illustrates the effects of removing the schema restriction on the GSM8K dataset. We observe significant improvements in average scores and lower standard deviations across different prompt perturbations for Claude 3 Haiku, GPT-3.5 Turbo, and LLaMA 3 8B Instruct. These results suggest that while structured outputs can be beneficial for downstream processing, overly restrictive schemas may hinder LLM performance, particularly in reasoning-intensive tasks.

This finding suggests that a balance must be struck between the desire for easily parseable, structured outputs and the need to preserve the LLM’s inherent reasoning abilities. Practitioners may want to consider using looser format restrictions when dealing with complex reasoning tasks, while still maintaining some level of structure to facilitate downstream processing.

| Model | Text | JSON | XML | YAML | 
|---|---|---|---|---|
| gemini-1.5-flash | 89.33 | 89.66 | 89.26 | 89.21 | 
|  | (0.8) | (0.3) | (0.3) | (0.4) | 
| + schema constraint | - | 89.21 | 88.20 | 87.42 | 
|  | - | (1.5) | (2.2) | (3.7) | 
| claude-3-haiku | 86.51 | 86.99 | 86.96 | 82.89 | 
|  | (0.8) | (0.2) | (0.6) | (5.7) | 
| + schema constraint | - | 23.44 | 79.76 | 80.63 | 
|  | - | (22.9) | (7.0) | (2.8) | 
| gpt-3.5-turbo | 75.99 | 74.70 | 60.45 | 71.58 | 
|  | (3.1) | (1.1) | (7.2) | (3.0) | 
| + schema constraint | - | 49.25 | 45.06 | 73.85 | 
|  | - | (12.0) | (19.9) | (5.6) | 
| LLaMA-3-8B | 75.13 | 64.67 | 65.07 | 69.41 | 
|  | (0.9) | (2.23) | (0.56) | (0.95) | 
| + schema constraint | - | 48.90 | 56.74 | 46.08 | 
|  | - | (6.7) | (8.3) | (16.8) | 

### 5.2 Comparison Across Different Formats

In this section we ablate the format language by comparing not just JSON but also XML and YAML format. Since all 3 language comes in different grammar syntax rules and restriction. We expect each models might perform differently for example Claude-3-Haiku uses XML for tool use schema.

On hindsight we do not see any structure format which consistency stands out from others which generalized across all models in Figure [4](#S5.F4). For Gemini model, we found JSON is more consistent however it does not always outperform other format for example Claude-3-Haiku.

In Table [11](#A6.T11) we found in classification task JSON-mode performs much better than text due to the restriction on answer space. However in reasoning related task, JSON-mode failed to adhere to the order of reasoning first followed by answer causing a large drop in final performance.

### 5.3 Structure Format and Parsing Error Rates

We initially hypothesized that the performance gap between text and structured formats might be attributed to parsing errors during answer extraction. However, our analysis of error rates across different formats and models, as shown in Table [3](#S5.T3), reveals that this is not the primary factor. In fact, Gemini 1.5 Flash and GPT 3.5 Turbo exhibit near zero parsing failures in all three formats. In the LLaMA 3 8B setting, the parsing error rate for the Last Letter task in JSON format is only 0.148%, yet there exists a substantial 38.15% performance gap as seen in Table [1](#S5.T1).

This finding suggests that the performance differences between formats are not primarily due to parsing errors, but rather to the impact of format restrictions on the LLM’s reasoning and generation processes. However, we discovered that parsing errors, when present, can be effectively mitigated through a simple corrective step.

By prompting Claude-3-Haiku to reformat any output with parsing errors for both Claude 3 Haiku and LLaMA 3 8B (the two models with the highest percentage of parsing errors), we observed improved scores in JSON and YAML formats, as illustrated in Figure [5](#S5.F5). This approach demonstrates the potential for enhancing the reliability of structured outputs without sacrificing the benefits of format-specific optimizations.

### 5.4 Study on Structure Generation with Context-free Grammars

A newer revision of the model gpt-4o-mini-2024-07-18 now supports Context-free Grammars via a so-called Structure Output API. This API allows users to provide a predefined JSON schema, ensuring the response adheres to it with 100% guarantee. It’s important to note that this differs from the previously mentioned JSON-mode on OpenAI’s models, which uses the OpenAI function calling API. We conducted experiments on 3 reasoning datasets using gpt-4o-mini, denoting the newer structured output method as JSON-schema. Results are shown in Table [2](#S5.T2).

| Task | NL | FRI | JSON-Mode | JSON-Schema | 
|---|---|---|---|---|
| GSM8K | 94.57 | 87.17 | 86.95 | 91.71 | 
|  | (3.95) | (4.43) | (1.36) | (0.68) | 
| Shuffle Obj | 82.85 | 81.46 | 76.43 | 81.77 | 
|  | (5.67) | (3.71) | (9.74) | (6.86) | 
| Last Letter | 83.11 | 84.73 | 76.00 | 86.07 | 
|  | (3.54) | (2.99) | (6.69) | (3.33) | 

|  | Task | Reasoning |  | Classification |  |  |  |  | 
|---|---|---|---|---|---|---|---|---|
| Model | Format | Last Letter | GSM8K | DDXPlus | Sports | Task280 | MultiFin |  | 
| Gemini-Flash | JSON | 0.0 | 0.03 | 0.37 | 0.0 | 0.0 | 0.0 |  | 
|  | XML | 0.0 | 0.19 | 1.26 | 0.0 | 0.22 | 0.0 |  | 
|  | YAML | 0.0 | 0.0 | 0.68 | 0.06 | 6.46 | 0.0 |  | 
| Claude-3-Haiku | JSON | 3.48 | 60.07 | 0.09 | 0.0 | 10.26 | 0.0 |  | 
|  | XML | 0.0 | 1.85 | 0.48 | 0.0 | 0.41 | 0.0 |  | 
|  | YAML | 0.0 | 0.0 | 86.66 | 1.02 | 0.13 | 0.0 |  | 
| GPT-3.5-Turbo | JSON | 0.0 | 0.13 | 0.0 | 0.0 | 0.0 | 0.0 |  | 
|  | XML | 0.0 | 0.24 | 0.35 | 0.0 | 0.0 | 0.0 |  | 
|  | YAML | 0.0 | 0.0 | 0.32 | 1.23 | 0.08 | 0.0 |  | 
| LLaMA 3 8B | JSON | 0.15 | 22.75 | 1.63 | 0.28 | 1.61 | 0.0 |  | 
|  | XML | 17.93 | 7.62 | 32.45 | 6.54 | 22.04 | 5.78 |  | 
|  | YAML | 32.40 | 33.18 | 34.40 | 7.16 | 2.19 | 0.14 |  | 

## 6 Related Work

Our study can be summarized into two genres : reasoning ability of LLM and format following.

In study of LLMs reasoning ability, early work by Kojima et al. ([2022](#bib.bib8)) found using "Think step-by-step" can elicit reasoning ability without few shot examples. Subsequent study (Jin et al., [2024](#bib.bib6)) shows that the number of reasoning steps correlates with the final accuracy. Recent work by (Wang and Zhou, [2024](#bib.bib23)) found Chain-of-Thought (CoT) reasoning seed prompt Kojima et al. ([2022](#bib.bib8)) can be removed with a carefully crafted CoT decoding schema.

The exploration of LLMs’ ability to follow instructions and produce responses in specified formats was first addressed by IFEval Zhou et al. ([2023](#bib.bib29)) which aimed to evaluate the general instruction-following ability of LLMs, and it contains a subset of test instances specifically assessing format-following. INFOBENCH Qin et al. ([2024](#bib.bib16)) introduces a broader coverage of instructions and conducts a more fine-grained analysis by decomposing the instructions into different categories, including format specifications. FOFO Xia et al. ([2024](#bib.bib28)) is a benchmark solely focused on the format-following ability of LLMs. However, these works do not explore if format instruction interfere with downstream performance.

## 7 Conclusion

Our study reveals that structured generation constraints significantly impact LLM performance across various tasks. Format restrictions, particularly constrained decoding (JSON-mode), can hinder reasoning abilities while enhancing classification task accuracy. Looser format restrictions generally improve performance and reduce variance in reasoning tasks. Parsing errors, while not the primary cause of performance differences, can be mitigated through corrective prompting. These findings underscore the importance of balancing format adherence, reasoning capabilities, and cost efficiency in LLM applications. Given that our study focuses on reasoning-intensive tasks, future work should explore how reasoning tasks of varying difficulty, from intensive to simple, are affected by restrictive formats and LLMs. To mitigate the performance degradation of LLMs due to restrictive formats, future studies should include a wider range of training data that contains instructions in various restrictive formats in local LLMs.

## References

- Brown et al. (2020)
Tom Brown, Benjamin Mann, Nick Ryder, Melanie Subbiah, Jared D Kaplan, Prafulla Dhariwal, Arvind Neelakantan, Pranav Shyam, Girish Sastry, Amanda Askell, et al. 2020.
Language models are few-shot learners.
*Advances in neural information processing systems*, 33:1877–1901.
- Chen et al. (2023)
Yulin Chen, Ning Ding, Xiaobin Wang, Shengding Hu, Haitao Zheng, Zhiyuan Liu, and Pengjun Xie. 2023.
Exploring lottery prompts for pre-trained language models.
In *Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*, pages 15428–15444.
- Cobbe et al. (2021)
Karl Cobbe, Vineet Kosaraju, Mohammad Bavarian, Mark Chen, Heewoo Jun, Lukasz Kaiser, Matthias Plappert, Jerry Tworek, Jacob Hilton, Reiichiro Nakano, Christopher Hesse, and John Schulman. 2021.
Training verifiers to solve math word problems.
*arXiv preprint arXiv:2110.14168*.
- Gemini (2024)
Google Gemini. 2024.
Generate json output with the gemini api.
[https://ai.google.dev/gemini-api/docs/json-mode?lang=python](https://ai.google.dev/gemini-api/docs/json-mode?lang=python).
Accessed on 2024-07-02.
- Ghazal et al. (2013)
Ahmad Ghazal, Tilmann Rabl, Minqing Hu, Francois Raab, Meikel Poess, Alain Crolotte, and Hans-Arno Jacobsen. 2013.
Bigbench: Towards an industry standard benchmark for big data analytics.
In *Proceedings of the 2013 ACM SIGMOD international conference on Management of data*, pages 1197–1208.
- Jin et al. (2024)
Mingyu Jin, Qinkai Yu, Haiyan Zhao, Wenyue Hua, Yanda Meng, Yongfeng Zhang, Mengnan Du, et al. 2024.
The impact of reasoning step length on large language models.
*arXiv preprint arXiv:2401.04925*.
- Jørgensen et al. (2023)
Rasmus Kær Jørgensen, Oliver Brandt, Mareike Hartmann, Xiang Dai, C. Igel, and Desmond Elliott. 2023.
Multifin: A dataset for multilingual financial nlp.
In *ACL Findings*.
- Kojima et al. (2022)
Takeshi Kojima, Shixiang Shane Gu, Machel Reid, Yutaka Matsuo, and Yusuke Iwasawa. 2022.
Large language models are zero-shot reasoners.
In *Advances in Neural Information Processing Systems*.
- Koo et al. (2024)
Terry Koo, Frederick Liu, and Luheng He. 2024.
Automata-based constraints for language model decoding.
*arXiv e-prints*.
- Liu (2024)
Jason Liu. 2024.
[instructor](https://github.com/jxnl/instructor).
- Mishra et al. (2022)
Swaroop Mishra, Daniel Khashabi, Chitta Baral, and Hannaneh Hajishirzi. 2022.
Cross-task generalization via natural language crowdsourcing instructions.
In *ACL*.
- Mizrahi et al. (2024)
Moran Mizrahi, Guy Kaplan, Dan Malkin, Rotem Dror, Dafna Shahaf, and Gabriel Stanovsky. 2024.
State of what art? a call for multi-prompt llm evaluation.
*Transactions of the Association for Computational Linguistics*, 12:933–949.
- OpenAI (2023) OpenAI. 2023. Gpt-4 technical report.
- OpenAI (2024)
OpenAI. 2024.
Json mode.
[https://platform.openai.com/docs/guides/text-generation/json-mode](https://platform.openai.com/docs/guides/text-generation/json-mode).
Accessed on 2024-07-02.
- PrefectHQ (2024)
PrefectHQ. 2024.
[marvin](https://github.com/PrefectHQ/marvin).
- Qin et al. (2024)
Yiwei Qin, Kaiqiang Song, Yebowen Hu, Wenlin Yao, Sangwoo Cho, Xiaoyang Wang, Xuansheng Wu, Fei Liu, Pengfei Liu, and Dong Yu. 2024.
Infobench: Evaluating instruction following ability in large language models.
*arXiv preprint arXiv:2401.03601*.
- Sclar et al. (2023)
Melanie Sclar, Yejin Choi, Yulia Tsvetkov, and Alane Suhr. 2023.
Quantifying language models’ sensitivity to spurious features in prompt design or: How i learned to start worrying about prompt formatting.
In *The Twelfth International Conference on Learning Representations*.
- Tchango et al. (2022)
Arsène Fansi Tchango, Rishab Goel, Zhi Wen, Julien Martel, and Joumana Ghosn. 2022.
Ddxplus: a new dataset for automatic medical diagnosis.
In *Proceedings of the 36th International Conference on Neural Information Processing Systems*, pages 31306–31318.
- Team (2024a) Anthropic Team. 2024a. Introducing the next generation of claude.
- Team et al. (2023)
Gemini Team, Rohan Anil, Sebastian Borgeaud, Yonghui Wu, Jean-Baptiste Alayrac, Jiahui Yu, Radu Soricut, Johan Schalkwyk, Andrew M Dai, Anja Hauth, et al. 2023.
Gemini: a family of highly capable multimodal models.
*arXiv preprint arXiv:2312.11805*.
- Team et al. (2024)
Gemma Team, Thomas Mesnard, Cassidy Hardin, Robert Dadashi, Surya Bhupatiraju, Shreya Pathak, Laurent Sifre, Morgane Rivière, Mihir Sanjay Kale, Juliette Love, et al. 2024.
Gemma: Open models based on gemini research and technology.
*arXiv preprint arXiv:2403.08295*.
- Team (2024b) Meta LLaMA Team. 2024b. Introducing meta llama 3: The most capable openly available llm to date.
- Wang and Zhou (2024)
Xuezhi Wang and Denny Zhou. 2024.
Chain-of-thought reasoning without prompting.
*ArXiv*, abs/2402.10200.
- Wei et al. (2021)
Jason Wei, Maarten Bosma, Vincent Y Zhao, Kelvin Guu, Adams Wei Yu, Brian Lester, Nan Du, Andrew M Dai, and Quoc V Le. 2021.
Finetuned language models are zero-shot learners.
*arXiv preprint arXiv:2109.01652*.
- Wei et al. (2022)
Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, Fei Xia, Ed H Chi, Quoc V Le, Denny Zhou, et al. 2022.
Chain-of-thought prompting elicits reasoning in large language models.
In *Advances in Neural Information Processing Systems*.
- Willard and Louf (2023)
Brandon T Willard and Rémi Louf. 2023.
Efficient guided generation for large language models.
*arXiv e-prints*, pages arXiv–2307.
- Wu et al. (2024) Cheng-Kuang Wu, Zhi Rui Tam, Chieh-Yen Lin, Yun-Nung Chen, and Hung yi Lee. 2024. Streambench: Towards benchmarking continuous improvement of language agents.
- Xia et al. (2024)
Congying Xia, Chen Xing, Jiangshu Du, Xinyi Yang, Yihao Feng, Ran Xu, Wenpeng Yin, and Caiming Xiong. 2024.
Fofo: A benchmark to evaluate llms’ format-following capability.
*arXiv preprint arXiv:2402.18667*.
- Zhou et al. (2023)
Jeffrey Zhou, Tianjian Lu, Swaroop Mishra, Siddhartha Brahma, Sujoy Basu, Yi Luan, Denny Zhou, and Le Hou. 2023.
Instruction-following evaluation for large language models.
*arXiv preprint arXiv:2311.07911*.
- Zhu et al. (2023)
Kaijie Zhu, Jindong Wang, Jiaheng Zhou, Zichen Wang, Hao Chen, Yidong Wang, Linyi Yang, Wei Ye, Yue Zhang, Neil Zhenqiang Gong, et al. 2023.
Promptbench: Towards evaluating the robustness of large language models on adversarial prompts.
*arXiv preprint arXiv:2306.04528*.

## Appendix A Limitation

This study contains two primary limitations. First, due to cost constraints, we were unable to include results from more powerful language models such as LLaMA 70B or GPT-4o in our experiments. The inclusion of these models could potentially provide additional insights into how performance scales with model size and architecture. Second, our evaluation dataset, while diverse, is limited in scope. A broader range of tasks and domains could offer a more comprehensive assessment of the proposed approach’s effectiveness and generalizability.

## Appendix B Choosing which LLMs as answer extraction

We first validate if existing LLMs such as gpt-4-turbo can the perfect parser in answer extraction in reasoning tasks such as GSM8K, Last Letter Concatenation. We sampled 300 responses in total: 100 each from Last Letter, Shuffle Object, and GSM8K, each of the responses were independently parsed by human evaluators. We then compared the human-parsed answers with those extracted by GPT-4-turbo. The result shown in Table [4](#A2.T4), shows gpt-4-turbo can indeed denote as a perfect parser in these 3 cases.

| Task | Examples | Accuracy (%) | 
|---|---|---|
| Last Letter | 100 | 97.0 | 
| Shuffle Obj | 100 | 96.0 | 
| GSM8K | 100 | 100.0 | 
| Average | 300 | 97.7 | 

To select the best and low cost answer LLM parser, we select 200 samples from six datasets response in natural language format which a total of 1,200 samples. We then use gpt-4-turbo as best LLM answer parser as our reference and calculate the kappa cohen score with 3 LLMs candidates: gemini-1.5-flash, claude-3-haiku-20240307 and llama-3-8b-instruct in Figure [7](#A2.F7). Result shows claude-3-haiku-20240307 has the highest aggreement with gpt-4-turbo at 0.86 followed by llama-3-8b-instruct.

## Appendix C Cost Comparison Across Different Formats

An important consideration in deploying LLM applications in industry settings is the associated token cost. We analyzed the input and output tokens across our experiments for all models and formats. For brevity, we present the averaged results from all six datasets in Table [5](#A3.T5).
Our analysis reveals that text and YAML formats generally incur similar costs. Interestingly, we found that YAML is the most cost-effective format for LLaMA-3-8B, Gemini-1.5-Flash, and GPT-3.5-Turbo. Surprisingly, for Claude-3-Haiku, the lowest cost is associated with the text format, which is unexpected given the prevalence of XML examples in their documentation for tool use. The full cost breakdown for each dataset can be found in Table [6](#A3.T6), providing a more detailed view for practitioners interested in fine-tuning their approach for specific use cases.

| Model | text | json | xml | yaml | 
|---|---|---|---|---|
| LLaMA-3-8b | 0.11 | 0.09 | 0.09 | 0.08 | 
| Gemini-1.5-Flash | 0.20 | 0.21 | 0.21 | 0.19 | 
| Claude-3-Haiku | 0.20 | 0.30 | 0.30 | 0.29 | 
| GPT-3.5-Turbo | 0.35 | 0.23 | 0.24 | 0.23 | 

|  |  | gemini-1.5-flash |  |  | llama-3-8b |  |  | claude-3-haiku |  |  | gpt-3.5-turbo |  |  | 
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Dataset | Format | In | Out | Tot | In | Out | Tot | In | Out | Tot | In | Out | Tot | 
| lastletter | text | 0.04 | 0.09 | 0.12 | 0.02 | 0.02 | 0.04 | 0.03 | 0.12 | 0.15 | 0.05 | 0.07 | 0.12 | 
|  | json | 0.04 | 0.10 | 0.14 | 0.02 | 0.03 | 0.05 | 0.03 | 0.17 | 0.21 | 0.06 | 0.05 | 0.11 | 
|  | xml | 0.04 | 0.10 | 0.14 | 0.02 | 0.03 | 0.05 | 0.03 | 0.15 | 0.18 | 0.06 | 0.07 | 0.13 | 
|  | yaml | 0.04 | 0.09 | 0.13 | 0.02 | 0.02 | 0.05 | 0.03 | 0.14 | 0.18 | 0.06 | 0.09 | 0.14 | 
| gsm8k | text | 0.05 | 0.13 | 0.18 | 0.03 | 0.03 | 0.06 | 0.04 | 0.23 | 0.27 | 0.07 | 0.16 | 0.23 | 
|  | json | 0.05 | 0.14 | 0.20 | 0.03 | 0.03 | 0.07 | 0.04 | 0.29 | 0.33 | 0.08 | 0.12 | 0.19 | 
|  | xml | 0.06 | 0.14 | 0.19 | 0.03 | 0.03 | 0.07 | 0.05 | 0.27 | 0.32 | 0.08 | 0.12 | 0.20 | 
|  | yaml | 0.05 | 0.13 | 0.18 | 0.03 | 0.03 | 0.06 | 0.04 | 0.28 | 0.32 | 0.08 | 0.14 | 0.22 | 
| multifin | text | 0.05 | 0.01 | 0.06 | 0.03 | 0.00 | 0.03 | 0.03 | 0.02 | 0.05 | 0.07 | 0.02 | 0.09 | 
|  | json | 0.05 | 0.02 | 0.07 | 0.03 | 0.00 | 0.03 | 0.04 | 0.05 | 0.09 | 0.07 | 0.02 | 0.09 | 
|  | xml | 0.05 | 0.02 | 0.07 | 0.03 | 0.01 | 0.04 | 0.04 | 0.04 | 0.08 | 0.08 | 0.03 | 0.10 | 
|  | yaml | 0.05 | 0.01 | 0.06 | 0.03 | 0.00 | 0.03 | 0.04 | 0.02 | 0.06 | 0.07 | 0.01 | 0.08 | 
| sports | text | 0.04 | 0.04 | 0.08 | 0.02 | 0.01 | 0.03 | 0.03 | 0.10 | 0.13 | 0.05 | 0.05 | 0.10 | 
|  | json | 0.04 | 0.06 | 0.10 | 0.02 | 0.01 | 0.04 | 0.03 | 0.11 | 0.15 | 0.06 | 0.07 | 0.12 | 
|  | xml | 0.04 | 0.07 | 0.11 | 0.02 | 0.02 | 0.04 | 0.03 | 0.14 | 0.17 | 0.06 | 0.08 | 0.14 | 
|  | yaml | 0.04 | 0.05 | 0.08 | 0.02 | 0.01 | 0.04 | 0.03 | 0.12 | 0.15 | 0.05 | 0.06 | 0.11 | 
| task280 | text | 0.04 | 0.05 | 0.09 | 0.03 | 0.01 | 0.03 | 0.03 | 0.05 | 0.08 | 0.06 | 0.04 | 0.11 | 
|  | json | 0.05 | 0.04 | 0.08 | 0.03 | 0.01 | 0.03 | 0.04 | 0.07 | 0.11 | 0.07 | 0.04 | 0.11 | 
|  | xml | 0.05 | 0.04 | 0.09 | 0.03 | 0.01 | 0.04 | 0.04 | 0.08 | 0.11 | 0.07 | 0.05 | 0.12 | 
|  | yaml | 0.04 | 0.03 | 0.07 | 0.03 | 0.01 | 0.03 | 0.04 | 0.05 | 0.09 | 0.06 | 0.03 | 0.10 | 
| ddxplus | text | 0.26 | 0.15 | 0.41 | 0.15 | 0.04 | 0.18 | 0.19 | 0.20 | 0.38 | 0.38 | 0.21 | 0.59 | 
|  | json | 0.22 | 0.18 | 0.41 | 0.13 | 0.06 | 0.19 | 0.19 | 0.33 | 0.52 | 0.34 | 0.15 | 0.48 | 
|  | xml | 0.23 | 0.19 | 0.42 | 0.14 | 0.06 | 0.19 | 0.19 | 0.37 | 0.56 | 0.34 | 0.18 | 0.51 | 
|  | yaml | 0.22 | 0.15 | 0.37 | 0.13 | 0.05 | 0.18 | 0.19 | 0.31 | 0.50 | 0.33 | 0.15 | 0.48 | 

## Appendix D Additional models

We also tested additional models from Mistral and OpenAI : Mistral-7b-v0.3, GPT-4o-mini-2024 on format prompt variation in GSM8K, Last Letter, Shuffled Object, Sports Understanding, MultiFin, NL Task 280 and DDXPlus. The result is visualized in Figure [8](#A4.F8).

## Appendix E Comparison between using regex and LLM as answer parser in GSM8K

To answer the difference between using regex parser to extract the final strict match answer, we calculate the Exact Match score in GSM8K results using the prompt format template "The final answer is". Table [8](#A5.T8) results reveal a significant gap between regex match and LLM as final answer parser in EM score across various language models, highlighting the limitations of using only one strict regex matching for different models. For example, GPT-3.5-Turbo shows a 31.8 percentage point improvement from regex match (43.7%) to overall accuracy (75.5%), while Gemini-1.5-Flash exhibits an even larger 43.5 point difference. This pattern is consistent across all models, with mistral-7b demonstrating the most dramatic 42 point increase.

These disparities underscore the value of using LLMs as answer parsers, as they can understand and evaluate responses beyond literal string matching, accounting for paraphrases and contextual understanding, thus providing a more nuanced and accurate assessment in text-based tasks.

Just to be safe we also assess the reliability of GPT-4-turbo as a parser, we conducted a manual validation study:

- • 
We sampled 300 responses in total: 100 each from Last Letter, Shuffle Object, and GSM8K
- • 
These responses were independently parsed by human evaluators.
- • 
We then compared the human-parsed answers with those extracted by GPT-4-turbo.

The results of this validation are shown in Table [7](#A5.T7). These findings demonstrate an average alignment of 97.7% between GPT-4-turbo and human-parsed answers, supporting our characterization of GPT-4-turbo as a near-perfect parser for this task.

| Task | GPT-4-Turbo correctness | 
|---|---|
| Last Letter | 97/100 | 
| Shuffle Obj | 96/100 | 
| GSM8K | 100/100 | 

| Model | Regex Match | LLM Match | 
|---|---|---|
| GPT-3.5-Turbo | 43.7 | 75.5 | 
| Gemini-1.5-Flash | 25.8 | 69.3 | 
| Claude-3-Haiku | 67.4 | 85.8 | 
| Gemma2-9b | 82.5 | 86.0 | 
| LLaMA-3-8b | 46.9 | 55.7 | 
| Mistral-7b-v0.3 | 10.4 | 52.4 | 

## Appendix F Averaged numbers for all datasets

### F.1 Zero shot prompting comparing Text, JSON, XML, YAML

Table ([10](#A6.T10), [9](#A6.T9)) shows all the number with standard deviation on all 4 format (NL, JSON, XML, YAML) in classification and reasoning tasks.

The JSON-mode scores for GPT 3.5 turbo, Gemini 1.5 Flash and LLaMA 3 8B are presented in Table [11](#A6.T11). This table shows the performance of these three models on six different datasets when using JSON-mode.

|  | Last Letter | GSM8K | ShuffleObj | 
|---|---|---|---|
| Gemini-1.5-Flash |  |  |  | 
| Text | 65.4 (3.1) | 89.3 (0.8) | 58.2 (13.0) | 
| JSON | 77.0 (7.3) | 89.2 (1.5) | 65.1 (5.3) | 
| XML | 74.2 (10.4) | 88.2 (2.2) | 50.4 (10.5) | 
| YAML | 71.4 (20.3) | 87.4 (3.7) | 34.3 (17.1) | 
| GPT-3.5 Turbo |  |  |  | 
| Text | 56.7 (7.1) | 76.6 (2.8) | 20.4 (3.6) | 
| JSON | 25.2 (29.1) | 49.3 (12.0) | 20.9 (1.1) | 
| XML | 22.3 (27.8) | 45.1 (19.9) | 15.4 (1.8) | 
| YAML | 66.9 (22.0) | 73.9 (5.6) | 20.8 (1.3) | 
| Claude 3 Haiku |  |  |  | 
| Text | 57.7 (21.1) | 86.5 (0.8) | 36.6 (8.2) | 
| JSON | 56.7 (16.7) | 23.4 (22.8) | 49.3 (4.8) | 
| XML | 33.8 (31.5) | 79.8 (7.0) | 48.1 (5.2) | 
| YAML | 31.6 (32.4) | 80.6 (2.8) | 18.1 (14.7) | 
| LLaMA 3 8B |  |  |  | 
| Text | 70.1 (5.3) | 74.7 (0.6) | 27.0 (5.5) | 
| JSON | 28.0 (12.2) | 48.9 (6.7) | 15.7 (11.0) | 
| XML | 15.9 (4.8) | 56.7 (8.3) | 11.1 (3.6) | 
| YAML | 16.1 (10.4) | 46.1 (16.8) | 9.6 (3.6) | 
| Gemma2 9B IT |  |  |  | 
| Text | 56.8 (9.8) | 86.5 (0.6) | 49.4 (5.8) | 
| JSON | 39.0 (6.8) | 84.2 (3.7) | 50.5 (8.9) | 
| XML | 43.7 (3.8) | 85.6 (0.6) | 38.5 (5.0) | 
| YAML | 23.4 (15.7) | 79.5 (4.1) | 23.0 (16.4) | 

|  | DDXPlus | Sports | Task280 | MultiFin | 
|---|---|---|---|---|
| Gemini-1.5-Flash |  |  |  |  | 
| Text | 41.6 (6.6) | 79.9 (3.2) | 68.6 (2.5) | 63.5 (0.3) | 
| JSON | 60.3 (0.8) | 78.9 (1.3) | 70.3 (5.4) | 65.2 (1.1) | 
| XML | 59.4 (1.4) | 80.2 (0.7) | 70.0 (4.9) | 64.5 (1.6) | 
| YAML | 60.4 (1.6) | 80.1 (1.2) | 65.3 (12.7) | 64.1 (0.4) | 
| GPT-3.5 Turbo |  |  |  |  | 
| Text | 44.1 (3.2) | 67.2 (26.8) | 72.7 (6.3) | 63.0 (0.5) | 
| JSON | 55.5 (0.4) | 80.0 (3.3) | 70.6 (11.2) | 64.0 (0.9) | 
| XML | 53.0 (1.4) | 80.7 (1.1) | 66.2 (16.2) | 62.2 (1.1) | 
| YAML | 55.0 (0.8) | 80.9 (2.3) | 72.1 (8.0) | 65.4 (0.9) | 
| Claude 3 Haiku |  |  |  |  | 
| Text | 33.8 (13.5) | 77.8 (5.8) | 61.1 (11.0) | 62.0 (1.9) | 
| JSON | 52.0 (1.1) | 78.7 (2.8) | 49.5 (27.2) | 63.7 (1.3) | 
| XML | 50.8 (0.8) | 77.8 (3.8) | 45.0 (25.0) | 62.4 (1.1) | 
| YAML | 6.9 (5.3) | 76.4 (8.3) | 44.5 (24.2) | 61.8 (1.7) | 
| LLaMA 3 8B |  |  |  |  | 
| Text | 12.04 (15.2) | 69.49 (12.7) | 65.28 (3.4) | 60.26 (1.4) | 
| JSON | 23.37 (0.7) | 73.38 (3.5) | 39.46 (22.4) | 57.74 (2.0) | 
| XML | 11.35 (1.9) | 69.20 (5.5) | 35.36 (22.5) | 58.77 (3.2) | 
| YAML | 13.08 (4.1) | 68.25 (5.7) | 45.42 (24.4) | 49.74 (4.2) | 
| Gemma2 9B IT |  |  |  |  | 
| Text | 22.9 (5.8) | 76.1 (2.3) | 69.8 (7.7) | 70.0 (0.4) | 
| JSON | 53.0 (0.2) | 72.7 (1.6) | 65.6 (11.7) | 70.2 (0.7) | 
| XML | 52.9 (2.8) | 73.3 (2.4) | 68.1 (11.7) | 68.0 (0.7) | 
| YAML | 44.9 (2.2) | 73.0 (1.7) | 60.5 (11.0) | 69.8 (0.7) | 

| Dataset | GPT3.5T | Gemini1.5F | LLaMA3 8B | 
|---|---|---|---|
| LastLetter | 1.78 (0.3) | 0.67 (0.5) | 7.56 (2.7) | 
| GSM8K | 29.87 (0.8) | 47.78 (3.1) | 65.38 (1.3) | 
| MultiFin | 66.00 (1.3) | 66.79 (0.4) | 54.82 (1.5) | 
| Sports | 76.82 (0.9) | 77.79 (0.4) | 72.08 (2.6) | 
| Task 280 | 78.07 (2.3) | 67.19 (4.1) | 74.57 (2.0) | 
| DDXPlus | 51.87 (2.8) | 84.92 (2.1) | 22.59 (0.1) | 

## Appendix G Prompt

### G.1 Prompt Format

For each task we fix the same template and only swapping the task description, format description, few shots example and question text.

Task Description A task description describes the task and the final goal of the task.

Format Description A format description includes the target format (ie JSON, XML or YAML) and a targeted schema we intend the LLM response to adhere to.

For each description slot, we create 3 variations each which results in 9 prompt combinations. Each variation must retain the original meaning with slight change in wording, order of instruction. For each model we prompt all 9 prompts to calculate the sensitivity and variance of the final result.

If the current task requires reasoning, we include the zero shot chain-of-thought prompting : "Think step-by-step" in task description and ensures the LLM response to generate reasoning before giving the final answer.

### G.2 Prompt Variations

Our study employs a range of prompt variations across multiple tasks to assess the robustness and generalizability of language models. We developed three distinct task description variations for each of the following datasets:
