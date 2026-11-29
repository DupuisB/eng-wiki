---
title: 'Toward an Evidence-Based Template for Agent Instruction Files: An Empirical
  Study of Adoption, Consistency, and Maintenance'
url: https://arxiv.org/html/2611.02383
published_at: '2026-01-31'
fetched_at: '2026-11-29T22:11:56.409137+00:00'
tier: 1
research_tag: agents-md-design
---

# Toward an Evidence-Based Template for Agent Instruction Files: An Empirical Study of Adoption, Consistency, and Maintenance

###### Abstract

AI coding agents rely on repository-level instruction files to understand project conventions, development workflows, and constraints. However, different agents support different instruction formats, and limited empirical evidence exists about how these files are adopted, what information they contain, whether coexisting formats provide consistent guidance, and how they are maintained. We conduct an empirical study of 3,387 instruction files from 1,000 GitHub repositories across four formats: AGENTS.md, CLAUDE.md, GitHub Copilot instructions, and Cursor rules. We find that 42.2% of instruction-bearing repositories in the higher-popularity cohort maintain multiple formats. Among 386 manually examined pairs of corresponding sections, 16.1% provide divergent guidance. Our maintenance analysis further shows that 40.4% of the analyzed files have only one recorded modification event and that maintenance patterns differ across formats. Based on category prevalence and category addition ratios (CAR), we derive an evidence-based template containing ten Required, four Gap, and two Recommended categories. In an exploratory generation experiment, explicit template guidance increases structural category coverage from 18.7% to 82.8%. We further introduce AGIT-Instruct, a benchmark for evaluating instruction-file generation through structural coverage and content alignment. Across four generation configurations, retrieval-augmented generation achieves the highest full-file ROUGE-1 F1 of 0.459. A manual assessment of 278 generated category instances finds that 19.4% fully preserve and 61.2% partially preserve developer-written intent. Our findings provide empirical guidance for organizing and maintaining agent instruction files and demonstrate that structural completeness alone is insufficient for evaluating automatically generated instructions. Our replication package is available at [https://github.com/mehedisresearch/AGIT-Template](https://github.com/mehedisresearch/AGIT-Template).

###### Keywords:

agent instruction files, agentic coding, context engineering, empirical software engineering, software maintenance, text generation, mining software repositories
## 1 Introduction

Large language models (LLMs) are increasingly integrated into software development through AI coding agents that can inspect repositories, modify source code, execute tests, and create pull requests with limited human intervention ([Li et al., 2026](#bib.bib33); [Hassan et al., 2026](#bib.bib41)). These agents perform multi-step development
tasks that require knowledge of
repository-specific practices, including
build procedures, testing workflows, coding
conventions, architectural constraints,
and restrictions on code changes. Much of this information is distributed across source code, documentation, configuration files, and development workflows. Providing agents with the appropriate repository context has therefore become an important concern in agentic software engineering  ([Mohsenimofidi et al., 2026](#bib.bib57)).

One mechanism for providing this context is the *agent instruction files*. Such files contain repository-specific guidance that coding agents can consult when performing development tasks. These files commonly describe build and test commands, coding conventions, repository structure, and restrictions on code modifications ([Chatlatanagulchai et al., 2025](#bib.bib35); [Chatlatanagulchai et al., 2026b](#bib.bib34)). Different coding tools have introduced different instruction-file formats, including AGENTS.md, CLAUDE.md, GitHub Copilot instructions, and Cursor rules. Although these formats serve similar purposes, they differ in their conventions and configuration mechanisms  ([Galster et al., 2026](#bib.bib6); [Jiang and Nam, 2026](#bib.bib36)). Consequently, repositories that use multiple coding agents may need to maintain several instruction files simultaneously.

The coexistence of multiple instruction file formats introduces a potential maintenance challenge. Galster et al. ([Galster et al., 2026](#bib.bib6)) found that developers configure coding agents through different repository-level artifacts, with distinct configuration practices emerging across tools. Different files may legitimately contain agent-specific guidance, and their presence alone does not imply duplication or inconsistency. However, when multiple files describe the same repository practice, their instructions must remain aligned as the project evolves. For example, a repository may maintain both an AGENTS.md file containing general development conventions and a CLAUDE.md file providing guidance for Claude Code. If both files describe the repository’s testing practices, differences in their instructions could leave agents with different information about the same development task. If one representation changes while another does not, different agents may receive different guidance for the same development activity. Conversely, apparently different sections may provide complementary information rather than conflicting instructions. Such differences may reflect tool-specific requirements rather than errors. Understanding multi-format repositories therefore requires examining not only whether instruction files coexist, but also what information they contain, how their guidance relates across formats, and how these artifacts are maintained over time.

Recent empirical studies have begun to characterize agent instruction files and related configuration artifacts. Chatlatanagulchai et al. ([Chatlatanagulchai et al., 2025](#bib.bib35)) investigated Claude Code manifests and characterized the information developers provide to coding agents. Their subsequent work examined agent instruction files more broadly  ([Chatlatanagulchai et al., 2026b](#bib.bib34)). Galster et al. ([Galster et al., 2026](#bib.bib6)) studied configuration practices for agentic AI, while Jiang and Nam ([Jiang and Nam, 2026](#bib.bib36)) investigated Cursor rules. Other studies have examined instruction file quality and maintenance. Ardic et al. ([Ardic et al., 2026](#bib.bib26)) investigated issues in AGENTS.md files, and Voria et al. ([Voria et al., 2026](#bib.bib25)) studied how developers maintain and evolve agent instructions. These studies establish an important foundation for understanding agent instruction practices.

Despite this progress, several questions remain. First, prior studies often focus on individual formats, configuration mechanisms, or aspects of instruction quality, leaving limited evidence about how different instruction formats coexist within the same repository. Second, the presence of similar topics does not establish that corresponding sections provide equivalent guidance. Two files may both contain a testing section while prescribing different commands or constraints. Third, existing work has provided limited comparative evidence about how instruction files are maintained across formats and which categories are predominantly added or removed during their evolution. Finally, content prevalence and maintenance behavior have rarely been considered together when determining which instruction categories should be included in a reusable template. These gaps also affect automated instruction generation. Prior research has investigated the role of repository context and instructions in agent behavior ([Mohsenimofidi et al., 2026](#bib.bib57); [Lulla et al., 2026](#bib.bib37); [Gloaguen et al., 2026](#bib.bib38)). However, generating an instruction file requires more than producing plausible text. The generated file should cover relevant instruction categories and communicate guidance that is consistent with developers’ intentions. A model may produce fluent instructions while omitting important categories. Conversely, a generated instruction file may cover many expected categories while providing generic, incomplete, or inaccurate content. Therefore, evaluating instruction generation requires considering both *structural coverage* and *content alignment*. In particular, the presence of a category does not establish that its instructions preserve the complete developer intent.

To investigate the above-mentioned issues, we conduct an empirical study of 3,387 agent instruction files from 1,000 GitHub repositories selected from the AIDev dataset ([Li et al., 2026](#bib.bib33)). We examine four instruction formats: AGENTS.md, CLAUDE.md, GitHub Copilot instructions, and Cursor rules. We formulate three research questions (RQs) to understand their adoption, content, and maintenance practices.

  RQ1: How are agent instruction files adopted across repositories and formats? Understanding adoption is important to determine how widely developers use agent instruction files and whether multiple formats coexist within repositories. We find that instruction files are more common in high-popularity repositories (66.2%) than in low-popularity repositories (50.2%). Among high-popularity repositories containing instruction files, 42.2% maintain multiple formats, indicating that developers often provide guidance for more than one coding agent.
  RQ2: What information do agent instruction files contain, and how consistent are they across formats?
Examining their content and consistency is important to identify what guidance developers provide and whether different agents receive compatible instructions within the same repository. We manually code instruction files using the taxonomy of Chatlatanagulchai et al. ([Chatlatanagulchai et al., 2026b](#bib.bib34)) and find that files within the same repository often cover similar topics. However, 16.1% of 386 manually examined section pairs provide divergent guidance. We also identify underrepresented categories, including security, ownership, maintenance, and performance requirements.
  RQ3: How do developers maintain agent instruction files over time? Investigating maintenance is important to understand how developers update instruction files as repositories evolve. We analyze modification frequency, ownership concentration, churn ratio, lifecycle patterns, and update triggers. We find that 40.4% of the analyzed files have only one recorded modification event. Maintenance patterns also differ across formats, particularly in whether instruction updates occur independently or alongside other repository changes.

Based on the results of these research questions, we derive an evidence-based template containing 16 categories organized into ten Required, four Gap, and two Recommended categories. The tier assignment combines category prevalence with the category addition ratio (CAR), which captures whether observed category-change events are dominated by additions or deletions. The template is intended as an empirically motivated authoring aid rather than a universally optimal instruction structure: its tiers reflect patterns in the analyzed corpus and do not imply that every category is necessary for every repository. We then examine how the template can support automated instruction generation. In an exploratory comparison, explicit template guidance increases structural category coverage from 18.7% to 82.8%. To evaluate generation more systematically, we introduce AGIT-Instruct, a benchmark constructed with 1,815 eligible instruction files across 522 repositories. Its repository-disjoint evaluation set contains 62 files and 556 reference category instances. We evaluate GPT-4o-mini using zero-shot prompting and retrieval-augmented generation (RAG), together with CodeLlama-13B in base and QLoRA-adapted configurations. GPT-4o-mini zero-shot achieves the highest structural coverage (82.8%), while RAG achieves the highest full-file ROUGE-1 F1 (0.459). QLoRA improves CodeLlama-13B’s full-file embedding similarity from 0.373 to 0.608 despite substantially lower structural coverage. These results demonstrate that category presence and content alignment capture different properties of generated instructions. We further manually examine 278 RAG-generated category instances from 16 instruction categories. Of these, 19.4% fully preserve the developer-written reference intent, 61.2% preserve it only partially, and 19.4% are missing. The predominance of partial matches indicates that generated instructions can capture the general purpose of a section while omitting individual requirements, conditions, or constraints.

Based on our findings, we provide actionable recommendations for developers, tool providers, and researchers. Developers can use our proposed template to document essential repository guidance and coordinate instructions across multiple formats. Tool providers can develop automated mechanisms to identify overlapping guidance, detect potential inconsistencies, and support timely updates. Researchers can further improve instruction generation by focusing on preserving developer intent rather than merely achieving structural coverage or semantic similarity.

Paper Organization. The remainder of this paper is organized as follows. Section [2](#S2) presents a motivating example, and Section [3](#S3) describes the dataset and research methodology. Section [4](#S4) reports the empirical findings. Section [5](#S5) introduces the evidence-based template and maintenance protocol. Section [6](#S6) presents AGIT-Instruct and the generation evaluation. Section [7](#S7) discusses the findings and their implications, followed by related work in Section [8](#S8), threats to validity in Section [9](#S9), and conclusions in Section [10](#S10).

## 2 Motivating Example

We found a motivating example in Dawarich, a popular open-source
location-history tracking application built
primarily with Ruby on Rails. As of October
2026, the repository had approximately
10,600 GitHub stars and 390 forks, making
it a useful real-world example of an
actively maintained project with multiple
agent instruction files.<sup>1</sup><sup>1</sup>
            1
            
            
            
          Repository: [https://github.com/Freika/dawarich](https://github.com/Freika/dawarich).
Repository statistics and instruction files
accessed in October 2026.

Dawarich maintains both AGENTS.md
and CLAUDE.md at the repository
root. Although both files provide
development guidance, they differ in
their formatting instructions.
Specifically, AGENTS.md
instructs agents to check JavaScript
formatting using Prettier
(npx prettier --check app/javascript),
whereas CLAUDE.md requires
Biome for JavaScript and CSS formatting
(npx @biomejs/biome check --write).
Both files also describe testing
procedures involving RSpec and Playwright,
but organize the commands differently.
<sup>2</sup><sup>2</sup>
            2
            
            
            
          [https://github.com/Freika/dawarich/blob/master/AGENTS.md](https://github.com/Freika/dawarich/blob/master/AGENTS.md)
and
[https://github.com/Freika/dawarich/blob/master/CLAUDE.md](https://github.com/Freika/dawarich/blob/master/CLAUDE.md).

This example illustrates that multiple instruction files can cover the same development activities while prescribing different workflows. Although such differences may be intentional, they can create confusion for coding agents and require coordinated maintenance when development practices change. This motivates our investigation of instruction file adoption, cross-format content consistency, and maintenance practices.

## 3 Methodology

To answer our three research questions, we collect and process agent instruction files from open-source repositories using the AIDev dataset ([Li et al., 2026](#bib.bib33)). Figure [1](#S3.F1) illustrates the overall study pipeline.
We identify repositories that use AI coding agents, detect their
instruction files across four formats, and apply three complementary
analyses covering adoption, content similarity, and maintenance
behavior.

#### Repository Selection.

We use the AIDev dataset ([Li et al., 2026](#bib.bib33)), which contains 932,791 pull requests submitted by different AI coding agents (e.g., OpenAI Codex, GitHub Copilot, Cursor, and Claude Code) across 116,211 open-source GitHub repositories. We divide the repositories into two cohorts based on the median GitHub star count, a commonly used proxy for repository popularity and community engagement ([Borges et al., 2016](#bib.bib24)). The top cohort contains repositories with star counts above the median, while the bottom cohort contains those below the median. We randomly sample 500 repositories from each cohort, yielding 1,000 repositories in total. For each repository, we collect its name, primary programming language, star count, fork count, and license. This stratified sampling strategy enables us to compare agent instruction practices across repositories with different popularity levels.

#### Instruction File Detection.

Since AIDev [Li et al. (2026)](#bib.bib33) provides pull request metadata rather than the complete content of agent instruction files, we additionally clone the 1,000 selected repositories and extract instruction files directly from their checked-out contents for subsequent analysis. We identify four formats using case-insensitive filename matching: AGENTS.md, CLAUDE.md, .github/copilot instructions.md, and .cursorrules. Each detected file is recorded as a separate observation linked to its repository, relative path, and source format. When a repository contains multiple instruction files, we retain each file separately. We record two repository-level indicators: whether a repository contains at least one instruction file and whether it contains multiple instruction formats. These indicators are computed from unique repository counts, while file-level analyses retain all detected files. Instruction-file adoption therefore describes repository-level presence at the inspected revision. We separately use pull request histories and patches from [Li et al. (2026)](#bib.bib33) to analyze recorded instruction-file modifications in RQ3.

#### Content Category Mapping.

To compare content across the four formats, we map each section of every file to one of 16 semantic categories using the taxonomy of Chatlatanagulchai et al. [Chatlatanagulchai et al. (2026b)](#bib.bib34). The 16 categories cover the main topics found in agent instruction files: Do/Don’t rules, Build/run/install, Repository structure, Test/CI commands, Code style, Architecture, Domain models, API/contracts, Examples, Tooling agent config, Git/PR conventions, Security/secrets, Performance, Maintenance/when to update, Project overview, and Ownership/contacts. For each file we parse its Markdown structure into heading-content pairs.
A coder reads the heading and the text under it, then assigns the pair to the category that best matches its intent. For example, a section titled “Running tests” and one titled “How to test” both map to the Test/CI commands category, even though their headings differ. If a file has multiple sections that express the same category, the category is recorded once for that file. Two authors independently classified an agreement sample of 400 instruction files using the 16-category taxonomy and a shared coding guide. The guide included category definitions and representative examples. We computed Cohen’s kappa [Cohen (1960)](#bib.bib65) on the independently assigned labels and obtained $\kappa=0.80$. The authors discussed disagreements until they reached consensus on the category assignments and coding guidelines. Following this reconciliation, one author classified the remaining instruction files using the agreed guidelines. We subsequently used the resulting labels to calculate category prevalence across the four instruction formats.

#### Statistical Tests.

To identify statistically significant differences across the four file formats, we use the Mann-Whitney U test at a significance level of $\alpha=0.05$. For comparisons across more than two groups we use the Kruskal-Wallis  [(2008)](#bib.bib55). We compute Cliff’s delta $d$ ([Cliff, 1993](#bib.bib64)) to quantify effect size using the following thresholds:

|  | $$ \text{Effect size}=\begin{cases}\textit{negligible,}&\text{if }\|d\|<0.147\\ \textit{small,}&\text{if }0.147\leq\|d\|\leq 0.33\\ \textit{medium,}&\text{if }0.33<\|d\|\leq 0.474\\ \textit{large,}&\text{if }0.474<\|d\|\leq 1\end{cases} $$ |  | (1) | 

## 4 Results

### 4.1 RQ1: How Are Agent Instruction Files Adopted Across Repositories and Formats?

#### Motivation.

The motivating example in section [2](#S2) shows that a large, actively maintained repository can carry more than one instruction format at the same time. It is not clear whether this multi-format practice is common across projects or limited to a few high-profile cases. Differences in adoption across repository popularity levels may reflect differences in development practices. However, the presence of an instruction file alone does not establish its quality or usefulness. Understanding how often each format appears, and in which kinds of repositories, is the foundation for the content and maintenance analyses that follow.

#### Approach.

We measure five metrics for the top and bottom cohorts. *Overall adoption rate* is the percentage of repositories that contain at least one instruction file. *Per-format adoption rate* is the percentage of repositories that contain a file of each specific format. A repository can appear in more than one format count, so these percentages are not mutually exclusive. *Multi-file adoption rate* is the percentage of instruction file bearing repositories that contain two or more formats at the same time. *Co-occurrence pairs* count how many repositories contain each specific combination of two formats (for example, AGENTS.md and CLAUDE.md together). *Language-stratified adoption rate* is the overall adoption rate broken down by primary programming language, to check whether format preferences differ across language communities.
We also fit a logistic regression model using log-transformed star count, log-transformed fork count, cohort membership, and primary programming language as predictors, and report odds ratios to quantify which factors are associated with higher adoption. Finally, we divide all 1,000 repositories into four star-count quartiles to study how adoption changes continuously across the popularity range.

#### Findings.

Instruction-file adoption is higher among repositories with more stars. In the higher-popularity cohort, 66.2% of repositories contain at least one instruction file, compared with 50.2% in the lower-popularity cohort (Figure [2](#S4.F2)a). Across star-count quartiles, adoption rates are 50.4%, 50.0%, 62.8%, and 69.6%, respectively (Figure [2](#S4.F2)b). Adoption is therefore generally higher in the upper quartiles, although the pattern is not strictly monotonic. The logistic regression also indicates a positive association between log-transformed star count and instruction-file presence, with an odds ratio of 1.171.

AGENTS.md is the dominant format, except in C#. Across both cohorts, AGENTS.md leads at 50.0% (top) and 31.6% (bottom), followed by CLAUDE.md at 40.4% and 24.6%. copilot-instructions.md ranks third at 23.2% and 17.6%, while .cursorrules remains rare at 4.6% and 2.8%. C# repositories break this pattern: Copilot instructions leads at 53.4% across both tiers, reflecting the deep integration of GitHub Copilot in the Visual Studio ecosystem ([Galster et al., 2026](#bib.bib6)).

Multiple instruction formats coexist more frequently in the higher-popularity cohort. Among repositories containing at least one instruction file, 42.2% of the higher-popularity cohort and 21.6% of the lower-popularity cohort contain two or more formats. The most common co-occurring pair is AGENTS.md and CLAUDE.md, observed in 231 repositories. Such coexistence creates opportunities for guidance to diverge when related instructions are maintained independently. However, the presence of multiple formats does not itself establish inconsistent or outdated guidance.

### 4.2 $\mathbf{RQ_{2}}$: How Similar Are Agent Instruction Files in Content?

#### Motivation.

RQ1 shows that multiple agent instruction file formats frequently coexist within the same repository. However, their coexistence does not reveal whether they provide similar or different guidance. As illustrated by the Dawarich example, two instruction files may address the same development activity while prescribing different tools or workflows. Such differences may reflect agent-specific requirements or introduce inconsistencies in repository guidance. Therefore, we investigate what information categories are covered across the four formats and how consistent their instructions are within the same repository.

#### Approach.

We analyse 3,387 instruction files: 1,677 AGENTS.md, 1,107 CLAUDE.md, 538 copilot-instructions.md, and 65 .cursorrules. We study content at two levels (a) Topic-level similarity, (b) Instruction-level consistency.

(a) Topic-level similarity. We measure how much sibling files overlap in the subjects they cover using *Jaccard similarity*. Jaccard similarity compares two sets by computing the ratio of shared items to total items: a score of 1.0 means perfect overlap and 0.0 means no shared items. We compute Jaccard at two sub-levels using the raw instruction files directly. *Heading-level Jaccard* compares the literal section titles in each file. *Category-level Jaccard* compares the semantic topics covered by each file, regardless of how those topics are named. For example, “Running tests” and “Test commands” are different headings but map to the same category. We report both Jaccard values for every co-occurring format pair within the same repository.

Category labeling and prevalence. We map instruction sections to the 16-category taxonomy described in Section [3](#S3.SS0.SSS0.Px3). Two authors independently coded the agreement sample, obtaining Cohen’s $\kappa=0.80$. After resolving disagreements and finalizing the coding guidelines, one author classified the remaining files. We use these category assignments to calculate prevalence across the four formats, as reported in Table [2](#S4.T2).

(b) Instruction-level consistency. Topic overlap tells us whether sibling files cover the same ground. It does not tell us whether they give agents the same instructions about that ground. To assess instruction-level consistency, we first construct all eligible section pairs
by matching sections assigned to the same
category across different instruction file
formats within the same repository.
From these pairs, we randomly select
386 for manual examination, following
the conventional sample-size calculation
for a 95% confidence level with a 5%
margin of error  ([Cochran, 1977](#bib.bib23)). We additionally examine their applicability scopes and find that 186 pairs (48.2%) share the same repository-wide or directory scope, 193 (50.0%) belong to different directory or component scopes, and 7 (1.8%) have unclear scope. Thus, our comparison captures differences in guidance across formats without assuming that all paired instructions apply to the same component. We embed each section using the all-MiniLM-L6-v2 sentence embedding model ([Reimers and Gurevych, 2019](#bib.bib20)), which converts text into a numerical vector that captures meaning, placing sections with similar meaning close together in vector space. We chose this model because it is the most downloaded and most
liked sentence-similarity model on Hugging Face, indicating strong
community trust and widespread adoption. This model employs
self-attention distillation to capture contextual information effectively while maintaining computational efficiency [Huang et al. (2026)](#bib.bib43). Two annotators independently label each pair as *equivalent* or *non-equivalent*. A pair is *equivalent* if both sections give consistent guidance: either the same operational instruction in different words, or different but compatible information that an agent can follow without conflict. A pair is *non-equivalent* if an agent following one section would behave differently from one following the
other. For example, one section says pnpm install while the other says npm install. Within non-equivalent pairs we further record whether any pair is *contradictory*: giving instructions that an agent cannot simultaneously follow. We report the proportion of equivalent and non-equivalent pairs with 95% confidence intervals and inter-annotator agreement using Cohen’s $\kappa$ ([Cohen, 1960](#bib.bib65)).

| Label | Count | % | 
|---|---|---|
| Same guidance, different words | 126 | 32.6% | 
| Compatible, complementary | 198 | 51.3% | 
| Total equivalent/compatible | 324 | 83.9% | 
| Divergent | 62 | 16.1% | 
| Contradictory | 0 | 0.0% | 
| Total non-equivalent | 62 | 16.1% | 

#### Findings.

The four formats cover the same topics but describe them
in different words. Figure [3](#S4.F3) shows the section similarity results. When AGENTS.md and CLAUDE.md coexist in the same repository, their category-level Jaccard is 0.929 (median), meaning the two files cover nearly identical topics. Their heading-string Jaccard is only 0.273 (median), meaning fewer than one in three section headings uses the same wording. Both files have a section about testing but one calls it “Running tests” and the other “Test commands.” Both have a section about building but one says “Setup” and the other says “Build and run.” The files are covering the same ground in different words. This matters because when a developer updates one section, there is no obvious heading-level signal that a differently-named section in a sibling file covers the same topic and may need the same update. .cursorrules is an exception: its vocabulary Jaccard with any other format is below 0.015, reflecting its distinct compact rule syntax that differs structurally from the other three formats ([Jiang and Nam, 2026](#bib.bib36); [Sun et al., 2026](#bib.bib30)).

| Category | AGENTS | CLAUDE | Copilot | Cursor | Mean% | 
|---|---|---|---|---|---|
| Do / Don’t rules | 80.1 | 69.8 | 90.5 | 84.6 | 81.2 | 
| Build / run / install | 87.1 | 71.2 | 70.1 | 55.4 | 71.0 | 
| Repository structure | 77.5 | 68.3 | 67.8 | 69.2 | 70.7 | 
| Tooling / agent config | 76.3 | 81.8 | 61.9 | 36.9 | 64.2 | 
| Examples / snippets | 71.7 | 64.1 | 57.4 | 60.0 | 63.3 | 
| Domain models | 69.5 | 64.0 | 59.9 | 50.8 | 61.0 | 
| Test / CI commands | 79.5 | 62.1 | 57.8 | 36.9 | 59.1 | 
| API / interface contracts | 64.3 | 55.6 | 51.9 | 52.3 | 56.0 | 
| Architecture / design | 60.7 | 58.3 | 55.0 | 44.6 | 54.6 | 
| Code style / formatting | 51.9 | 49.0 | 58.9 | 50.8 | 52.6 | 
| Git / PR conventions | 58.1 | 48.8 | 52.8 | 15.4 | 43.8 | 
| Project overview | 48.6 | 39.5 | 42.8 | 23.1 | 38.5 | 
| Performance requirements | 32.7 | 39.2 | 36.2 | 26.2 | 33.6 | 
| Security / secrets | 36.3 | 29.9 | 32.0 | 21.5 | 29.9 | 
| Maintenance / when to update | 36.6 | 39.7 | 26.8 | 3.1 | 26.6 | 
| Ownership / contacts | 25.6 | 17.9 | 16.2 | 15.4 | 18.8 | 
| Total Number of Files | 1,677 | 1,107 | 538 | 65 | 3,387 | 

A subset of corresponding sections provides divergent guidance. Table [1](#S4.T1) presents the instruction-level consistency results for 386 examined section pairs. Inter-annotator agreement is Cohen’s $\kappa=0.85$. Of these pairs, 324 (83.9%) provide equivalent or complementary guidance: 126 (32.6%) express the same instructions in different words, while 198 (51.3%) provide compatible, non-conflicting information. The remaining 62 pairs (16.1%) provide divergent guidance that may lead to different agent behavior depending on which file is consulted. No explicitly contradictory pair was identified. These results indicate that differences between corresponding sections are not necessarily direct conflicts. Some differences may reflect agent-specific requirements or different levels of detail, while others may arise from independently maintained guidance. The high proportion of compatible but non-identical sections suggests that consolidating instruction files requires attention to complementary information.
The 16 section categories vary widely in how often they appear across the four formats. Table [2](#S4.T2) shows the prevalence of each category across all four formats. The most common categories are Do/Don’t rules (81.2% mean), build and install commands (71.0%), and repository structure (70.7%). These categories appear in most files across every format, suggesting that developers across all four tool communities independently converge on the same set of core topics. At the other end, ownership information appears in only 18.8% of files on average, maintenance guidance in 26.6%, security rules in 29.9%, performance requirements in 33.6%, and project overview in 38.5%. These five categories are absent from most files of every format. Their consistent absence across all formats and all cohort tiers confirms the finding of Chatlatanagulchai et al.  [Chatlatanagulchai et al. (2026b)](#bib.bib34) and extends it to all four formats.

### 4.3 $\mathbf{RQ_{3}}$: How Do Agent Instruction Files Evolve Over Time?

#### Motivation.

RQ1 and RQ2 characterize instruction files at the inspected repository revision. RQ3 examines their recorded modification histories. Instruction files may require updates when repository practices, build procedures, or development conventions change. However, infrequent modification does not necessarily indicate outdated content, and deletion does not necessarily indicate that the removed guidance lacked value. We therefore examine modification frequency, ownership, churn, update associations, and category-level additions and deletions to characterize observable maintenance practices.

#### Approach.

We analyze 5,396 heading-level edit events across 448 unique instruction files from 283 of our 1,000 selected repositories, covering 943 pull requests recorded in the AIDev dataset ([Li et al., 2026](#bib.bib33)). We timestamp each event using the pull request’s merged\_at value, falling back to created\_at for unmerged pull requests. To characterize instruction-file maintenance, we examine five dimensions: modification frequency (touch count), contributor involvement (ownership concentration), extent of content removal (churn ratio), temporal evolution (lifecycle pattern), and update context (update trigger). Touch count is the number of recorded modification events associated with an instruction file in the available history. A touch count of one indicates that only one event was observed. Ownership concentration is the fraction of all touch events made by the single most active contributor. A score of 1.0 means one person made every change. Churn ratio is the number of lines deleted divided by the total lines changed in a typical update. A churn ratio of 0.0 means updates only add content. A churn ratio of 0.4 means that 40% of changed content in a typical update is deleted, indicating a higher proportion of
content removal relative to
addition-oriented updates. Lifecycle pattern characterizes the distribution of recorded modification events. We distinguish single-touch files, sparse updates (occasional updates with no pattern), burst-taper patterns (intensive early updates then inactivity), and continuous updates (updates spread across the observation period). These labels describe observed histories rather than the long-term status or usefulness of the instruction files. Update trigger classifies what each touch event is associated with. A proactive update has no obvious external cause: a developer updated the file independently. A proactive co-change means the instruction file was modified in the same pull request as code files. A reactive update follows a failed or heavily reviewed agentic pull request within a 14-day lookback window.

Category-level heading changes. To characterize how instruction topics change, we extract heading additions and deletions from instruction-file patches in the AIDev pull request history. We identify added and removed Markdown headings using the corresponding added and deleted lines in each patch and map these headings to the 16 semantic categories. We define the category addition ratio (CAR) for category $c$ as:

|  | $$ CAR=\frac{A_{c}}{A_{c}+D_{c}}, $$ |  | (2) | 

where $A_{c}$ and $D_{c}$ denote the number of recorded category additions and deletions, respectively. A higher ratio indicates that additions account for a greater proportion of the observed category edits. CAR and churn ratio capture different aspects of instruction-file modifications. Churn ratio measures the proportion of changed lines that are deletions, reflecting the extent of content removal during file updates. In contrast, CAR measures the proportion of added headings among all added and deleted headings mapped to a particular instruction category. Thus, churn ratio operates at the line level, whereas CAR captures heading-level addition and deletion patterns across semantic categories. A file may undergo substantial content modifications without changes to its headings, which would affect churn ratio but not CAR.

We compute churn ratio, ownership concentration, and co-change rate following the build coupling and build ownership metrics [McIntosh et al. (2011)](#bib.bib48). Lifecycle pattern classification follows the README lifecycle taxonomy ([Gaughan et al., 2025](#bib.bib52)). We compare formats using Kruskal-Wallis tests with Cliff’s delta for pairwise effect sizes ([, 2008](#bib.bib55); [Cliff, 1993](#bib.bib64)).

| Category | Additions | Deletions | Total changes | CAR | 
| CAR $\geq$ 0.80 |  |  |  |  | 
| Ownership / contacts | 7 | 0 | 7 | 1.000 | 
| Maintenance / when to update | 7 | 1 | 8 | 0.875 | 
| Security / secrets | 116 | 18 | 134 | 0.866 | 
| Git / PR conventions | 309 | 51 | 360 | 0.858 | 
| Do / Don’t rules | 685 | 145 | 830 | 0.825 | 
| Test / CI commands | 266 | 58 | 324 | 0.821 | 
| Repository structure | 336 | 78 | 414 | 0.812 | 
| API / interface contracts | 135 | 33 | 168 | 0.804 | 
| Build / run / install | 959 | 239 | 1,198 | 0.801 | 
| CAR $<$ 0.80 |  |  |  |  | 
| Performance requirements | 131 | 34 | 165 | 0.794 | 
| Examples / snippets | 73 | 19 | 92 | 0.793 | 
| Architecture / design | 329 | 87 | 416 | 0.791 | 
| Code style / formatting | 215 | 57 | 272 | 0.790 | 
| Project overview | 190 | 66 | 256 | 0.742 | 
| Tooling / agent config | 383 | 149 | 532 | 0.720 | 
| Domain models | 156 | 64 | 220 | 0.709 | 

#### Findings.

Most files have few modification events and are maintained by a single person. The median touch count is 2.0 across all four formats: the typical file has exactly two recorded modification events. The median author count is 1.0 for every format. The mean ownership share of the top author is 0.962 for AGENTS.md, 0.910 for CLAUDE.md, 0.908 for .cursorrules, and 0.885 for Copilot instructions. Ownership concentration differs significantly across formats (Kruskal-Wallis $H=12.48$, $p=0.006$), with AGENTS.md showing the highest concentration (Cliff’s $d=0.167$ vs. Copilot instructions, small effect). Ownership concentration may affect how instruction files are maintained, particularly when a repository contains several formats. If different contributors maintain related files, coordinating updates may require additional effort. However, our analysis does not establish that ownership concentration or separation caused the divergent guidance observed in RQ2.

Four in ten files have only one recorded modification event. Figure 4a presents the distribution of observed life-cycle patterns. Overall, 40.4% of files in the maintenance subset have a single recorded touch event. Copilot instruction files have the highest single-touch proportion (47.7%), while CLAUDE.md has the lowest (34.4%) and the highest proportion classified as continuously updated (32.0%). A single observed event does not establish that a file became outdated, or remained unchanged throughout its entire existence. Nevertheless, the distribution illustrates variation in recorded maintenance activity across formats.

The four formats exhibit different observed modification patterns. Figure [4](#S4.F4)b shows the churn ratio distribution. Churn ratio differs significantly across formats (Kruskal-Wallis $H=31.02$, $p<0.001$). The median churn ratios indicate different patterns in the observed changes. AGENTS.md and Copilot instructions have median ratios of 0.0, while CLAUDE.md has a median of 0.014 and .cursorrules has a median of 0.399. These results suggest that observed AGENTS.md modifications are more addition-oriented, whereas cursorrules modifications involve a higher proportion of deleted lines.

Each format is associated with different update triggers. Figure [4](#S4.F4)c shows the trigger distribution. AGENTS.md is predominantly updated proactively and independently: 52.5% of its modifications are standalone proactive updates, not associated with any code change or agent failure. CLAUDE.md is almost always modified alongside code changes: 65.2% of its updates are proactive co-changes, and its co-change rate with non-instruction files is 0.845. Copilot instructions is predominantly updated reactively: 48.2% of its updates are associated with a failed or heavily reviewed
agentic pull request. .cursorrules falls between these with 54.2% proactive co-change. Feature pull requests are the most common associated event across all formats (33.9% of all 5,396 events).

These update associations vary across instruction formats. CLAUDE.md updates more frequently coincide with code changes, whereas Copilot instruction updates are more frequently associated with recent failed or heavily reviewed agentic pull requests. Such associations may indicate differences in maintenance practices, but do not establish the developers’ motivations for updating these files.

Heading-level changes are predominantly additions rather than deletions. Table [3](#S4.T3) presents the numbers of added and deleted headings associated with each instruction category. Build/run/install has the highest number of heading additions (959), followed by Do/Don’t rules (685) and Tooling/agent config (383). Ownership/contacts has a CAR of 1.000, indicating that all seven recorded heading-change events associated with this category were additions. Maintenance/when to update (0.875), Security/secrets (0.866), and Git/PR conventions (0.858) also exhibit high proportions of heading additions. In contrast, Domain models (0.709), Tooling/agent config (0.720), and Project overview (0.742) have relatively higher proportions of heading deletions, although additions still outnumber deletions. These findings suggest that observed heading-level changes are generally addition-oriented across all 16 categories. However, these ratios do not establish whether individual categories or their associated instructions remain unchanged over time.

## 5 An Evidence-Based Template for Agent Instruction Files

Our empirical findings reveal both recurring patterns and differences in the content and maintenance of agent instruction files. Building on these observations, we derive an evidence-based template that organizes repository guidance into a consistent structure while accommodating project-specific requirements.

Prior research on repository documentation demonstrates the value of systematically characterizing documentation content ([Prana et al., 2019](#bib.bib56)). Recent studies of agentic tool configurations similarly show that repository-level context files are an important mechanism for communicating
development guidance ([Chatlatanagulchai et al., 2026b](#bib.bib34); [Galster et al., 2026](#bib.bib6)). However, the presence of instructions does not necessarily establish their usefulness for downstream coding tasks ([Gloaguen et al., 2026](#bib.bib38)).

Accordingly, our template is intended as an empirically motivated authoring aid, rather than a universally optimal instruction structure. It contains 16 categories organized into three tiers: ten Required, four Gap, and two Recommended.

### 5.1 Deriving the Template from Empirical Evidence

We adopt the 16-category taxonomy used in RQ2 ([Chatlatanagulchai et al., 2026b](#bib.bib34)) and combine two measurements to determine category tiers: prevalence and the category addition ratio (CAR).

#### Category prevalence.

We measure the proportion of instruction files containing each category separately for the four formats. For category $c$, the mean prevalence is:

|  | $$ \overline{P}_{c}=\frac{1}{4}\sum_{f=1}^{4}P_{c,f}, $$ |  | (3) | 

where $P_{c,f}$ denotes the prevalence of category $c$ in format $f$. We use an unweighted mean to prevent the larger format-specific corpora from dominating the tier assignment. Consequently, a mean prevalence of 50% does not imply that the category appears in at least half of the files within each individual format.

#### Category addition ratio.

We use the heading-change events examined in RQ3 to characterize the balance of recorded additions and deletions associated with each category. For category $c$:

|  | $$ CAR_{c}=\frac{A_{c}}{A_{c}+D_{c}}, $$ |  | (4) | 

where $A_{c}$ and $D_{c}$ denote the numbers of recorded heading additions and deletions mapped to category $c$, respectively. CAR measures the proportion of these events that are additions. It does not measure section survival, content persistence, or the correctness of the guidance.

#### Tier assignment.

We combine the two measurements using the following selection policy:

|  | $$ \operatorname{Tier}(c)=\begin{cases}\text{Required},&\overline{P}_{c}\geq 50\%,\\ \text{Gap},&\overline{P}_{c}<50\%\land CAR_{c}\geq 0.80,\\ \text{Recommended},&\text{otherwise}.\end{cases} $$ |  | (5) | 

Categories with mean prevalence of at least 50% form the Required tier. Among the remaining categories, those with CAR values of at least 0.80 form the Gap tier. All other categories are classified as Recommended.These thresholds provide a transparent and reproducible selection policy. They are heuristic design decisions informed by the observed corpus, rather than statistically optimized cutoffs or evidence that individual categories improve agent performance.

### 5.2 Template Categories and Authoring Guidance

Table [4](#S5.T4) presents the 16 categories, their empirical measurements, tier assignments, and corresponding authoring guidance. The guidance specifies the kinds of information developers should document without prescribing unverified commands, contacts, or project-specific constraints.

| Category | Tier | Prev.% | CAR | Information to record | 
| Do / Don’t rules | Required | 81.2 | 0.825 | Required and prohibited agent actions, including change boundaries. | 
| Build / run / install | Required | 71.0 | 0.801 | Verified setup, build, and execution commands and prerequisites. | 
| Repository structure | Required | 70.7 | 0.812 | Important directories, file locations, and their responsibilities. | 
| Tooling / agent configuration | Required | 64.2 | 0.720 | Agent settings, applicable tools, permissions, and context references. | 
| Examples / snippets | Required | 63.3 | 0.793 | Representative examples of established project practices. | 
| Domain models | Required | 61.0 | 0.709 | Important domain entities, data structures, and relationships. | 
| Test / CI commands | Required | 59.1 | 0.821 | Verified test commands, CI checks, and validation requirements. | 
| API / interface contracts | Required | 56.0 | 0.804 | Interface constraints, compatibility requirements, and API change rules. | 
| Architecture / design | Required | 54.6 | 0.791 | Component boundaries, dependencies, and relevant design constraints. | 
| Code style / formatting | Required | 52.6 | 0.790 | Coding conventions, naming rules, and formatting tools. | 
| Security / secrets | Gap | 29.9 | 0.866 | Sensitive-data restrictions and verified security practices. | 
| Maintenance / when to update | Gap | 26.6 | 0.875 | Conditions triggering instruction review and update procedures. | 
| Ownership / contacts | Gap | 18.8 | 1.000 | Responsible teams and verified contact or escalation routes. | 
| Git / PR conventions | Gap | 43.8 | 0.858 | Branching, commit, review, and pull-request conventions. | 
| Project overview | Recommended | 38.5 | 0.742 | Project purpose and relevant context. | 
| Performance requirements | Recommended | 33.6 | 0.794 | Established performance constraints and measurement procedures. | 

#### Required categories.

The ten Required categories have mean prevalence values of at least 50%. They cover repository organization, development procedures, coding conventions, interface constraints, and agent-specific configuration. These categories provide the baseline structure of the template.

Here, Required denotes the template’s default coverage tier, not an obligation to fabricate information for every category. Developers should include applicable guidance and omit or explicitly mark information that cannot be established from the repository.

#### Gap categories.

Four categories exhibit lower prevalence but addition-dominated category-change histories: Security/secrets, Maintenance/when to update, Ownership/contacts, and Git/PR conventions. Their mean prevalence ranges from 18.8% to 43.8%, while Category Addition Ratio (CAR) ranges from 0.858 to 1.000. These categories highlight guidance that is less frequently represented in the analyzed files despite a relatively high share of recorded category additions. However, the underlying event counts vary considerably. Ownership/contacts has seven additions and no deletions, while Maintenance/when to update has seven additions and one deletion. Security/secrets has 116 additions and 18 deletions, and Git/PR conventions has 309 additions and 51 deletions. We therefore interpret these ratios as descriptive evidence rather than proof of long-term category importance.

#### Recommended categories.

Project overview and Performance requirements have mean prevalence below 50% and CAR below 0.80. Their Recommended classification does not imply that they are unimportant. For example, repositories with explicit latency, resource, or throughput constraints should document those requirements.

More generally, the tiers describe empirical patterns and support authoring decisions; they do not rank the universal importance of individual categories. This distinction is particularly relevant given recent evidence that unnecessary repository context can increase coding-agent cost without improving task success ([Gloaguen et al., 2026](#bib.bib38)).

### 5.3 Maintenance Protocol

The template also incorporates a maintenance protocol derived from the change patterns observed in RQ3. We identify three review triggers: agent-related errors, repository changes, and periodic accuracy checks. These are practical recommendations informed by our observations rather than experimentally validated interventions.

#### Agent-related errors.

Reactive associations account for 48.2% of Copilot instruction modifications. When an agent error or code review reveals incorrect, missing, or outdated guidance, maintainers should examine the relevant instruction category. However, an agent failure should not automatically result in a new rule without first establishing whether the instructions contributed to the problem.

#### Repository changes.

Proactive co-changes account for 65.2% of CLAUDE.md modifications. Changes affecting build commands, testing procedures, directory structure, dependencies, or interface requirements should therefore prompt a review of related instruction categories. Where multiple agent instruction files describe the same practice, maintainers should check the affected representations for consistency.

#### Periodic accuracy checks.

In the maintenance subset, 40.4% of instruction files have only one recorded modification event. This does not demonstrate that the files are outdated, but motivates periodic verification of documented commands, paths, constraints, and contacts. The review frequency should depend on repository activity; our observations do not establish an optimal interval.

Developers can record these review triggers under the Maintenance/when to update category and identify responsible reviewers under Ownership/contacts. Together, these categories make instruction maintenance an explicit part of the proposed authoring framework.

## 6 AGIT-Instruct: A Benchmark for Template-Based Instruction Generation

The proposed template identifies the information that agent instruction files should contain. However, specifying the expected categories does not guarantee that automatically generated instructions preserve developers’ intended guidance. To investigate this challenge, we introduce AGIT-Instruct, a benchmark for evaluating automated agent instruction-file generation. We demonstrate its application through template-guided generation using four configurations and examine both structural coverage and content alignment. We also compare generation with and without template guidance to explore the template’s practical applicability.

### 6.1 AGIT-Instruct Benchmark

Existing software engineering benchmarks evaluate language models on tasks such as code generation and repository-level issue resolution [Sriram et al. (2026)](#bib.bib2); [Jimenez et al. (2024)](#bib.bib5). AGIT-Instruct complements these efforts by focusing on the generation of agent instruction files and their correspondence with developer-written guidance.

#### Generic instruction intents.

Agent instruction files often contain repository-specific paths, commands, and identifiers. To facilitate comparison across repositories, we use GPT-4o-mini to transform instruction sections into generic intents. For example, an instruction to execute a specific test command before committing is generalized into a requirement to run the project’s tests before committing. We apply this transformation to both developer-written references and generated instructions before automatic content evaluation. This reduces dependence on repository-specific wording, but may also abstract away operational details. Consequently, AGIT-Instruct evaluates alignment with generalized developer intent rather than directly verifying the executability or repository-specific correctness of generated instructions.

#### Dataset construction.

We construct AGIT-Instruct from the four instruction formats examined in our empirical study: AGENTS.md, CLAUDE.md, GitHub Copilot instructions, and Cursor rules. We retain files containing at least two instruction sections to support category-level evaluation. This initial filtering yields 2,853 files from 552 repositories, comprising 1,565 AGENTS.md, 819 CLAUDE.md, 447 Copilot instruction files, and 22 Cursor rule files. We map the instruction sections to the 16-category taxonomy used in our empirical analysis and apply generic-intent filtering to prepare the benchmark. To avoid potential data leakage, we partition the data at the repository level, ensuring that instruction files from the same repository do not appear in different partitions. We construct the evaluation set using category-coverage criteria rather than simple random sampling. Specifically, we select 62 instruction files such that each of the 16 categories is represented by at least 25 developer-written reference instances. This selection ensures sufficient representation of less frequent categories and enables category-level evaluation. A category instance denotes the presence of a particular instruction category within a file, counted once per file.

Following filtering and repository-disjoint partitioning, the resulting benchmark contains 1,815 files from 522 repositories: 1,432 training files, 321 validation files, and 62 evaluation files. The evaluation partition contains 556 developer-written reference category instances. The training partition is used for retrieval and model adaptation, the validation partition for model development, and the evaluation partition for comparing generation configurations. Because the evaluation set was selected to ensure minimum representation of each category, its distribution may differ from that of naturally occurring instruction files. We therefore interpret the results as performance on a category-coverage-oriented benchmark rather than as an estimate of performance across the entire repository population.

#### Benchmark dimensions.

AGIT-Instruct supports two complementary evaluation dimensions. Structural coverage measures whether generated instructions represent the expected categories, while content alignment measures their correspondence with developer-written references. This separation is important because generating a category heading does not necessarily imply that the associated instructions are complete or correct.

### 6.2 Generation Approaches

We use the proposed template as explicit generation guidance. The template organizes 16 categories into ten Required, four Gap, and two Recommended categories. We evaluate four generation configurations on the same test set. All configurations receive the target instruction-file format, programming language, and repository popularity information, along with a short repository summary.

#### GPT-4o-mini zero-shot.

The model receives a category checklist derived from the template, including guidance on missing content, and generates instructions without retrieved examples. Here, zero-shot refers to the absence of examples rather than the absence of template guidance.

#### GPT-4o-mini RAG.

Following retrieval-augmented generation ([Lewis et al., 2020](#bib.bib7)), we augment the template-guided prompt with three examples retrieved from the repository-disjoint training partition. We use all-MiniLM-L6-v2 to encode retrieval inputs and rank candidates by cosine similarity. The encoder builds on Sentence-BERT ([Reimers and Gurevych, 2019](#bib.bib20)), and similar retrieval configurations have been used in prior code generation research ([Sriram et al., 2026](#bib.bib2); [Fingleton et al., 2026](#bib.bib3)).

#### CodeLlama-13B Base.

We evaluate CodeLlama-13B without task-specific fine-tuning ([Rozière et al., 2023](#bib.bib21)), using template-guided prompts and greedy decoding with a maximum of 1,536 output tokens.

#### CodeLlama-13B QLoRA.

We adapt CodeLlama-13B using parameter-efficient fine-tuning with QLoRA ([Hu et al., 2021](#bib.bib59); [Dettmers et al., 2023](#bib.bib17)). We use 4-bit NF4 quantization, LoRA rank 8, scaling factor 16, and dropout 0.05. Training uses AdamW with a learning rate of $10^{-4}$ for five epochs. Generation uses greedy decoding with a maximum of 1,536 output tokens.

These configurations illustrate different approaches to generating instruction content. Our objective is not to establish a comprehensive model ranking, but to demonstrate how the proposed template and AGIT-Instruct support systematic evaluation. Complete prompts, fine-tuning configurations, and implementation details are available in our replication package.

### 6.3 Evaluation

#### Structural coverage.

We measure the presence of each template category in generated instruction files. For a generated file $i$, let $C_{i}$ be its detected category set and $T$ be the template category set. We define:

|  | $$ \operatorname{Coverage}(i,T)=\frac{\|C_{i}\cap T\|}{\|T\|}. $$ |  | (6) | 

We average coverage across the evaluation files and report results for the complete template and each category tier. We additionally report per-category presence, defined as the fraction of the 62 generated files containing the corresponding category. Structural coverage measures category presence, not whether the generated content is consistent with the reference.

#### Content alignment.

We evaluate the generalized
instruction intents using ROUGE-1 F1 for lexical overlap ([Lin, 2004](#bib.bib63)) and cosine similarity using all-MiniLM-L6-v2
embeddings ([Reimers and Gurevych, 2019](#bib.bib20)). The use of this encoder for semantic evaluation is also supported by prior research on retrieval-augmented code review, which employs all-MiniLM-L6-v2 to compare natural-language technical explanations ([İçöz and Biricik, 2026](#bib.bib4)).

We report two evaluation settings. Full-file alignment compares the complete generated and reference intent files. Overlap-only alignment compares categories represented in both files.

#### Manual evaluation.

Automatic metrics cannot fully determine whether generated instructions preserve developer requirements. We therefore manually compare RAG-generated category instances against their corresponding developer-written references, targeting at least ten instances from each of the 16 instruction categories. We use four labels: *Match* when the reference intent is fully preserved; *Partial Match* when the main intent is captured but some requirements are omitted or weakened; *Wrong* when the generated guidance is incompatible with the reference; and *Missing* when the expected instruction content is absent.

### 6.4 Findings

#### Application of Template Guidance.

We first examine the practical application of the template by comparing generation with and without explicit category guidance on the AGIT evaluation set. Table [5](#S6.T5) presents the structural coverage across the three template tiers.

| Template tier | Without Template | With Template | 
|---|---|---|
| Required (10) | 0.168 | 0.737 | 
| Gap (4) | 0.080 | 0.977 | 
| Recommended (2) | 0.500 | 0.990 | 
| All categories (16) | 0.187 | 0.828 | 

The generated files exhibit substantially broader structural coverage with template guidance. Overall coverage increases from 18.7% to 82.8%, corresponding to an average of 3.00 and 13.25 represented categories per file, respectively. The Gap tier shows a particularly large difference, increasing from 8.0% to 97.7%. These findings suggest that explicit category guidance is associated with broader coverage of the information identified by our empirical template. However, this comparison is exploratory. Both conditions used GPT-4o-mini, the same
base prompt, and identical repository inputs.
The only difference was the inclusion of
explicit template guidance. Tables [5](#S6.T5)
and [6](#S6.T6)
report results from the same evaluation
set.

#### Structural Coverage Across Generation Configurations.

We next examine how consistently the four template-guided configurations represent the 16 categories. Table [6](#S6.T6) reports category presence across the common 62-file evaluation set.

| Category | Tier | ZS | RAG | CL Base | CL QLoRA | 
| Repository structure | Required | 0.55 | 0.55 | 0.45 | 0.16 | 
| Build / run / install | Required | 0.90 | 0.82 | 0.73 | 0.31 | 
| Test / CI commands | Required | 0.95 | 0.90 | 0.79 | 0.02 | 
| Code style / formatting | Required | 0.82 | 0.79 | 0.65 | 0.31 | 
| Architecture / design | Required | 0.77 | 0.68 | 0.55 | 0.45 | 
| Domain models | Required | 0.31 | 0.31 | 0.21 | 0.06 | 
| API / interface contracts | Required | 0.77 | 0.73 | 0.61 | 0.13 | 
| Do / Don’t rules | Required | 0.85 | 0.82 | 0.65 | 0.24 | 
| Tooling / agent configuration | Required | 0.84 | 0.71 | 0.71 | 0.29 | 
| Examples / snippets | Required | 0.61 | 0.61 | 0.45 | 0.05 | 
| Git / PR conventions | Gap | 0.95 | 0.90 | 0.84 | 0.03 | 
| Security / secrets | Gap | 0.98 | 0.97 | 0.74 | 0.13 | 
| Ownership / contacts | Gap | 1.00 | 0.97 | 0.73 | 0.02 | 
| Maintenance / when to update | Gap | 0.98 | 0.89 | 0.71 | 0.00 | 
| Project overview | Recommended | 1.00 | 0.97 | 0.79 | 0.37 | 
| Performance requirements | Recommended | 0.98 | 0.97 | 0.73 | 0.10 | 

Across the 16 categories, GPT-4o-mini zero-shot achieves the highest structural coverage (0.828), followed by RAG (0.786), CodeLlama Base (0.645), and CodeLlama QLoRA (0.166). Both GPT configurations represent most Gap and Recommended categories, although their Required-category coverage is lower.

Category-level results reveal additional variation. Domain models are represented in only 31% of files under both GPT configurations, whereas Test/CI commands appear in 95% of zero-shot and 90% of RAG outputs. Thus, explicit template guidance does not produce uniform category coverage. A particularly notable result concerns Ownership/contacts. This category is present in 100% of zero-shot and 97% of RAG outputs. This indicates that GPT-based generation can represent the ownership category structurally. However, category presence does not establish whether the generated instructions identify appropriate owners or provide actionable contact information.

CodeLlama QLoRA exhibits substantially lower coverage than the other configurations, particularly for the Gap tier (0.044). Maintenance/when to update is absent from its generated files, while Ownership/contacts appears in only 2%. These observations suggest that the adapted model does not consistently preserve the requested category structure in this experimental setting.

Overall, the results demonstrate that the benchmark can reveal category-specific generation behavior that would be hidden by aggregate similarity scores.

#### Content Alignment Results

|  | Full-file |  | Overlap-only |  | 
|---|---|---|---|---|
| Configuration | ROUGE 1-F1 | Cos. Sim. | ROUGE 1-F1 | Cos. Sim. | 
| GPT-4o-mini zero-shot | 0.423 | 0.681 | 0.386 | 0.710 | 
| GPT-4o-mini RAG | 0.459 | 0.683 | 0.433 | 0.708 | 
| CodeLlama-13B Base | 0.304 | 0.373 | 0.309 | 0.434 | 
| CodeLlama-13B QLoRA | 0.273 | 0.608 | 0.347 | 0.647 | 

Table [7](#S6.T7) reports the lexical and semantic alignment of generated instructions with developer-written references. GPT-4o-mini RAG achieves the highest full-file ROUGE-1 F1 (0.459), compared with 0.423 for zero-shot generation. Their cosine similarities are nearly identical (0.683 and 0.681). For CodeLlama-13B, QLoRA increases full-file cosine similarity from 0.373 to 0.608, although ROUGE-1 F1 decreases from 0.304 to 0.273. A similar difference is observed for overlap-only evaluation, where QLoRA achieves higher ROUGE-1 F1 (0.347 versus 0.309) and cosine similarity (0.647 versus 0.434).

These results show that different metrics capture different properties of generated content. Notably, the QLoRA configuration achieves higher semantic alignment than CodeLlama Base despite its substantially lower structural coverage. Thus, stronger alignment within generated content does not imply that a model represents the complete template. Conversely, the relatively high structural coverage of the GPT configurations does not establish that all developer requirements are preserved. We therefore complement the automatic evaluation with manual assessment of generated instruction intents.

#### Manual Evaluation Results.

We manually evaluated 278 RAG-generated category instances against their developer-written references, covering all 16 instruction categories. Among these instances, 54 (19.4%) fully preserve the reference intent, while 170 (61.2%) partially preserve it. Together, 224 instances (80.6%) capture at least some of the intended guidance. However, partial matches substantially outnumber complete matches, indicating that generated instructions frequently capture the general intent without preserving all developer-specified requirements. Another 54 instances (19.4%) are classified as Missing, while no Wrong instances are observed.

Our analysis reveals that partial matches commonly arise from omitted or generalized requirements. For example, generated project overviews may describe an application’s purpose while overlooking its technology stack, documentation, or individual components. Similarly, repository-structure instructions may capture the overall organization but omit specific navigation requirements. Such omissions can make generated instructions appear semantically aligned with their references despite providing incomplete guidance.

These findings highlight an important limitation of automatic content-alignment metrics: lexical or semantic similarity does not necessarily imply complete preservation of developer intent. Although most generated instances capture at least some reference information, only about one in five fully preserves the intended requirements. This suggests that ensuring the completeness of generated instructions remains an important challenge for automated instruction-file generation.

## 7 Discussion and Implications

Our study extends prior research on agent instruction files by examining their adoption, cross-format consistency, maintenance, and automated generation. We discuss four challenges emerging from these findings and their implications for developers and researchers.

### 7.1 Multiple Formats Require Coordinated Maintenance

Prior studies have characterized the content of agent instruction files and the configuration mechanisms supported by different coding agents
 ([Chatlatanagulchai et al., 2026b](#bib.bib34); [Galster et al., 2026](#bib.bib6); [Jiang and Nam, 2026](#bib.bib36)).
Our findings extend this understanding by examining how different formats coexist within repositories. Among instruction-bearing repositories in the higher-popularity cohort, 42.2% maintain multiple formats. Although most same-category sections provide equivalent or complementary guidance (83.9%), 16.1% of the 386 examined pairs exhibit divergent guidance, with no directly contradictory pairs identified. Importantly, only 48.2% of the pairs share the same repository-wide or directory scope. Thus, observed divergence may reflect legitimate component-specific requirements rather than inconsistent instructions. The maintenance challenge is therefore not simply to eliminate differences across formats, but to ensure that instructions applying to the same development context remain coordinated and that complementary guidance is preserved.

Challenge and implication. The main concern is not simply the existence of multiple files, but keeping their shared guidance consistent as repositories evolve. This concern is reinforced by our maintenance analysis, which finds that 40.4% of files have only one recorded modification event. Developers should therefore review related instructions across formats when changing build commands, testing procedures, or development conventions. Tool builders could support this process through category-aware comparisons that distinguish equivalent, complementary, and divergent guidance rather than treating textual differences as inconsistencies.

### 7.2 Common Categories Do Not Capture All Information Needs

Chatlatanagulchai et al. ([Chatlatanagulchai et al., 2026b](#bib.bib34)) provided a taxonomy for understanding the information contained in agent instruction files. Ardic et al. ([Ardic et al., 2026](#bib.bib26)) further highlighted variation in the quality and completeness of testing guidance. Our findings complement these studies by showing that category prevalence alone provides an incomplete basis for constructing instruction templates.

In particular, Security/secrets, Ownership/contacts, Maintenance/when to update, and Git/PR conventions have relatively low prevalence but high category addition ratios. This observation motivates our 16-category template, which combines prevalence with category-level maintenance activity.

Challenge and implication. Developers may overlook less frequently documented information when relying only on existing examples or commonly occurring categories. Our template addresses this challenge by making these categories explicit during authoring and review. However, the Required, Gap, and Recommended tiers represent empirical selection criteria rather than universal importance. Developers should adapt the template to their repository and verify that the included instructions are applicable, actionable, and up to date.

### 7.3 Structural Coverage Does Not Guarantee Instruction Quality

Recent research has examined how repository context and instruction files influence coding-agent behavior  ([Mohsenimofidi et al., 2026](#bib.bib57); [Lulla et al., 2026](#bib.bib37); [Gloaguen et al., 2026](#bib.bib38)). Our generation experiments examine a complementary question: whether language models can produce instructions that cover the expected categories and preserve developer-written guidance.

In our exploratory comparison, template-guided generation achieves 82.8% structural coverage, compared with 18.7% without guidance. On the AGIT-Instruct evaluation set, GPT-4o-mini zero-shot achieves higher structural coverage than RAG (82.8% versus 78.6%), whereas RAG achieves higher full-file ROUGE-1 F1 (0.459 versus 0.423). CodeLlama QLoRA further illustrates this distinction: despite improving embedding similarity over CodeLlama Base (0.608 versus 0.373), its structural coverage is substantially lower (16.6% versus 64.5%).

Challenge and implication. Generating the expected categories and preserving their intended content are separate challenges. A model may generate structurally complete instructions with incomplete guidance, or produce semantically similar content while omitting important categories. Therefore, automated instruction generation should not be evaluated using a single aggregate similarity metric. AGIT-Instruct supports complementary evaluation of category coverage and content alignment, allowing researchers to identify both omissions and weaknesses in generated guidance.

### 7.4 Partial Intent Preservation Remains a Generation Challenge

Our manual assessment provides further evidence of the limitations of automatic generation. Among 278 reviewed RAG-generated category instances, 19.4% fully preserve the reference intent, 61.2% partially preserve it, and 19.4% are missing. These results cover 16 instruction categories of the proposed template. The predominance of partial matches suggests that generated instructions can capture the general purpose of developer-written guidance while omitting specific requirements. This is particularly important for instruction files, where conditions, commands, and restrictions may determine how an agent performs a task.

Challenge and implication. Fluent and semantically similar instructions are not necessarily complete. Developers should therefore treat automatically generated instruction files as drafts requiring verification, particularly for repository-specific constraints. For researchers, these findings motivate generation approaches that retrieve relevant repository evidence, check individual requirements, and revise incomplete instructions. Future work should also investigate whether improvements in instruction completeness translate into better coding-agent behavior, which our current evaluation does not measure.

Overall, our findings suggest that effective agent instruction files require more than a common structure. Their guidance must remain consistent across formats, evolve with repository changes, and preserve the requirements developers intend coding agents to follow. The proposed template provides an evidence-based authoring structure, while AGIT-Instruct enables systematic evaluation of the remaining generation challenges.

## 8 Related Work

Research related to our study spans three areas: empirical studies of agent instruction files, the effectiveness of repository-level context for coding agents, and automated generation of software engineering artifacts.

### 8.1 Empirical Studies of Agent Instruction Files

Recent studies have investigated how developers
provide persistent repository guidance to AI
coding agents.
Chatlatanagulchai et al. ([Chatlatanagulchai et al., 2025](#bib.bib35)) examined Claude Code manifests and characterized the information developers provide to agents. Their subsequent study analyzed 2,303 instruction files and developed a taxonomy of 16 content categories ([Chatlatanagulchai et al., 2026b](#bib.bib34)). They found that developers frequently document functional information, including testing, implementation details, and architecture, while non-functional requirements such as security and performance receive less attention. Other studies have examined individual formats and configuration mechanisms.
Jiang and Nam ([Jiang and Nam, 2026](#bib.bib36)) investigated Cursor rules and identified recurring themes related to coding conventions, development guidelines, project information, agent directives, and examples. Two follow-up studies confirm and extend these findings: Liang et al. ([Cai et al., 2026](#bib.bib22)) present a taxonomy and evolution analysis of rules across AI IDEs, and Sun et al. ([Sun et al., 2026](#bib.bib30)) examine cursorrules files in open-source GitHub projects. Galster et al. ([Galster et al., 2026](#bib.bib6)) examined configuration mechanisms across five agentic coding tools, highlighting the widespread use of context files alongside other mechanisms such as skills and subagents.

Recent research has also considered instruction quality and maintenance. Ardic et al. ([Ardic et al., 2026](#bib.bib26)) investigated testing guidance in agent instruction files and identified variation in the completeness of documented testing practices. Santos et al. ([dos Santos et al., 2026](#bib.bib27)) identified configuration smells in AGENTS.md files, documenting common structural mistakes in how developers configure coding agents. Kapner et al. ([Kapner et al., 2026](#bib.bib31)) examined supply-chain defects in AI coding agent configurations, identifying security risks introduced through instruction files. McMillan ([McMillan, 2026](#bib.bib39)) investigated how four file-structure variables affect instruction adherence in coding agent configuration files. Voria et al. ([Voria et al., 2026](#bib.bib25)) studied the evolution of agent instructions, contributing to the understanding of these files as maintained software artifacts. The Evolution Context Gap study ([Chondamrongkul et al., 2026](#bib.bib8)) examined missing software evolution information in agent manifests. Related work on agent plans ([Abubakar et al., 2026](#bib.bib9)) investigated task-oriented planning artifacts and the development guidance they provide. Chatlatanagulchai et al. ([Chatlatanagulchai et al., 2026a](#bib.bib40)) examined the maintenance and co-evolution of agent plugins in Claude Code plugin marketplaces, providing further evidence that agent configuration artifacts require active maintenance.

These studies establish an important foundation for understanding the content, configuration, and evolution of agent instruction files. Our study extends this research by examining four formats within the same repositories and investigating whether corresponding sections provide consistent guidance. Rather than relying exclusively on content prevalence, we combine category prevalence with category addition ratio (CAR) to derive an evidence-based instruction template. We also examine how this template can support automated instruction generation and evaluation.

### 8.2 Effectiveness of Agent Instructions and Repository Context

A growing body of research investigates the broader landscape of agentic software engineering and whether repository-level instructions improve the performance of AI coding agents. Hassan et al. ([Hassan et al., 2026](#bib.bib41)) provide a research roadmap for agentic software engineering, identifying instruction quality as a foundational concern. Watanabe et al. ([Watanabe et al., 2026](#bib.bib42)) studied agentic coding pull requests on GitHub and characterized how AI agents contribute to open-source repositories.
Several studies examine agentic pull requests from complementary
angles ([Khelifi et al., 2026](#bib.bib18); [Yoshioka et al., 2026](#bib.bib28); [Siddiq et al., 2026](#bib.bib32); [Haque et al., 2026](#bib.bib29); [Mazloomzadeh et al., 2026](#bib.bib45)), documenting patterns in developer interventions, security implications, and code quality outcomes. He et al. ([He et al., 2026](#bib.bib44)) find that Cursor AI increases short-term velocity at the cost of long-term code complexity. Horikawa et al. ([Horikawa et al., 2025](#bib.bib19)) study AI coding agents in refactoring tasks. Benchmark suites such as SWE-bench ([Jimenez et al., 2024](#bib.bib5)) provide standardized evaluations of agent capability on real-world GitHub issues.

Lulla et al. ([Lulla et al., 2026](#bib.bib37)) examined the effects of instruction files on agent performance and resource consumption. Gloaguen et al. ([Gloaguen et al., 2026](#bib.bib38)) evaluated developer-written and automatically generated AGENTS.md files on repository-level coding tasks. Their findings suggest that providing additional instructions does not consistently improve task success and may increase inference cost.

Related research has examined repository context and context engineering for agentic software development ([Mohsenimofidi et al., 2026](#bib.bib57)). These studies highlight the importance of selecting relevant context rather than simply increasing the amount of information supplied to an agent.

Tafreshipour et al. ([Tafreshipour et al., 2025](#bib.bib54)) characterize how prompts in software repositories evolve over time, showing that developer-written guidance is actively maintained and revised. Studies of documentation pull requests in the agentic era show that documentation artifacts are increasingly co-produced by agents and humans ([Yamasaki et al., 2026](#bib.bib46); [Mazloomzadeh et al., 2026](#bib.bib45)).

Collectively, these findings suggest that instruction-file quality cannot be determined solely by the presence or quantity of guidance. A file may contain relevant categories without providing complete, accurate, or useful instructions. Similarly, generated guidance may appear plausible without preserving the requirements developers intended. Our study examines a complementary aspect of instruction quality. Rather than directly measuring coding-agent task success, we investigate whether automatically generated instruction files represent expected categories and preserve developer-written intents. Through AGIT-Instruct, we evaluate structural coverage, lexical similarity, semantic alignment, and manually assessed intent preservation. These dimensions characterize the generated artifact itself and provide a foundation for future studies connecting instruction quality with downstream agent performance.

### 8.3 Automated Generation of Software Engineering Artifacts

Large language models have increasingly been applied to generating
software artifacts beyond source code, including repository
documentation ([Chakrabarty and Pal, 2025](#bib.bib10); [Wijaya et al., 2025](#bib.bib11)),
bug reports and issue-related
artifacts ([Acharya and Ginde, 2025](#bib.bib12); [Choi and Yang, 2025](#bib.bib13); [Nikeghbal et al., 2024](#bib.bib47)), build
configurations ([Lyu et al., 2026](#bib.bib15); [Hu et al., 2025](#bib.bib16)), and development
workflows ([Ghaleb and Rathnayake, 2025](#bib.bib14); [Shanto et al., 2026b](#bib.bib51); [Shanto et al., 2026a](#bib.bib50)). These tasks are relevant to agent instruction generation because they require transforming repository information or developer requirements into structured, actionable artifacts.

For repository documentation, Chakrabarty and
Pal ([Chakrabarty and Pal, 2025](#bib.bib10)) introduced
ReadmeReady, an LLM-based approach for generating
customizable README documentation.
Wijaya et al. ([Wijaya et al., 2025](#bib.bib11)) proposed ReadMe.LLM to provide LLM-oriented documentation for specialized software libraries. Other research has investigated extracting installation procedures from README files ([Gao et al., 2025](#bib.bib1)), highlighting the challenges of identifying complete development instructions from repository documentation. Empirical studies show that README content and quality affect repository adoption ([Venigalla and Chimalakonda, 2022](#bib.bib53)), motivating structured generation approaches. Nikeghbal et al. ([Nikeghbal et al., 2024](#bib.bib47)) introduced GIRT-Model for automated generation of issue report templates, demonstrating that template-guided generation improves structural coverage in software artifacts.

Researchers have also explored the generation and structuring of software maintenance artifacts. Acharya and Ginde ([Acharya and Ginde, 2025](#bib.bib12)) investigated transforming unstructured bug reports into structured reports using LLMs and predefined templates. Choi and Yang ([Choi and Yang, 2025](#bib.bib13)) proposed AgentReport, a multi-agent approach for generating reproducible bug reports.

Automated generation has also been investigated for configuration and workflow artifacts. Ghaleb and Rathnayake ([Ghaleb and Rathnayake, 2025](#bib.bib14)) studied the generation of GitHub Actions workflows from natural-language descriptions, identifying challenges involving missing steps and incorrect interpretations. Lyu et al. ([Lyu et al., 2026](#bib.bib15)) proposed DRAFT, an iterative approach for generating and repairing Dockerfiles using execution feedback. Hu et al. ([Hu et al., 2025](#bib.bib16)) introduced Repo2Run for automating repository environment configuration and generating executable Dockerfiles.

These studies illustrate the importance of evaluating generated software artifacts beyond textual fluency. However, agent instruction files differ from executable configuration artifacts: they contain natural-language requirements, conventions, and behavioral constraints that may not have a direct execution-based correctness criterion.

The models and techniques used in AGIT-Instruct build on established work in language model development and fine-tuning. Roziere et al. ([Rozière et al., 2023](#bib.bib21)) introduced Code Llama, an open foundation model for code. Parameter-efficient fine-tuning techniques including LoRA ([Hu et al., 2021](#bib.bib59)), AdaLoRA ([Zhang et al., 2023](#bib.bib60)), and QLoRA ([Dettmers et al., 2023](#bib.bib17)) enable adaptation of large models to specialized tasks at reduced cost.

Retrieval-augmented generation ([Lewis et al., 2020](#bib.bib7)) provides an alternative approach that grounds generation in retrieved repository content. For embedding-based evaluation, we use Sentence-BERT ([Reimers and Gurevych, 2019](#bib.bib20)) to compute cosine similarity between generated and reference instruction sections. Encoder-decoder architectures such as T5 ([Raffel et al., 2020](#bib.bib61)) and CodeT5 ([Wang et al., 2021](#bib.bib62)) represent the class of pretrained models relevant to our generation setup.

Build file maintenance studies ([McIntosh et al., 2011](#bib.bib48); [Mcintosh et al., 2015](#bib.bib49)) and change complexity analysis ([Hassan, 2009](#bib.bib58)) inform our maintenance metrics and our interpretation of category-level edit patterns across the four
formats.

Unlike prior work focused on generating individual documentation, reporting, or configuration artifacts, our study introduces AGIT-Instruct to evaluate the generation of persistent agent instructions. By combining category-level structural coverage with reference-based content alignment and manual assessment, we investigate whether generated instructions preserve the information developers intend to communicate to coding agents.

## 9 Threats to Validity

Construct Validity. Construct validity concerns whether the metrics and classifications accurately represent the concepts being studied. Classifying instruction content into predefined categories may introduce subjective judgments. To mitigate this threat, two authors independently coded 400 instruction files, achieved a Cohen’s kappa of 0.80, and resolved disagreements before one author coded the remaining files. Similarly, differences between instructions may reflect their intended scope rather than actual inconsistencies. We therefore examined the applicability scope of section pairs and distinguished equivalent, complementary, and divergent guidance. For generation evaluation, structural coverage and textual similarity may not fully capture instruction correctness. In particular, converting instructions into generic intents may remove repository-specific commands and constraints. To address this, we complemented automated metrics with a manual assessment of intent preservation. Nevertheless, these measures do not establish whether generated instructions are operationally correct.

Internal Validity. Internal validity concerns whether other factors may influence the observed results. In our template evaluation, differences in models, prompts, or repository inputs could affect the measured improvement. To mitigate this threat, we used the same model, base prompt, and repository inputs in both conditions, varying only the inclusion of template guidance. However, variations in LLM outputs may still influence the results. In our empirical analysis, differences between instruction formats may also reflect repository characteristics and development practices. We therefore examined cross-format guidance within the same repositories and avoided making causal claims about the observed differences.

External Validity. External validity concerns whether our findings generalize beyond the studied repositories, instruction formats, and models. Our study examines 3,387 instruction files from 1,000 GitHub repositories across four instruction formats and two popularity cohorts. However, the findings may not generalize to private repositories, other formats, or repositories outside our dataset. For generation, we selected 62 evaluation files to ensure that each of the 16 categories had at least 25 reference instances. We also separated repositories across training, validation, and evaluation to reduce data overlap. Nevertheless, this category-based selection may not reflect the natural distribution of instruction files, and generation performance may differ across other models and repository contexts.

Conclusion Validity. Conclusion validity concerns whether the collected evidence supports our findings. Our cross-format consistency analysis relies on a sample of section pairs rather than all possible pairs. To reduce selection bias, we randomly selected 386 pairs from eligible same-category sections across different instruction formats within the same repositories, using a conventional sample-size target of 95% confidence and a 5% margin of error. Two authors independently evaluated these pairs, achieving a Cohen’s kappa of 0.85. However, multiple pairs may originate from the same repository, which may affect the independence of observations. Our maintenance analysis also relies on recorded repository history, which cannot fully reveal developers’ reasons for modifying instructions. We therefore interpret modification frequency, category addition ratios, and update associations as observed maintenance patterns rather than evidence of developer intent or instruction quality. Finally, although we evaluate generated instructions using structural coverage, content similarity, and manual assessment, we do not measure their impact on downstream coding-agent performance.

## 10 Conclusion

In this study, we investigated the adoption, content, cross-format consistency, and maintenance of AI agent instruction files by analyzing 3,387 files from 1,000 GitHub repositories across four formats. Our findings show that instruction files are more prevalent in popular repositories and that multiple formats frequently coexist, introducing challenges in maintaining consistent guidance. Among 386 manually examined section pairs, 16.1% contained divergent information, while 40.4% of files in our maintenance subset had only one recorded modification event. Based on content prevalence and category addition ratio, we proposed an evidence-based template comprising ten Required, four Gap, and two Recommended categories. We further introduced AGIT-Instruct to evaluate automated instruction generation using structural coverage and content alignment. Our evaluation of four generation configurations on 62 instruction files showed that GPT-4o-mini zero-shot achieved the highest category coverage (82.8%), whereas RAG achieved the highest full-file ROUGE-1 F1 (0.459). A manual evaluation of 278 generated category instances further reveals that 61.2% only partially preserve developer intent, highlighting the need to assess instruction completeness beyond structural coverage and automatic similarity metrics. Overall, our findings provide empirical guidance for organizing, maintaining, and generating agent instruction files. Future research should investigate methods for preserving repository-specific requirements, detecting outdated or inconsistent instructions, and evaluating how instruction quality affects downstream coding-agent performance.

## 11 Declarations

### 11.1 Funding

The authors received no specific funding for this research.

### 11.2 Ethical Approval

Not applicable.

### 11.3 Informed Consent

Not applicable.

### 11.4 Author Contributions

Mehedi Hasan Shanto: Conceptualization, Methodology, Software, Formal Analysis, Investigation, Visualization, and Writing – Original Draft. Md. Anaytul Islam: Methodology, Data Curation, Investigation, Validation, and Writing – Review & Editing. Muhammad Asaduzzaman: Conceptualization, Methodology, Supervision, and Writing – Review & Editing. Alioune Ngom: Supervision and Writing – Review & Editing. All authors reviewed and approved the final manuscript.

### 11.5 Data Availability Statement

The datasets, analysis scripts, and replication
materials supporting this study are publicly available at at [https://github.com/mehedisresearch/AGIT-Template](https://github.com/mehedisresearch/AGIT-Template).

### 11.6 Conflict of Interest

The authors declare that they have no conflict of interests.

## References

- \[1\]
 (2026)
An exploratory study of agent plans for agentic AI coding tools in open-source software.
Leibniz International Proceedings in Informatics (LIPIcs), Vol. 394, pp. 54:1–54:14.
External Links: [Document](https://dx.doi.org/10.4230/LIPIcs.ESEM.2026.54) Cited by: [§8.1](#S8.SS1.p2.1).
- \[2\]
 (2025)
Can we enhance bug report quality using llms?: an empirical study of llm-based bug report generation.
In Proceedings of the 29th International Conference on Evaluation and Assessment in Software Engineering,
EASE ’25, pp. 994–1003.
External Links: ISBN 9798400713859,
[Link](https://doi.org/10.1145/3756681.3756995), [Document](https://dx.doi.org/10.1145/3756681.3756995) Cited by: [§8.3](#S8.SS3.p1.1), [§8.3](#S8.SS3.p3.1).
- \[3\]
 (2026)
Uncovering AGENTS.md: what testing guidance open source projects provide to coding agents.
In Proceedings of the 26th IEEE International
Working Conference on Source Code Analysis
and Manipulation (SCAM 2026),
Cited by: [§1](#S1.p4.1), [§7.2](#S7.SS2.p1.1), [§8.1](#S8.SS1.p2.1).
- \[4\]
 (2016)
Understanding the factors that impact the popularity of github repositories.
In 2016 IEEE International Conference on Software Maintenance and Evolution (ICSME),
Vol. , pp. 334–344.
External Links: [Document](https://dx.doi.org/10.1109/ICSME.2016.31) Cited by: [§3](#S3.SS0.SSS0.Px1.p1.1).
- \[5\]
 (2026)
Rule taxonomy and evolution in ai ides: a mining and survey study.
External Links: 2606.12231,
[Link](https://arxiv.org/abs/2606.12231) Cited by: [§8.1](#S8.SS1.p1.1).
- \[6\]
 (2025)
ReadmeReady: free and customizable code documentation with LLMs - a fine-tuning approach.
Journal of Open Source Software 10 (108), pp. 7489.
External Links: [Document](https://dx.doi.org/10.21105/joss.07489) Cited by: [§8.3](#S8.SS3.p1.1), [§8.3](#S8.SS3.p2.1).
- \[7\]
 (2026)
On the maintenance and co-evolution of agent plugins: an empirical study of claude code plugin marketplaces.
arXiv preprint arXiv:2608.28497.
External Links: [Link](https://arxiv.org/abs/2608.28497) Cited by: [§8.1](#S8.SS1.p2.1).
- \[8\]
 (2026)
Agent readmes: an empirical study of context files for agentic coding.
ACM Trans. Softw. Eng. Methodol..
External Links: ISSN 1049-331X,
[Link](https://doi.org/10.1145/3840295), [Document](https://dx.doi.org/10.1145/3840295) Cited by: [item](#S1.I1.i2.p1.1), [§1](#S1.p2.1), [§1](#S1.p4.1), [§3](#S3.SS0.SSS0.Px3.p1.1), [§4.2](#S4.SS2.SSS0.Px3.p2.1), [§5.1](#S5.SS1.p1.1), [§5](#S5.p2.1), [§7.1](#S7.SS1.p1.1), [§7.2](#S7.SS2.p1.1), [§8.1](#S8.SS1.p1.1).
- \[9\]
 (2025)
On the use of agentic coding manifests: an empirical study of claude code.
In Product-Focused Software Process Improvement: 26th International Conference, PROFES 2025, Salerno, Italy, December 1–3, 2025, Proceedings,
pp. 543–551.
External Links: ISBN 978-3-032-12088-5,
[Link](https://doi.org/10.1007/978-3-032-12089-2_40), [Document](https://dx.doi.org/10.1007/978-3-032-12089-2%5F40) Cited by: [§1](#S1.p2.1), [§1](#S1.p4.1), [§8.1](#S8.SS1.p1.1).
- \[10\]
 (2025)
AgentReport: a multi-agent LLM approach for automated and reproducible bug report generation.
Applied Sciences 15 (22), pp. 11931.
External Links: [Document](https://dx.doi.org/10.3390/app152211931) Cited by: [§8.3](#S8.SS3.p1.1), [§8.3](#S8.SS3.p3.1).
- \[11\]
 (2026)
Evolution context gap: an empirical study of agent manifests.
In 2026 23rd International Joint Conference on Computer Science and Software Engineering (JCSSE),
Vol. , pp. 369–374.
External Links: [Document](https://dx.doi.org/10.1109/JCSSE68839.2026.11597070) Cited by: [§8.1](#S8.SS1.p2.1).
- \[12\]
 (1993)
Dominance statistics: ordinal analyses to answer ordinal questions.
Psychological Bulletin 114 (3), pp. 494–509.
External Links: [Document](https://dx.doi.org/10.1037/0033-2909.114.3.494) Cited by: [§3](#S3.SS0.SSS0.Px4.p1.1), [§4.3](#S4.SS3.SSS0.Px2.p3.1).
- \[13\]
 (1977)
Sampling techniques.
3rd edition,  John Wiley & Sons, New York.
Cited by: [§4.2](#S4.SS2.SSS0.Px2.p4.1).
- \[14\]
 (1960)
A coefficient of agreement for nominal scales.
Educational and Psychological Measurement 20 (1), pp. 37–46.
External Links: [Document](https://dx.doi.org/10.1177/001316446002000104) Cited by: [§3](#S3.SS0.SSS0.Px3.p1.1), [§4.2](#S4.SS2.SSS0.Px2.p4.1).
- \[15\]
 (2023)
QLORA: efficient finetuning of quantized llms.
In Proceedings of the 37th International Conference on Neural Information Processing Systems,
NIPS ’23.
Cited by: [§6.2](#S6.SS2.SSS0.Px4.p1.1), [§8.3](#S8.SS3.p6.1).
- \[16\]
 (2026)
Configuration smells in AGENTS.md files: common mistakes in configuring coding agents.
arXiv preprint arXiv:2606.15828.
External Links: [Link](https://arxiv.org/abs/2606.15828) Cited by: [§8.1](#S8.SS1.p2.1).
- \[17\]
 (2026)
Enhancing large language models with retrieval augmented generation for software testing and inspection automation.
ArXiv abs/2604.15270.
External Links: [Link](https://api.semanticscholar.org/CorpusID:287510071) Cited by: [§6.2](#S6.SS2.SSS0.Px2.p1.1).
- \[18\]
 (2026)
Configuring agentic ai coding tools: an exploratory study.
In Proceedings of the 3rd ACM International Conference on AI-Powered Software,
AIware ’26, pp. 11–20.
External Links: ISBN 9798400726019,
[Link](https://doi.org/10.1145/3805760.3814887), [Document](https://dx.doi.org/10.1145/3805760.3814887) Cited by: [§1](#S1.p2.1), [§1](#S1.p3.1), [§1](#S1.p4.1), [§4.1](#S4.SS1.SSS0.Px3.p2.1), [§5](#S5.p2.1), [§7.1](#S7.SS1.p1.1), [§8.1](#S8.SS1.p1.1).
- \[19\]
 (2025)
Adapting installation instructions in rapidly evolving software ecosystems.
IEEE Trans. Softw. Eng. 51 (4), pp. 1334–1357.
External Links: ISSN 0098-5589,
[Link](https://doi.org/10.1109/TSE.2025.3552614), [Document](https://dx.doi.org/10.1109/TSE.2025.3552614) Cited by: [§8.3](#S8.SS3.p2.1).
- \[20\]
 (2025)
The introduction of readme and contributing files in open source software development.
In 2025 IEEE/ACM 18th International Conference on Cooperative and Human Aspects of Software Engineering (CHASE),
Vol. , pp. 191–202.
External Links: [Document](https://dx.doi.org/10.1109/CHASE66643.2025.00030) Cited by: [§4.3](#S4.SS3.SSS0.Px2.p3.1).
- \[21\]
 (2025)
Can llms write ci? a study on automatic generation of github actions configurations.
External Links: 2507.17165,
[Link](https://arxiv.org/abs/2507.17165) Cited by: [§8.3](#S8.SS3.p1.1), [§8.3](#S8.SS3.p4.1).
- \[22\]
 (2026)
Evaluating agents.md: are repository-level context files helpful for coding agents?.
External Links: 2602.11988,
[Link](https://arxiv.org/abs/2602.11988) Cited by: [§1](#S1.p5.1), [§5.2](#S5.SS2.SSS0.Px3.p2.1), [§5](#S5.p2.1), [§7.3](#S7.SS3.p1.1), [§8.2](#S8.SS2.p2.1).
- \[23\]
 (2026)
An empirical study of tests in agentic pull requests.
In Proceedings of the 23rd International Conference on Mining Software Repositories,
pp. 929–933.
External Links: ISBN 9798400724749,
[Link](https://doi.org/10.1145/3793302.3793604) Cited by: [§8.2](#S8.SS2.p1.1).
- \[24\]
 (2026)
Agentic software engineering: a roadmap to software engineering 3.0.
In Proceedings of the 2026 IEEE/ACM 48th International Conference on Software Engineering,
ICSE-Companion ’26, pp. 22–23.
External Links: ISBN 9798400722967,
[Link](https://doi.org/10.1145/3774748.3776601), [Document](https://dx.doi.org/10.1145/3774748.3776601) Cited by: [§1](#S1.p1.1), [§8.2](#S8.SS2.p1.1).
- \[25\]
 (2009)
Predicting faults using the complexity of code changes.
In Proceedings of the 31st International Conference on Software Engineering,
ICSE ’09, pp. 78–88.
External Links: ISBN 9781424434534,
[Link](https://doi.org/10.1109/ICSE.2009.5070510), [Document](https://dx.doi.org/10.1109/ICSE.2009.5070510) Cited by: [§8.3](#S8.SS3.p8.1).
- \[26\]
 (2026)
Speed at the cost of quality: how cursor ai increases short-term velocity and long-term complexity in open-source projects.
In Proceedings of the 23rd International Conference on Mining Software Repositories,
pp. 181–193.
External Links: ISBN 9798400724749,
[Link](https://doi.org/10.1145/3793302.3793349) Cited by: [§8.2](#S8.SS2.p1.1).
- \[27\]
 (2025)
Agentic refactoring: an empirical study of ai coding agents.
External Links: 2511.04824,
[Link](https://arxiv.org/abs/2511.04824) Cited by: [§8.2](#S8.SS2.p1.1).
- \[28\]
 (2021)
LoRA: low-rank adaptation of large language models.
External Links: 2106.09685,
[Link](https://arxiv.org/abs/2106.09685) Cited by: [§6.2](#S6.SS2.SSS0.Px4.p1.1), [§8.3](#S8.SS3.p6.1).
- \[29\]
 (2025)
Repo2Run: automated building executable environment for code repository at scale.
External Links: 2502.13681,
[Link](https://arxiv.org/abs/2502.13681) Cited by: [§8.3](#S8.SS3.p1.1), [§8.3](#S8.SS3.p4.1).
- \[30\]
 (2026)
Back to the basics: rethinking issue-commit linking with llm-assisted retrieval.
In Proceedings of the 2026 IEEE/ACM 48th International Conference on Software Engineering,
ICSE ’26, pp. 2161–2173.
External Links: ISBN 9798400720253,
[Link](https://doi.org/10.1145/3744916.3764530), [Document](https://dx.doi.org/10.1145/3744916.3764530) Cited by: [§4.2](#S4.SS2.SSS0.Px2.p4.1).
- \[31\]
 (2026)
Context-aware code review automation: a retrieval-augmented approach.
Applied Sciences 16 (4).
External Links: [Link](https://www.mdpi.com/2076-3417/16/4/1875),
ISSN 2076-3417, [Document](https://dx.doi.org/10.3390/app16041875) Cited by: [§6.3](#S6.SS3.SSS0.Px2.p1.1).
- \[32\]
 (2026)
Beyond the prompt: an empirical study of cursor rules.
In Proceedings of the 23rd International Conference on Mining Software Repositories,
pp. 397–409.
External Links: ISBN 9798400724749,
[Link](https://doi.org/10.1145/3793302.3793367) Cited by: [§1](#S1.p2.1), [§1](#S1.p4.1), [§4.2](#S4.SS2.SSS0.Px3.p1.1), [§7.1](#S7.SS1.p1.1), [§8.1](#S8.SS1.p1.1).
- \[33\]
 (2024)
SWE-bench: can language models resolve real-world github issues?.
In The Twelfth International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=VTF8yNQM66) Cited by: [§6.1](#S6.SS1.p1.1), [§8.2](#S8.SS2.p1.1).
- \[34\]
 (2026)
Scanning the harness: an empirical study of supply-chain defects in AI coding-agent configurations.
arXiv preprint arXiv:2609.07360.
External Links: [Link](https://arxiv.org/abs/2609.07360) Cited by: [§8.1](#S8.SS1.p2.1).
- \[35\]
 (2026)
Behind agentic pull requests: an empirical study on developer interventions in ai agent-authored pull requests.
In Proceedings of the 23rd International Conference on Mining Software Repositories,
MSR ’26, pp. 842–846.
External Links: ISBN 9798400724749,
[Link](https://doi.org/10.1145/3793302.3793586), [Document](https://dx.doi.org/10.1145/3793302.3793586) Cited by: [§8.2](#S8.SS2.p1.1).
- \[36\]
 (2008)
Kruskal-wallis test.
In The Concise Encyclopedia of Statistics,
pp. 288–290.
External Links: ISBN 978-0-387-32833-1,
[Document](https://dx.doi.org/10.1007/978-0-387-32833-1%5F216), [Link](https://doi.org/10.1007/978-0-387-32833-1_216) Cited by: [§3](#S3.SS0.SSS0.Px4.p1.1), [§4.3](#S4.SS3.SSS0.Px2.p3.1).
- \[37\]
 (2020)
Retrieval-augmented generation for knowledge-intensive nlp tasks.
In Proceedings of the 34th International Conference on Neural Information Processing Systems,
NIPS ’20.
External Links: ISBN 9781713829546
Cited by: [§6.2](#S6.SS2.SSS0.Px2.p1.1), [§8.3](#S8.SS3.p7.1).
- \[38\]
 (2026)
AIDev: studying ai coding agents on github.
In Proceedings of the 23rd International Conference on Mining Software Repositories,
MSR ’26, pp. 1029–1033.
External Links: ISBN 9798400724749,
[Link](https://doi.org/10.1145/3793302.3797249), [Document](https://dx.doi.org/10.1145/3793302.3797249) Cited by: [§1](#S1.p1.1), [§1](#S1.p6.1), [§3](#S3.SS0.SSS0.Px1.p1.1), [§3](#S3.SS0.SSS0.Px2.p1.1), [§3](#S3.p1.1), [§4.3](#S4.SS3.SSS0.Px2.p1.1).
- \[39\]
 (2004)
ROUGE: a package for automatic evaluation of summaries.
In Text Summarization Branches Out,
pp. 74–81.
External Links: [Link](https://aclanthology.org/W04-1013/) Cited by: [§6.3](#S6.SS3.SSS0.Px2.p1.1).
- \[40\]
 (2026)
On the impact of AGENTS.md files on the efficiency of AI coding agents.
In JAWs ’26: Journal Ahead Workshop,
Cited by: [§1](#S1.p5.1), [§7.3](#S7.SS3.p1.1), [§8.2](#S8.SS2.p2.1).
- \[41\]
 (2026)
Automatic dockerfile generation with large language models.
In Proceedings of the 2026 IEEE/ACM 48th International Conference on Software Engineering,
ICSE ’26, pp. 105–117.
External Links: ISBN 9798400720253,
[Link](https://doi.org/10.1145/3744916.3773162), [Document](https://dx.doi.org/10.1145/3744916.3773162) Cited by: [§8.3](#S8.SS3.p1.1), [§8.3](#S8.SS3.p4.1).
- \[42\]
 (2026)
How do ai coding agents contribute to software development? an empirical study of agentic pull requests.
arXiv preprint arXiv:2607.21832.
Cited by: [§8.2](#S8.SS2.p1.1), [§8.2](#S8.SS2.p4.1).
- \[43\]
 (2011)
An empirical study of build maintenance effort.
In Proceedings of the 33rd International Conference on Software Engineering,
ICSE ’11, pp. 141–150.
External Links: ISBN 9781450304450,
[Link](https://doi.org/10.1145/1985793.1985813), [Document](https://dx.doi.org/10.1145/1985793.1985813) Cited by: [§4.3](#S4.SS3.SSS0.Px2.p3.1), [§8.3](#S8.SS3.p8.1).
- \[44\]
 (2015)
A large-scale empirical study of the relationship between build technology and build maintenance.
Empirical Softw. Engg. 20 (6), pp. 1587–1633.
External Links: ISSN 1382-3256,
[Link](https://doi.org/10.1007/s10664-014-9324-x), [Document](https://dx.doi.org/10.1007/s10664-014-9324-x) Cited by: [§8.3](#S8.SS3.p8.1).
- \[45\]
 (2026)
Instruction adherence in coding agent configuration files: a factorial study of four file-structure variables.
External Links: 2605.10039,
[Link](https://arxiv.org/abs/2605.10039) Cited by: [§8.1](#S8.SS1.p2.1).
- \[46\]
 (2026)
Context engineering for ai agents in open-source software.
In Proceedings of the 23rd International Conference on Mining Software Repositories,
pp. 194–198.
External Links: ISBN 9798400724749,
[Link](https://doi.org/10.1145/3793302.3793350) Cited by: [§1](#S1.p1.1), [§1](#S1.p5.1), [§7.3](#S7.SS3.p1.1), [§8.2](#S8.SS2.p3.1).
- \[47\]
 (2024)
GIRT-model: automated generation of issue report templates.
In Proceedings of the 21st International Conference on Mining Software Repositories,
MSR ’24, pp. 407–418.
External Links: ISBN 9798400705878,
[Link](https://doi.org/10.1145/3643991.3644906), [Document](https://dx.doi.org/10.1145/3643991.3644906) Cited by: [§8.3](#S8.SS3.p1.1), [§8.3](#S8.SS3.p2.1).
- \[48\]
 (2019)
Categorizing the content of github readme files.
Empirical Softw. Engg. 24 (3), pp. 1296–1327.
External Links: ISSN 1382-3256,
[Link](https://doi.org/10.1007/s10664-018-9660-3), [Document](https://dx.doi.org/10.1007/s10664-018-9660-3) Cited by: [§5](#S5.p2.1).
- \[49\]
 (2020)
Exploring the limits of transfer learning with a unified text-to-text transformer.
J. Mach. Learn. Res. 21 (1).
External Links: ISSN 1532-4435
Cited by: [§8.3](#S8.SS3.p7.1).
- \[50\]
 (2019)
Sentence-BERT: sentence embeddings using siamese BERT-networks.
In Proceedings of the 2019 Conference on
Empirical Methods in Natural Language
Processing (EMNLP 2019),
External Links: [Document](https://dx.doi.org/10.18653/v1/D19-1410), [Link](https://arxiv.org/abs/1908.10084) Cited by: [§4.2](#S4.SS2.SSS0.Px2.p4.1), [§6.2](#S6.SS2.SSS0.Px2.p1.1), [§6.3](#S6.SS3.SSS0.Px2.p1.1), [§8.3](#S8.SS3.p7.1).
- \[51\]
 (2023)
Code llama: open foundation models for code.
ArXiv abs/2308.12950.
External Links: [Link](https://api.semanticscholar.org/CorpusID:261100919) Cited by: [§6.2](#S6.SS2.SSS0.Px3.p1.1), [§8.3](#S8.SS3.p6.1).
- \[52\]
 (2026)
Generating stack overflow post edits with llms: a taxonomy-driven evaluation.
In Accepted as a Registered Report on the 42nd International Conference on Software Maintenance and Evolution (ICSME 2026),
Cited by: [§8.3](#S8.SS3.p1.1).
- \[53\]
 (2026)
RAG-reflect: agentic retrieval-augmented generation with reflections for comment-driven code maintenance on stack overflow.
arXiv preprint arXiv:2604.22217.
Cited by: [§8.3](#S8.SS3.p1.1).
- \[54\]
 (2026)
Security in the age of ai teammates: an empirical study of agentic pull requests on github.
Information and Software Technology, pp. 108333.
External Links: ISSN 0950-5849,
[Document](https://dx.doi.org/https%3A//doi.org/10.1016/j.infsof.2026.108333), [Link](https://www.sciencedirect.com/science/article/pii/S0950584926003228) Cited by: [§8.2](#S8.SS2.p1.1).
- \[55\]
 (2026)
Improving llm-assisted secure code generation through retrieval-augmented-generation and multi-tool feedback.
External Links: 2601.00509,
[Link](https://arxiv.org/abs/2601.00509) Cited by: [§6.1](#S6.SS1.p1.1), [§6.2](#S6.SS2.SSS0.Px2.p1.1).
- \[56\]
 (2026)
A study of cursorrules files in github open source projects.
External Links: 2608.10622,
[Link](https://arxiv.org/abs/2608.10622) Cited by: [§4.2](#S4.SS2.SSS0.Px3.p1.1), [§8.1](#S8.SS1.p1.1).
- \[57\]
 (2025)
Prompting in the wild: an empirical study of prompt evolution in software repositories.
In 2025 IEEE/ACM 22nd International Conference on Mining Software Repositories (MSR),
pp. 686–698.
External Links: [Link](https://doi.org/10.1109/MSR66628.2025.00106), [Document](https://dx.doi.org/10.1109/MSR66628.2025.00106) Cited by: [§8.2](#S8.SS2.p4.1).
- \[58\]
 (2022)
An empirical study on correlation between readme content and project popularity.
External Links: 2206.10772,
[Link](https://arxiv.org/abs/2206.10772) Cited by: [§8.3](#S8.SS3.p2.1).
- \[59\]
 (2026)
How do developers maintain and evolve their agents’ instructions? an empirical study.
External Links: 2606.25257,
[Link](https://arxiv.org/abs/2606.25257) Cited by: [§1](#S1.p4.1), [§8.1](#S8.SS1.p2.1).
- \[60\]
 (2021)
CodeT5: identifier-aware unified pre-trained encoder-decoder models for code understanding and generation.
In Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing,  M. Moens, X. Huang, L. Specia, and S. W. Yih (Eds.),
pp. 8696–8708.
External Links: [Link](https://aclanthology.org/2021.emnlp-main.685/), [Document](https://dx.doi.org/10.18653/v1/2021.emnlp-main.685) Cited by: [§8.3](#S8.SS3.p7.1).
- \[61\]
 (2026)
On the use of agentic coding: an empirical study of pull requests on github.
ACM Trans. Softw. Eng. Methodol. 35 (10).
External Links: ISSN 1049-331X,
[Link](https://doi.org/10.1145/3798166), [Document](https://dx.doi.org/10.1145/3798166) Cited by: [§8.2](#S8.SS2.p1.1).
- \[62\]
 (2025)
ReadMe.llm: a framework to help llms understand your library.
External Links: 2504.09798,
[Link](https://arxiv.org/abs/2504.09798) Cited by: [§8.3](#S8.SS3.p1.1), [§8.3](#S8.SS3.p2.1).
- \[63\]
 (2026)
Who writes the docs in se 3.0? agent vs. human documentation pull requests.
In Proceedings of the 23rd International Conference on Mining Software Repositories,
pp. 974–978.
External Links: ISBN 9798400724749,
[Link](https://doi.org/10.1145/3793302.3793612) Cited by: [§8.2](#S8.SS2.p4.1).
- \[64\]
 (2026)
Let’s make every pull request meaningful: an empirical analysis of developer and agentic pull requests.
In Proceedings of the 23rd International Conference on Mining Software Repositories,
pp. 747–751.
External Links: ISBN 9798400724749,
[Link](https://doi.org/10.1145/3793302.3793567) Cited by: [§8.2](#S8.SS2.p1.1).
- \[65\]
 (2023)
AdaLoRA: adaptive budget allocation for parameter-efficient fine-tuning.
External Links: [Link](https://api.semanticscholar.org/CorpusID:266435293) Cited by: [§8.3](#S8.SS3.p6.1).
