---
title: 'CodeWiki: Automated Repository-Level Documentation at Scale'
url: https://arxiv.org/html/2510.24428v1
published_at: '2025-05-14'
fetched_at: '2026-11-30T22:59:32.151565+00:00'
tier: 1
research_tag: agent-wiki-docs
---

# CodeWiki: Automated Repository-Level Documentation at Scale

###### Abstract

Developers spend nearly 58% of their time understanding codebases, yet maintaining comprehensive documentation remains challenging due to complexity and manual effort. While recent Large Language Models (LLMs) show promise for function-level documentation, they fail at the repository level, where capturing architectural patterns and cross-module interactions is essential. We introduce CodeWiki, the first open-source framework for holistic repository-level documentation across seven programming languages. CodeWiki employs three innovations: (i) hierarchical decomposition that preserves architectural context, (ii) recursive agentic processing with dynamic delegation, and (iii) synthesis of textual and visual artifacts including architecture diagrams and data flows. We also present CodeWikiBench, the first repository-level documentation benchmark with multi-level rubrics and agentic assessment. CodeWiki achieves 68.79% quality score with proprietary models and 64.80% with open-source alternatives, outperforming existing closed-source systems and demonstrating scalable, accurate documentation for real-world repositories.


## 1 Introduction

In the rapidly evolving landscape of software development, maintaining comprehensive and up-to-date documentation has become increasingly challenging as codebases grow in size and complexity. Studies indicate that developers spend approximately 58% of their working time on program comprehension activities ([Xia et al., 2018](#bib.bib28)), highlighting the critical importance of accessible and accurate documentation. Despite documentation being recognized as essential for software maintenance and collaboration ([de Souza et al., 2005](#bib.bib6); [Zhi et al., 2015](#bib.bib31); [Chen and Huang, 2009](#bib.bib3)), the manual creation and maintenance of repository-level documentation remain a labor-intensive and often neglected aspect of software engineering practice ([McBurney et al., 2018](#bib.bib19)). The emergence of Large Language Models (LLMs)  ([Zhang et al., 2023](#bib.bib30); [He et al., 2025b](#bib.bib12)) has opened opportunities for automating documentation generation tasks. However, current approaches still face two fundamental limitations.

##### Limitations of Scalability at the Repository Level

Recent advances in code understanding and natural language generation have demonstrated promising results in function-level and file-level documentation tasks ([Feng et al., 2020](#bib.bib9); [Khan and Uddin, 2023](#bib.bib13); [Poudel et al., 2024](#bib.bib21); [Makharev and Ivanov, 2025](#bib.bib18); [Lomshakov et al., 2024](#bib.bib16); [Ahmed and Devanbu, 2023](#bib.bib1); [Choi et al., 2023](#bib.bib4); [Luo et al., 2024](#bib.bib17); [Yang et al., 2025](#bib.bib29))
However, existing approaches face significant challenges when scaling to repository-level documentation.

Unlike function-level documentation that focuses on individual components, repository-level documentation task is to capture architectural patterns, cross-module interactions, data flows, and system-wide design decisions ([Rai et al., 2022](#bib.bib22); [Treude et al., 2020](#bib.bib26)). Furthermore, the hierarchical nature of software systems requires documentation that can serve multiple audiences, from high-level stakeholders seeking architectural overviews to developers requiring detailed implementation guidance ([Nassif and Robillard, 2025](#bib.bib20)).

$\hookrightarrow$ To address these challenges, we present CodeWiki, the first open-source framework specifically designed to generate holistic, structured repository-level documentation that includes diverse content types such as system architecture diagrams, data flow visualizations, and sequence diagrams while scaling effectively for projects of arbitrary size. CodeWiki introduces several key innovations: a hierarchical decomposition strategy inspired by dynamic programming principles that breaks complex repositories into manageable modules while preserving architectural coherence, a recursive agentic system with dynamic delegation capabilities that enables adaptive processing based on module complexity, and a comprehensive documentation synthesis approach that generates multiple forms of visual and textual documentation reflecting fine-grained codebase collaboration patterns.

##### Limitations of the Evaluation Landscape

Despite progress, systematic benchmarks remain lacking. Function-level and file-level work relies on general-purpose metrics (BLEU, ROUGE) that fail to capture documentation quality nuances ([Roy et al., 2021](#bib.bib23); [Evtikhiev et al., 2023](#bib.bib8)). Repository-level evaluation is particularly challenging as documentation admits multiple valid structures sharing underlying architectural content, highlighting the need for robust assessment beyond surface-level similarity.

$\hookrightarrow$ To fill this gap, we introduce CodeWikiBench, the first benchmark specifically designed for repository-level documentation. Instead of relying on surface-level similarity, we derive hierarchical rubrics from the official documentation maintained by project developers, enabling the evaluation of underlying repository properties. For robustness, CodeWikiBench further adopts an agentic assessment framework in which judge agents evaluate generated documentation against rubric requirements and aggregate results hierarchically, producing both quality scores and reliability measures.

##### Limitations of Multilingual Support

Most studies on code documentation generation have primarily focused on Python, with limited consideration of other widely used programming languages such as Java, JavaScript, C, or C++. This narrow scope restricts generalizability and overlooks the structural diversity inherent in real-world software projects, where repositories often involve multiple languages.

$\hookrightarrow$ CodeWiki supports repository-level documentation generation across 7 programming languages (Python, Java, JavaScript, TypeScript, C, C++ and C#). In addition, CodeWikiBench provides a multilingual benchmark built from multiple repositories in the same set of languages, enabling comprehensive evaluation.

Using CodeWikiBench, we demonstrate CodeWiki achieves 68.79% quality score with proprietary models, outperforming closed-source DeepWiki, while open-source alternatives achieve 64.80%, producing comprehensive documentation with architectural diagrams, usage patterns, and dependency visualizations (Appendix [A](#A1)).

In summary, the main contributions of this work are:

1. 1\. 
CodeWiki, the first open-source semi-agentic framework for scalable repository-level documentation with proprietary and open-source LLM backends.
2. 2\. 
CodeWikiBench, the first repository-level documentation benchmark with hierarchical rubrics and agentic assessment.
3. 3\. 
First multilingual repository documentation supporting 7 widely used languages.
4. 4\. 
Competitive performance on real-world repositories, improving over DeepWiki with both proprietary (Claude Sonnet 4) and open-source (Kimi K2 Instruct) models.

## 2 Our Approach - CodeWiki

CodeWiki is a semi-agentic framework that automatically generates comprehensive repository-level documentation by addressing context limitations through hierarchical decomposition. As illustrated in Figure [1](#S1.F1), our approach operates through three phases: repository analysis and module decomposition, recursive documentation generation, and hierarchical assembly, inspired by dynamic programming principles.

### 2.1 Repository Analysis and Hierarchical Module Decomposition

We begin with static analysis to construct a dependency graph capturing structural relationships, crucial for understanding architecture and identifying decomposition boundaries.

##### Dependency Graph Construction

Following DocAgent ([Yang et al., 2025](#bib.bib29)), we employ Tree-Sitter parsers to extract ASTs, systematically identifying functions, methods, classes, structs, modules, and interdependencies: function calls, class inheritance, attribute access, and module imports. We normalize these to a unified depends\_on relation for cross-language generalization, creating directed graph $G=(V,E)$ where edge $(u,v)\in E$ indicates component $u$ depends on $v$ ([Liu et al., 2023](#bib.bib15)).

##### Entry Point Identification and Decomposition

Topological sorting identifies zero-in-degree components—independent entry points where users interact (main functions, API endpoints, CLI, public interfaces). High-level components are hierarchically decomposed into manageable modules through recursive partitioning considering component interdependencies and semantic coherence. For scalability, only component IDs serve as input, resulting in a feature-oriented module tree.

### 2.2 Recursive Documentation Generation

CodeWiki’s core innovation is recursive agent-based processing, enabling arbitrary repository size handling while maintaining bounded complexity and architectural coherence.

##### Agent Architecture

Each leaf module is assigned a specialized agent equipped with: (1) complete source code access, (2) full module tree for cross-module understanding, (3) documentation workspace tools (view, create, edit operations), and (4) dependency graph traversal for contextual exploration.

The agent workflow: analyzes components to understand functionality and interfaces, explores context by traversing dependencies within and across modules, and generates comprehensive markdown documentation including descriptions, usage examples, API specifications, and architectural insights.

##### Dynamic Delegation

Our key innovation is adaptive scalability through dynamic delegation. When module complexity exceeds single-pass capacity, agents delegate sub-modules to specialized sub-agents. Delegation criteria: code complexity metrics (cyclomatic complexity, nesting depth), semantic diversity (functionally distinct subcomponents), and context window utilization.

The recursive process follows bottom-up processing (Algorithm [1](#algorithm1)). Upon delegation, agents provide sub-module specifications, the module tree updates, and newly created leaves process recursively. This handles modules of any size while maintaining quality.

##### Cross-Module Reference Management

Maintaining coherence across boundaries requires sophisticated reference management. When agents encounter external components during traversal, our intelligent resolution system creates cross-references rather than duplicating content. A global registry tracks documented components and locations, enabling quick identification of documented components.

This ensures conciseness while preserving completeness, creating interconnected documentation reflecting the actual codebase structure, enabling easy navigation between related components.

### 2.3 Hierarchical Assembly and Documentation Synthesis

After leaf documentation, hierarchical assembly synthesizes component-level details into architectural overviews through recursive parent module processing.

Parent modules undergo LLM synthesis with carefully crafted prompting. LLMs receive: child module documentation, module tree structure, dependency information, and synthesis instructions for architectural patterns and feature interactions.

Synthesis involves multiple stages: analyzing child documentation for themes and patterns, generating architectural overviews explaining module collaboration, creating feature summaries distilling capabilities, developing usage guides for public interfaces, and producing architectural diagrams visualizing relationships and data flows.

## 3 The First Benchmarking System - CodeWikiBench

Repository-level documentation evaluation presents unique challenges due to complexity and hierarchical organization. Unlike code generation assessable through automated metrics, documentation quality requires nuanced evaluation of completeness, accuracy, and coherence across abstraction levels. Recent research highlights traditional metrics’ limitations for code tasks ([Evtikhiev et al., 2023](#bib.bib8); [Haldar and Hockenmaier, 2024](#bib.bib10)), while LLM-as-a-Judge paradigms offer new possibilities ([Wang et al., 2025](#bib.bib27); [Crupi et al., 2025](#bib.bib5); [He et al., 2025a](#bib.bib11)). We develop a comprehensive framework synthesizing repository-specific rubrics and employing agentic assessment.

### 3.1 Hierarchical Rubric Generation

Following ([Starace et al., 2025](#bib.bib25)), we synthesize evaluation rubrics tailored for each repository, illustrated in Figure [2](#S3.F2). We collect official documentation from selected open-source projects and hierarchically parse into structured JSON format, leveraging directory structure and markdown syntax. This captures multi-level technical documentation from architectural overviews to implementation details.

A Rubric Generator Agent processes each structure with tool access to detailed contents, generating hierarchical rubrics mirroring repository functionality and aligning with actual documentation standards. To enhance reliability, we employ multiple independent generations using different model families. Final rubrics emerge from synthesizing these perspectives, reducing single-model biases. Analysis shows generated rubrics demonstrate high consistency: 73.65% semantic reliability and 70.84% structural reliability (Appendix [C](#A3)).

### 3.2 Documentation Assessment

Our evaluation employs specialized Judge Agents operating under carefully designed protocols. Judges receive generated documentation in structured JSON format with hidden detailed contents, plus repository-specific rubrics. The systematic methodology: analyzes documentation structure and content, searches comprehensively for requirement coverage, makes binary adequacy decisions, and provides concise reasoning.

Critically, judges evaluate only leaf-level requirements, ensuring assessment grounds in specific concrete criteria rather than abstract concepts. For example, in Figure [2](#S3.F2), agents assess "DeepDoc Visual Parser for complex layouts" rather than broader "Document Processing Engine."

For enhanced reliability, multiple Judge Agents using different model families evaluate each requirement. Final leaf scores average across assessments, reducing individual model biases.

### 3.3 Hierarchical Score Aggregation

Final quality scores compute through bottom-up weighted aggregation respecting rubric hierarchy while tracking reliability via standard deviation propagation. Let $R$ be the rubric root, $C(n)$ denote node $n$’s children, and $w(n)$ denote assigned weight.

##### Leaf Assessment and Reliability

For leaf nodes $\ell$, multiple assessments $s_{1},s_{2},\ldots,s_{m}$ aggregate as:

|  | $$ S(\ell)=\bar{s}=\frac{1}{m}\sum_{i=1}^{m}s_{i} $$ |  | 

Reliability quantified via standard deviation:

|  | $$ \sigma_{\ell}=\sqrt{\frac{1}{m-1}\sum_{i=1}^{m}(s_{i}-\bar{s})^{2}} $$ |  | 

Lower deviations indicate higher judge consensus and assessment reliability.

##### Hierarchical Propagation

For internal nodes $n$ with children $C(n)=\{c_{1},\ldots,c_{k}\}$ having scores $S(c_{i})$, weights $w(c_{i})$, and deviations $\sigma_{c_{i}}$:

|  | $$ S(n)=\frac{\sum_{i=1}^{k}w(c_{i})\cdot S(c_{i})}{\sum_{i=1}^{k}w(c_{i})},\quad\sigma_{n}=\frac{\sqrt{\sum_{i=1}^{k}w(c_{i})^{2}\sigma_{c_{i}}^{2}}}{\sum_{i=1}^{k}w(c_{i})} $$ |  | 

This ensures uncertainty propagates appropriately, with weights determining score contribution and reliability influence.

##### Final Assessment

Final repository score $S(R)\in[0,1]$ with deviation $\sigma_{R}$ represents comprehensive weighted aggregation propagating assessments and reliability upward. Lower $\sigma_{R}$ indicates higher methodology reliability. This dual-metric approach provides quality assessment with confidence bounds, enabling nuanced interpretation. Weights reflect component importance based on criticality and complexity while maintaining statistical rigor in uncertainty quantification.

| Repository | Language | LOC | System | Score (%) | Coverage | Improvement (%) | 
| All-Hands-AI–OpenHands | Python | 229,909 | DeepWiki | 73.04 ± 2.54 | 54/67 | – | 
|  |  |  | CodeWiki-kimi-k2 | 80.20 ± 3.26 | 60/67 | +7.16 | 
|  |  |  | CodeWiki-sonnet-4 | 82.45 ± 2.65 | 59/67 | +9.41 | 
| sveltejs–svelte | JavaScript | 124,576 | DeepWiki | 68.51 ± 3.31 | 76/96 | – | 
|  |  |  | CodeWiki-kimi-k2 | 70.41 ± 3.39 | 80/96 | +1.90 | 
|  |  |  | CodeWiki-sonnet-4 | 71.96 ± 3.73 | 80/96 | +3.45 | 
| puppeteer–puppeteer | TypeScript | 136,302 | DeepWiki | 64.46 ± 3.72 | 60/82 | – | 
|  |  |  | CodeWiki-kimi-k2 | 81.33 ± 3.33 | 67/82 | +16.87 | 
|  |  |  | CodeWiki-sonnet-4 | 83.00 ± 3.37 | 74/82 | +18.54 | 
| Unity-Technologies–ml-agents | C# | 86,106 | DeepWiki | 74.80 ± 3.69 | 39/46 | – | 
|  |  |  | CodeWiki-kimi-k2 | 69.64 ± 5.40 | 40/46 | -5.16 | 
|  |  |  | CodeWiki-sonnet-4 | 79.78 ± 5.02 | 42/46 | +4.98 | 
| elastic–logstash | Java | 117,485 | DeepWiki | 54.80 ± 4.10 | 38/57 | – | 
|  |  |  | CodeWiki-kimi-k2 | 56.89 ± 2.96 | 37/57 | +2.09 | 
|  |  |  | CodeWiki-sonnet-4 | 57.90 ± 3.43 | 38/57 | +3.10 | 
| wazuh–wazuh | C | 1,446,730 | DeepWiki | 68.68 ± 4.74 | 39/46 | – | 
|  |  |  | CodeWiki-kimi-k2 | 58.15 ± 6.20 | 32/46 | -10.53 | 
|  |  |  | CodeWiki-sonnet-4 | 64.17 ± 5.44 | 34/46 | -4.51 | 
| electron–electron | C++ | 184,234 | DeepWiki | 44.10 ± 3.12 | 54/92 | – | 
|  |  |  | CodeWiki-kimi-k2 | 36.99 ± 3.98 | 43/92 | -7.11 | 
|  |  |  | CodeWiki-sonnet-4 | 42.30 ± 3.26 | 48/92 | -1.80 | 
| Average |  |  | DeepWiki | 64.06 ± 3.60 |  | – | 
|  |  |  | CodeWiki-kimi-k2 | 64.80 ± 4.07 |  | +0.74 | 
|  |  |  | CodeWiki-sonnet-4 | 68.79 ± 3.84 |  | +4.73 | 

## 4 Experiment

We conduct comprehensive experiments to evaluate CodeWiki’s effectiveness in generating repository-level documentation across diverse programming languages and project types. Our evaluation is structured around three core research questions that address the fundamental challenges of automated repository documentation generation.

### 4.1 Research Questions

Our experimental evaluation is guided by the following research questions:

RQ1: Documentation Quality and Coverage How does CodeWiki compare to existing state-of-the-art repository documentation systems in terms of overall documentation quality and requirement coverage?

RQ2: Cross-Language Generalization Does CodeWiki demonstrate consistent performance across diverse programming languages, particularly comparing high-level scripting languages (Python, JavaScript, TypeScript) versus systems programming languages (C, C++, C#, Java)?

RQ3: Scalability and Reliability How does CodeWiki’s hierarchical decomposition approach perform across repositories of varying sizes and complexity, and what is the reliability of our evaluation methodology?

### 4.2 Baseline

To the best of our knowledge, CodeWiki represents the first open-source framework specifically designed for comprehensive repository-level documentation generation. The absence of comparable open-source solutions necessitates comparison with closed-source alternatives. We select DeepWiki  ([DeepWiki, 2025](#bib.bib7)) as our primary baseline, as it shares our goal of automated repository-level documentation generation and has demonstrated effectiveness in industrial applications.

### 4.3 Experimental Setup

##### Repository Selection

We carefully curate a comprehensive benchmark consisting of 21 open-source repositories that represent diverse programming languages, project scales, and application domains. The selection criteria prioritize: (1) language diversity to test cross-language generalization, (2) varying codebase sizes from 16K to 1.7M lines of code, (3) active maintenance with comprehensive official documentation for rubric generation, and (4) diverse application domains including web frameworks, automation tools, machine learning platforms, and system utilities.

Table [1](#S3.T1) presents the main evaluation set of 7 repositories with detailed analysis, while Table [4](#A4.T4) in Appendix [D](#A4) provides results for 14 additional repositories that further validate our approach across diverse codebases.

##### Model Configuration

We evaluate CodeWiki with Claude Sonnet 4 (CodeWiki-sonnet-4) and Kimi K2 Instruct (CodeWiki-kimi-k2). Rubric generation uses multiple models (Claude Sonnet 4, Gemini 2.5 Pro, Kimi K2 Instruct) to reduce bias. Evaluation employs three judge models (Gemini 2.5 Flash, GPT OSS 120B, Kimi K2 Instruct) for independent assessments (details in Appendix [E](#A5)).

##### Evaluation Protocol

For each repository, we execute the complete CodeWiki pipeline and generate comprehensive documentation including architectural overviews, component descriptions, and usage guides. The evaluation process follows our hierarchical rubric methodology: (1) generating repository-specific rubrics from official documentation, (2) performing agentic assessment of generated documentation, and (3) computing weighted scores with uncertainty quantification through standard deviation tracking.

### 4.4 Results and Analysis

#### 4.4.1 RQ1: Documentation Quality and Coverage

Table [1](#S3.T1) presents comprehensive evaluation results addressing documentation quality. CodeWiki-sonnet-4 achieves an average quality score of 68.79%, representing a 4.73 percentage point improvement over DeepWiki’s 64.06%. Notably, CodeWiki-kimi-k2 demonstrates competitive performance at 64.80%, closely matching DeepWiki despite using an open-source model. This validates our framework’s effectiveness across different LLM backends.

The coverage metrics reveal that CodeWiki consistently satisfies more leaf-level requirements than the baseline. CodeWiki-sonnet-4 outperforms DeepWiki in 5 out of 7 repositories, with particularly strong improvements in TypeScript (83.00% vs. 64.46%, +18.54%), Python (82.45% vs. 73.04%, +9.41%), and JavaScript (71.96% vs. 68.51%, +3.45%). CodeWiki-kimi-k2 shows notable gains in TypeScript (+16.87%) and Python (+7.16%), demonstrating that our hierarchical approach enables strong performance even with open-source models.

Additional evaluation on 14 diverse repositories in Appendix [D](#A4) further validates these findings, with CodeWiki-kimi-k2 achieving an average improvement of 1.25% and substantial gains on large-scale projects including Trino (+29.53%) and Storybook (+11.42%).

Answer to RQ1: CodeWiki demonstrates superior overall documentation quality and coverage compared to existing systems. With proprietary models, it achieves 4.73% improvement; with open-source models, it matches baseline performance while offering transparency and accessibility benefits.

#### 4.4.2 RQ2: Cross-Language Generalization

Our analysis reveals distinct performance patterns across programming language categories, as visualized in Figure [3](#S4.F3). CodeWiki-sonnet-4 demonstrates exceptional performance on high-level scripting languages, achieving 79.14% average across Python, JavaScript, and TypeScript repositories—a 10.47 percentage point improvement over DeepWiki’s 68.67%. CodeWiki-kimi-k2 achieves 77.31% on these languages, showing strong performance with open-source models (+8.64% over DeepWiki).

For managed/enterprise languages (C#, Java), CodeWiki-sonnet-4 achieves competitive performance with an average improvement of 4.04% (68.84% vs. 64.80%), while CodeWiki-kimi-k2 shows 63.27% (-1.53%). Systems programming languages present unique challenges where both frameworks exhibit similar patterns: CodeWiki-sonnet-4 achieves 53.24% compared to DeepWiki’s 56.39%, while CodeWiki-kimi-k2 obtains 47.58%. This suggests that specialized parsing strategies may benefit all approaches for handling complex constructs like pointer operations and template metaprogramming.

Answer to RQ2: CodeWiki demonstrates strong cross-language generalization with exceptional performance on high-level languages (79.14% with proprietary models, 77.31% with open-source models) and consistent improvements on managed languages, while systems programming languages present similar challenges across all frameworks and model types.

#### 4.4.3 RQ3: Scalability and Reliability

Repository size analysis demonstrates CodeWiki’s scalability across 86K-1.4M LOC. For high-level languages, CodeWiki maintains strong performance across scales: Unity ML-Agents (86K LOC) achieves 79.78%, while OpenHands (230K LOC) reaches 82.45%, demonstrating that hierarchical decomposition successfully addresses context limitations. Both CodeWiki and DeepWiki exhibit similar behavioral patterns across repository sizes within language families, with performance variations primarily attributable to language-specific parsing complexity rather than scale. Dynamic delegation automatically adapts to complexity levels, maintaining bounded processing requirements.

Reliability analysis through standard deviations (3.84% CodeWiki vs. 3.60% DeepWiki) validates our multi-model assessment methodology. Lower deviations for high-level languages (Python: 2.65%, JavaScript: 3.73%) versus systems languages (C: 5.44%, C++: 3.26%) confirm evaluation consistency correlates with language characteristics rather than repository scale.

Answer to RQ3: CodeWiki’s hierarchical decomposition enables consistent scalability across repository sizes from 86K to 1.4M LOC, with performance variations primarily attributable to language-specific characteristics rather than scale limitations. Both frameworks exhibit similar patterns across different repository sizes within language families.

## 5 Conclusion

We presented CodeWiki, an open-source semi-agentic framework addressing automated repository-level documentation through hierarchical decomposition and recursive processing. CodeWiki achieves 68.79% quality with proprietary models (Claude Sonnet 4) and 64.80% with open-source alternatives (Kimi K2 Instruct), both outperforming or matching DeepWiki’s 64.06%, demonstrating strong performance regardless of underlying model choice.

Results show performance variations correlate primarily with language characteristics rather than repository size or model type. High-level languages show consistent improvements across scales and models, while systems languages face challenges regardless of configuration.

Future directions include: developing specialized parsing modules for improved systems language support, extending to multi-version documentation tracking codebase evolution, and leveraging comprehensive documentation for downstream tasks like code migration. By releasing CodeWiki as open source with support for both proprietary and open-source LLMs, we accelerate research and enable the community to build upon our hierarchical processing approach with accessible technology choices.

## Limitations

While CodeWiki demonstrates strong performance across multiple languages and repository scales, two main limitations warrant discussion. First, our framework exhibits reduced effectiveness on systems programming languages (C, C++) compared to high-level languages, achieving 53.24% versus 79.14% average scores. This gap stems from the inherent complexity of low-level constructs such as pointer operations, manual memory management, and template metaprogramming, which challenge both AST parsing and semantic understanding.

Second, our evaluation methodology, while more comprehensive than traditional metrics, relies on LLM-based assessment which may introduce model-specific biases despite our multi-model consensus approach. The average standard deviation of 3.84% indicates reasonable consistency, yet edge cases may benefit from human expert validation.

## References

- Ahmed and Devanbu (2023)
Toufique Ahmed and Premkumar Devanbu. 2023.
[Few-shot training
llms for project-specific code-summarization](https://doi.org/10.1145/3551349.3559555).
In *Proceedings of the 37th IEEE/ACM International Conference on
Automated Software Engineering*, ASE ’22, New York, NY, USA. Association for
Computing Machinery.
- Arora et al. (2025)
Rahul K. Arora, Jason Wei, Rebecca Soskin Hicks, Preston Bowman, Joaquin
Quiñonero-Candela, Foivos Tsimpourlas, Michael Sharman, Meghan Shah, Andrea
Vallone, Alex Beutel, Johannes Heidecke, and Karan Singhal. 2025.
[Healthbench: Evaluating
large language models towards improved human health](http://arxiv.org/abs/2505.08775).
- Chen and Huang (2009)
Jie-Cherng Chen and Sun-Jen Huang. 2009.
[An empirical
analysis of the impact of software development problem factors on software
maintainability](https://doi.org/10.1016/j.jss.2008.12.036). *J. Syst. Softw.*, 82(6):981–992.
- Choi et al. (2023)
Yunseok Choi, Cheolwon Na, Hyojun Kim, and Jee-Hyong Lee. 2023.
[Readsum:
Retrieval-augmented adaptive transformer for source code summarization](https://doi.org/10.1109/ACCESS.2023.3271992). *IEEE Access*, 11:51155–51165.
- Crupi et al. (2025)
Giuseppe Crupi, Rosalia Tufano, Alejandro Velasco, Antonio Mastropaolo, Denys
Poshyvanyk, and Gabriele Bavota. 2025.
[On the effectiveness of
llm-as-a-judge for code generation and summarization](http://arxiv.org/abs/2507.16587).
- de Souza et al. (2005)
Sergio Cozzetti B. de Souza, Nicolas Anquetil, and Káthia M. de Oliveira.
2005.
[A study of the
documentation essential to software maintenance](https://doi.org/10.1145/1085313.1085331).
In *Proceedings of the 23rd Annual International Conference on
Design of Communication: Documenting & Designing for Pervasive Information*,
SIGDOC ’05, page 68–75, New York, NY, USA. Association for Computing
Machinery.
- DeepWiki (2025)
DeepWiki. 2025.
[Deepwiki](https://deepwiki.com/).
- Evtikhiev et al. (2023)
Mikhail Evtikhiev, Egor Bogomolov, Yaroslav Sokolov, and Timofey Bryksin. 2023.
[Out of the bleu:
How should we assess quality of the code generation models?](https://doi.org/10.1016/j.jss.2023.111741) *J. Syst. Softw.*, 203(C).
- Feng et al. (2020)
Zhangyin Feng, Daya Guo, Duyu Tang, Nan Duan, Xiaocheng Feng, Ming Gong, Linjun
Shou, Bing Qin, Ting Liu, Daxin Jiang, and Ming Zhou. 2020.
[CodeBERT: A pre-trained model for programming and natural languages](https://doi.org/10.18653/v1/2020.findings-emnlp.139).
In *Findings of the Association for Computational Linguistics:
EMNLP 2020*, pages 1536–1547, Online. Association for Computational
Linguistics.
- Haldar and Hockenmaier (2024)
Rajarshi Haldar and Julia Hockenmaier. 2024.
[Analyzing the
performance of large language models on code summarization](https://aclanthology.org/2024.lrec-main.89/).
In *Proceedings of the 2024 Joint International Conference on
Computational Linguistics, Language Resources and Evaluation (LREC-COLING
2024)*, pages 995–1008, Torino, Italia. ELRA and ICCL.
- He et al. (2025a)
Junda He, Jieke Shi, Terry Yue Zhuo, Christoph Treude, Jiamou Sun, Zhenchang
Xing, Xiaoning Du, and David Lo. 2025a.
[From code to courtroom: Llms
as the new software judges](http://arxiv.org/abs/2503.02246).
- He et al. (2025b)
Junda He, Christoph Treude, and David Lo. 2025b.
[Llm-based multi-agent
systems for software engineering: Literature review, vision, and the road
ahead](https://doi.org/10.1145/3712003). *ACM Trans. Softw. Eng. Methodol.*, 34(5).
- Khan and Uddin (2023)
Junaed Younus Khan and Gias Uddin. 2023.
[Automatic code
documentation generation using gpt-3](https://doi.org/10.1145/3551349.3559548).
In *Proceedings of the 37th IEEE/ACM International Conference on
Automated Software Engineering*, ASE ’22, New York, NY, USA. Association for
Computing Machinery.
- Lin et al. (2025)
Bill Yuchen Lin, Yuntian Deng, Khyathi Chandu, Abhilasha Ravichander, Valentina
Pyatkin, Nouha Dziri, Ronan Le Bras, and Yejin Choi. 2025.
[Wildbench:
Benchmarking LLMs with challenging tasks from real users in the wild](https://openreview.net/forum?id=MKEHCx25xp).
In *The Thirteenth International Conference on Learning
Representations*.
- Liu et al. (2023)
Jiahao Liu, Jun Zeng, Xiang Wang, and Zhenkai Liang. 2023.
[Learning
graph-based code representations for source-level functional similarity
detection](https://doi.org/10.1109/ICSE48619.2023.00040).
In *2023 IEEE/ACM 45th International Conference on Software
Engineering (ICSE)*, pages 345–357.
- Lomshakov et al. (2024)
Vadim Lomshakov, Andrey Podivilov, Sergey Savin, Oleg Baryshnikov, Alena
Lisevych, and Sergey Nikolenko. 2024.
[ProConSuL: Project context for code summarization with LLMs](https://doi.org/10.18653/v1/2024.emnlp-industry.65).
In *Proceedings of the 2024 Conference on Empirical Methods in
Natural Language Processing: Industry Track*, pages 866–880, Miami, Florida,
US. Association for Computational Linguistics.
- Luo et al. (2024)
Qinyu Luo, Yining Ye, Shihao Liang, Zhong Zhang, Yujia Qin, Yaxi Lu, Yesai Wu,
Xin Cong, Yankai Lin, Yingli Zhang, Xiaoyin Che, Zhiyuan Liu, and Maosong
Sun. 2024.
[RepoAgent: An LLM-powered open-source framework for repository-level
code documentation generation](https://doi.org/10.18653/v1/2024.emnlp-demo.46).
In *Proceedings of the 2024 Conference on Empirical Methods in
Natural Language Processing: System Demonstrations*, pages 436–464, Miami,
Florida, USA. Association for Computational Linguistics.
- Makharev and Ivanov (2025)
Vladimir Makharev and Vladimir Ivanov. 2025.
[Code
summarization beyond function level](https://doi.org/10.1109/LLM4Code66737.2025.00024).
pages 153–160.
- McBurney et al. (2018)
Paul W. McBurney, Siyuan Jiang, Marouane Kessentini, Nicholas A. Kraft, Ameer
Armaly, Mohamed Wiem Mkaouer, and Collin McMillan. 2018.
[Towards
prioritizing documentation effort](https://doi.org/10.1109/TSE.2017.2716950). *IEEE Trans. Softw. Eng.*, 44(9):897–913.
- Nassif and Robillard (2025)
Mathieu Nassif and Martin P. Robillard. 2025.
[Non-linear software
documentation with interactive code examples](https://doi.org/10.1145/3702976). *ACM Trans. Softw. Eng. Methodol.*, 34(2).
- Poudel et al. (2024)
Bibek Poudel, Adam Cook, Sekou Traore, and Shelah Ameli. 2024.
Documint: Docstring generation for python using small language
models.
*arXiv preprint arXiv:2405.10243)*.
- Rai et al. (2022)
Sawan Rai, Ramesh Chandra Belwal, and Atul Gupta. 2022.
[A review on source code
documentation](https://doi.org/10.1145/3519312). *ACM Trans. Intell. Syst. Technol.*, 13(5).
- Roy et al. (2021)
Devjeet Roy, Sarah Fakhoury, and Venera Arnaoudova. 2021.
[Reassessing
automatic evaluation metrics for code summarization tasks](https://doi.org/10.1145/3468264.3468588).
In *Proceedings of the 29th ACM Joint Meeting on European
Software Engineering Conference and Symposium on the Foundations of Software
Engineering*, ESEC/FSE 2021, page 1105–1116, New York, NY, USA. Association
for Computing Machinery.
- Sirdeshmukh et al. (2025)
Ved Sirdeshmukh, Kaustubh Deshpande, Johannes Mols, Lifeng Jin, Ed-Yeremai
Cardona, Dean Lee, Jeremy Kritz, Willow Primack, Summer Yue, and Chen Xing.
2025.
[Multichallenge: A realistic
multi-turn conversation evaluation benchmark challenging to frontier llms](http://arxiv.org/abs/2501.17399).
- Starace et al. (2025)
Giulio Starace, Oliver Jaffe, Dane Sherburn, James Aung, Jun Shern Chan, Leon
Maksin, Rachel Dias, Evan Mays, Benjamin Kinsella, Wyatt Thompson, Johannes
Heidecke, Amelia Glaese, and Tejal Patwardhan. 2025.
[Paperbench: Evaluating ai’s
ability to replicate ai research](http://arxiv.org/abs/2504.01848).
- Treude et al. (2020)
Christoph Treude, Justin Middleton, and Thushari Atapattu. 2020.
[Beyond accuracy:
assessing software documentation quality](https://doi.org/10.1145/3368089.3417045).
In *Proceedings of the 28th ACM Joint Meeting on European
Software Engineering Conference and Symposium on the Foundations of Software
Engineering*, ESEC/FSE 2020, page 1509–1512, New York, NY, USA. Association
for Computing Machinery.
- Wang et al. (2025)
Ruiqi Wang, Jiyu Guo, Cuiyun Gao, Guodong Fan, Chun Yong Chong, and Xin Xia.
2025.
[Can llms replace human
evaluators? an empirical study of llm-as-a-judge in software engineering](https://doi.org/10.1145/3728963). *Proc. ACM Softw. Eng.*, 2(ISSTA).
- Xia et al. (2018)
Xin Xia, Lingfeng Bao, David Lo, Zhenchang Xing, Ahmed E. Hassan, and Shanping
Li. 2018.
[Measuring program
comprehension: a large-scale field study with professionals](https://doi.org/10.1145/3180155.3182538).
In *Proceedings of the 40th International Conference on Software
Engineering*, ICSE ’18, page 584, New York, NY, USA. Association for
Computing Machinery.
- Yang et al. (2025)
Dayu Yang, Antoine Simoulin, Xin Qian, Xiaoyi Liu, Yuwei Cao, Zhaopu Teng, and
Grey Yang. 2025.
[DocAgent: A
multi-agent system for automated code documentation generation](https://doi.org/10.18653/v1/2025.acl-demo.44).
In *Proceedings of the 63rd Annual Meeting of the Association
for Computational Linguistics (Volume 3: System Demonstrations)*, pages
460–471, Vienna, Austria. Association for Computational Linguistics.
- Zhang et al. (2023)
Quanjun Zhang, Chunrong Fang, Yang Xie, Yaxin Zhang, Yun Yang, Weisong Sun,
Shengcheng Yu, and Zhenyu Chen. 2023.
[A survey
on large language models for software engineering](https://api.semanticscholar.org/CorpusID:266551742). *ArXiv*, abs/2312.15223.
- Zhi et al. (2015)
Junji Zhi, Vahid Garousi-Yusifoğlu, Bo Sun, Golara Garousi, Shawn
Shahnewaz, and Guenther Ruhe. 2015.
[Cost, benefits and
quality of software development documentation](https://doi.org/10.1016/j.jss.2014.09.042). *J. Syst. Softw.*, 99(C):175–198.

Appendices

## Appendix A Example Generated Documentation

Figure [4](#A1.F4) shows an example of repository-level documentation generated by CodeWiki for the All-Hands-AI–OpenHands repository. The documentation provides a comprehensive overview including the repository’s purpose, end-to-end architecture with visual diagrams, and hierarchical navigation of core components. This demonstrates CodeWiki’s ability to synthesize both textual explanations and visual artifacts that capture architectural patterns and module relationships, enabling developers to quickly understand the system’s structure and design decisions.

## Appendix B Background and Related Work

### B.1 Code Summarization and Documentation

#### B.1.1 Existing Approaches

Advances in natural language processing (NLP) have enabled significant progress in the task of code summarization. Existing methods  ([Khan and Uddin, 2023](#bib.bib13); [Poudel et al., 2024](#bib.bib21); [Makharev and Ivanov, 2025](#bib.bib18); [Lomshakov et al., 2024](#bib.bib16); [Ahmed and Devanbu, 2023](#bib.bib1); [Choi et al., 2023](#bib.bib4); [Luo et al., 2024](#bib.bib17); [Yang et al., 2025](#bib.bib29)) primarily focus on function-level documentation, and can broadly be divided into two categories based on the type of context they exploit (see Table [2](#A2.T2) for a comprehensive comparison):

##### Local-Level Context

Early neural approaches established the foundation for automated documentation. CodeBERT ([Feng et al., 2020](#bib.bib9)) demonstrated effective bimodal training on code and natural language, while more recent LLM applications have shown substantial improvements. For instance, ([Khan and Uddin, 2023](#bib.bib13)) reported 20.6 BLEU scores across six languages using GPT-3, an 11.2% improvement over prior methods. DocuMint ([Poudel et al., 2024](#bib.bib21)) further explored the use of small language models for Python docstring generation with promising results. However, these approaches primarily rely on local code context and do not leverage repository-level information to improve documentation quality.

##### Codebase-Level Context

Recognizing the limitations of function-only context, recent work has explored broader codebase information to enrich documentation.  ([Makharev and Ivanov, 2025](#bib.bib18)) demonstrated that incorporating class- and repository-level context can substantially improve summary quality through few-shot learning and retrieval-augmented generation. ProConSuL ([Lomshakov et al., 2024](#bib.bib16)) incorporated project-level information via compiler analysis and call graphs, employing a two-phase training procedure to reduce hallucinations. RepoAgent ([Luo et al., 2024](#bib.bib17)) introduced comprehensive LLM-powered repository documentation, though it was limited in content diversity and architectural depth. DocAgent ([Yang et al., 2025](#bib.bib29)) advanced the field through multi-agent collaboration with topological processing, employing specialized agents that respect code dependencies to improve completeness and accuracy.

$\hookrightarrow$ Limitations and Our Motivation:  Despite this progress, most approaches still target isolated snippets (e.g., functions or classes) and thus fail to capture the underlying architecture of the repository, as highlighted in Table [2](#A2.T2). For a developer onboarding a completely new codebase, the primary challenge is not understanding what each individual function or class does, but rather grasping the high-level overview of the system, its dataflow and how different components interact. This underscores the need for an automatic methodology capable of generating documentation that spans from low-level details to high-level repository-wide perspectives, covering critical features and providing visual representations that support developer comprehension. Our approach, CodeWiki, addresses these limitations by generating true repository-level documentation while leveraging full codebase context and supporting multiple programming languages.

#### B.1.2 Existing Evaluation Methods

Most existing works evaluate the quality of generated documentation using textual similarity metrics such as BLEU or ROUGE. These metrics measure the overlap between generated text and reference ground-truth documentation in terms of lexical or token-level similarity.

$\hookrightarrow$ Limitations and Our Motivation: While these methods provide a lightweight quantitative measure, they often fail to capture deeper semantic aspects of the documentation, such as clarity, correctness, and completeness in explaining the underlying code behavior. Recent studies ([Roy et al., 2021](#bib.bib23); [Evtikhiev et al., 2023](#bib.bib8)) have shown that traditional metrics like BLEU and ROUGE do not consistently correlate with human judgment of documentation quality. This gap highlights the need for an assessment system that can fairly and accurately evaluate documentation, ensuring that the generated content truly supports developers in comprehending the system.

### B.2 Rubric-based evaluation

A repository can be described through multiple representations, each using different structures and presentation styles while sharing the same underlying architecture. This diversity makes it difficult to evaluate open-ended outputs automatically, as no single metric can reliably evaluate which version is better. Although human evaluation provides trustworthy results, it is resource-intensive and slow. To overcome these limitations and facilitate rapid assessment, many benchmarks ([Starace et al., 2025](#bib.bib25); [Lin et al., 2025](#bib.bib14); [Sirdeshmukh et al., 2025](#bib.bib24); [Arora et al., 2025](#bib.bib2)) often employ large language models (LLMs) as automated evaluators, using task-specific rubrics to judge the quality of generated outputs. In our CodeWikiBench benchmark, we similarly construct a set of hierarchical rubrics based on the official documentation, providing a structured and fine-grained framework to evaluate the quality and completeness of generated repository-level documentation.

## Appendix C Rubric Reliability Assessment

To ensure the quality and trustworthiness of automatically generated evaluation rubrics, we developed a comprehensive reliability assessment framework that quantifies the consistency and structural integrity of rubrics produced by different language models. This assessment methodology provides empirical measures of rubric reliability across multiple dimensions.

Given a set of $n$ rubrics $\{R_{1},R_{2},\ldots,R_{n}\}$ produced by different models for the same documentation corpus, we compute pairwise consistency scores across both semantic and structural dimensions.

### C.1 Semantic Consistency Analysis

We evaluate semantic consistency by extracting all requirement texts from each rubric and compute semantic similarity using distributed representations. Let $T_{i}=\{t_{1}^{(i)},t_{2}^{(i)},\ldots,t_{m_{i}}^{(i)}\}$ denote the set of requirement texts extracted from rubric $R_{i}$, where $m_{i}$ represents the total number of requirements in $R_{i}$.

For each requirement text $t_{k}^{(i)}\in T_{i}$, we identify its best semantic match in $T_{j}$ using cosine similarity between embeddings:

|  | $$ \text{sim}_{\text{best}}(t_{k}^{(i)},T_{j})=\max_{t_{\ell}^{(j)}\in T_{j}}\cos(\mathbf{e}(t_{k}^{(i)}),\mathbf{e}(t_{\ell}^{(j)})) $$ |  | (1) | 

where $\mathbf{e}(\cdot)$ represents the embedding function and $\cos(\cdot,\cdot)$ denotes cosine similarity. The bidirectional semantic similarity between rubrics is then:

|  | $\displaystyle\text{Sim}_{\text{semantic}}(R_{i},R_{j})$ | $\displaystyle=\frac{1}{m_{i}+m_{j}}\Bigg(\sum_{k=1}^{m_{i}}\text{sim}_{\text{best}}(t_{k}^{(i)},T_{j})$ |  |  | 
|  |  | $\displaystyle\quad+\sum_{\ell=1}^{m_{j}}\text{sim}_{\text{best}}(t_{\ell}^{(j)},T_{i})\Bigg)$ |  | (2) | 

This formulation ensures that both the coverage of requirements from $R_{i}$ in $R_{j}$ and vice versa are considered, providing a balanced measure of semantic overlap.

### C.2 Structural Consistency Analysis

Structural consistency evaluates the architectural similarity between rubrics, focusing on hierarchical organization rather than content semantics. We define a comprehensive set of structural features for each rubric:

- • 
Maximum depth ($d$): The deepest level in the rubric hierarchy
- • 
Total items ($N$): The total number of rubric items across all levels
- • 
Weight distribution ($W$): The frequency distribution of importance weights

The structural similarity between rubrics $R_{i}$ and $R_{j}$ combines multiple normalized metrics:

|  | $$ \text{Sim}_{\text{depth}}(R_{i},R_{j})=1-\frac{\|d_{i}-d_{j}\|}{\max(d_{i},d_{j},1)} $$ |  | (3) | 

|  | $$ \text{Sim}_{\text{items}}(R_{i},R_{j})=1-\frac{\|N_{i}-N_{j}\|}{\max(N_{i},N_{j},1)} $$ |  | (4) | 

For weight distribution similarity, we compute the overlap between normalized probability distributions:

|  | $$ \text{Sim}_{\text{weights}}(R_{i},R_{j})=\sum_{w\in W_{i}\cup W_{j}}\min(P_{i}(w),P_{j}(w)) $$ |  | (5) | 

where $P_{i}(w)$ represents the normalized frequency of weight $w$ in rubric $R_{i}$.

The overall structural similarity is computed as:

|  | $\displaystyle\text{Sim}_{\text{structural}}(R_{i},R_{j})$ | $\displaystyle=\frac{1}{3}\Big(\text{Sim}_{\text{depth}}(R_{i},R_{j})$ |  |  | 
|  |  | $\displaystyle\quad+\text{Sim}_{\text{items}}(R_{i},R_{j})$ |  | (6) | 
|  |  | $\displaystyle\quad+\text{Sim}_{\text{weights}}(R_{i},R_{j})\Big)$ |  | (7) | 

### C.3 Overall Reliability Score

The overall reliability score aggregates consistency measures across all model pairs. For $n$ models, we compute $\binom{n}{2}$ pairwise comparisons and derive summary statistics:

|  | $$ \text{Score}^{semantic}_{\text{reliability}}=\frac{1}{\binom{n}{2}}\sum_{i=1}^{n-1}\sum_{j=i+1}^{n}\text{Sim}_{\text{semantic}}(R_{i},R_{j}) $$ |  | (8) | 

|  | $$ \text{Score}^{structural}_{\text{reliability}}=\frac{1}{\binom{n}{2}}\sum_{i=1}^{n-1}\sum_{j=i+1}^{n}\text{Sim}_{\text{structural}}(R_{i},R_{j}) $$ |  | (9) | 

Table [3](#A3.T3) presents the reliability assessment results across our benchmark repositories, demonstrating consistent rubric generation with average semantic reliability of 73.65% and structural reliability of 70.84%.

## Appendix D Complementary Experimental Results

To further validate CodeWiki’s effectiveness across diverse programming languages and repository types, we conducted additional experiments on 14 repositories spanning 7 programming languages. Table [4](#A4.T4) presents comprehensive results using CodeWiki-kimi-k2 (documentation generated using Kimi K2 Instruct) compared against the DeepWiki baseline.

| Repository | Language | LOC | System | Score (%) | Coverage | Improvement (%) | 
| chartjs–Chart.js | JavaScript | 90,925 | DeepWiki | 88.71 ± 3.29 | 57/61 | – | 
|  |  |  | CodeWiki-kimi-k2 | 84.01 ± 3.55 | 54/61 | -4.70 | 
| marktext–marktext | JavaScript | 61,574 | DeepWiki | 81.64 ± 4.67 | 50/57 | – | 
|  |  |  | CodeWiki-kimi-k2 | 82.49 ± 2.51 | 51/57 | +0.85 | 
| storybookjs–storybook | TypeScript | 364,606 | DeepWiki | 72.07 ± 3.59 | 64/78 | – | 
|  |  |  | CodeWiki-kimi-k2 | 83.49 ± 2.31 | 69/78 | +11.42 | 
| mermaid-js–mermaid | TypeScript | 157,160 | DeepWiki | 73.81 ± 4.05 | 59/67 | – | 
|  |  |  | CodeWiki-kimi-k2 | 71.52 ± 5.36 | 57/67 | -2.29 | 
| qmk–qmk\_firmware | C | 1,099,824 | DeepWiki | 81.23 ± 2.62 | 94/110 | – | 
|  |  |  | CodeWiki-kimi-k2 | 72.01 ± 2.63 | 88/110 | -9.22 | 
| sumatrapdfreader–sumatrapdf | C | 1,699,044 | DeepWiki | 55.81 ± 6.29 | 31/40 | – | 
|  |  |  | CodeWiki-kimi-k2 | 58.92 ± 5.18 | 31/40 | +3.11 | 
| x64dbg–x64dbg | C++ | 207,671 | DeepWiki | 64.42 ± 2.07 | 62/107 | – | 
|  |  |  | CodeWiki-kimi-k2 | 58.01 ± 3.58 | 56/107 | -6.41 | 
| nlohmann–json | C++ | 119,542 | DeepWiki | 66.06 ± 3.08 | 33/57 | – | 
|  |  |  | CodeWiki-kimi-k2 | 61.28 ± 2.35 | 30/57 | -4.78 | 
| FluentValidation–FluentValidation | C# | 16,452 | DeepWiki | 76.48 ± 2.33 | 41/48 | – | 
|  |  |  | CodeWiki-kimi-k2 | 70.03 ± 2.90 | 38/48 | -6.45 | 
| git-ecosystem–git-credential-manager | C# | 40,812 | DeepWiki | 87.03 ± 2.58 | 66/70 | – | 
|  |  |  | CodeWiki-kimi-k2 | 82.78 ± 0.90 | 61/70 | -4.25 | 
| material-components–material-components-android | Java | 244,092 | DeepWiki | 70.99 ± 2.92 | 79/96 | – | 
|  |  |  | CodeWiki-kimi-k2 | 79.16 ± 4.32 | 89/96 | +8.17 | 
| trinodb–trino | Java | 1,535,202 | DeepWiki | 55.27 ± 3.76 | 48/68 | – | 
|  |  |  | CodeWiki-kimi-k2 | 84.80 ± 2.84 | 62/68 | +29.53 | 
| RasaHQ–rasa | Python | 147,711 | DeepWiki | 80.94 ± 3.15 | 64/70 | – | 
|  |  |  | CodeWiki-kimi-k2 | 81.10 ± 2.69 | 64/70 | +0.16 | 
| microsoft–graphrag | Python | 30,390 | DeepWiki | 76.34 ± 3.28 | 48/56 | – | 
|  |  |  | CodeWiki-kimi-k2 | 79.29 ± 2.96 | 50/56 | +2.95 | 
| Average |  |  | DeepWiki | 73.62 ± 3.41 |  | – | 
|  |  |  | CodeWiki-kimi-k2 | 74.87 ± 3.15 |  | +1.25 | 

These complementary results reinforce our findings from the main experiments, showing an average improvement of 1.25% across 14 diverse repositories. Notably, CodeWiki achieves substantial gains in several large-scale projects, including a remarkable 29.53% improvement on the Trino database engine (1.5M LOC) and 11.42% on the Storybook UI development platform (365K LOC). The results further validate that CodeWiki’s hierarchical approach generalizes well across different repository characteristics and programming paradigms.

## Appendix E Implementation Details

### E.1 Model Configurations

##### Documentation Generation Agent

We evaluate CodeWiki with two model configurations:

- • 
CodeWiki-sonnet-4: Claude Sonnet 4 (claude-sonnet-4-20250514) 
  - – 
Temperature: 0.0
  - – 
Max tokens: 32768
  - – 
Context window: 200K tokens
- • 
CodeWiki-kimi-k2: Kimi K2 Instruct (kimi-k2-instruct-0905) 
  - – 
Temperature: 0.0
  - – 
Max tokens: 32768
  - – 
Context window: 200K tokens

##### Rubric Generation Agents

- • 
Model 1: Claude Sonnet 4 (Temperature: 0.0)
- • 
Model 2: Gemini 2.5 Pro (Temperature: 0.0)
- • 
Model 3: Kimi K2 Instruct (Temperature: 0.0)
- • 
Max tokens per generation: 32768

##### Judge Agents

- • 
Judge 1: Gemini 2.5 Flash (Temperature: 0.0)
- • 
Judge 2: GPT OSS 120B (Temperature: 0.0)
- • 
Judge 3: Kimi K2 Instruct (Temperature: 0.0)
- • 
Binary scoring: 0 (not satisfied) or 1 (satisfied)

### E.2 Processing Parameters

- • 
Module decomposition threshold: 32768 tokens per leaf module
- • 
Maximum delegation depth: 3 levels
