---
title: Documentation Drift in AI-Generated Pull Requests
url: https://arxiv.org/html/2610.27381v1
published_at: '2026-01-31'
fetched_at: '2026-11-30T22:59:29.278240+00:00'
tier: 1
research_tag: agent-wiki-docs
---

# Documentation Drift in AI-Generated Pull Requests

###### Abstract

AI coding agents now contribute to software repositories at scale, yet their documentation practices remain uncharacterised. We analyse 29,669 AI-generated pull requests from 2,585 repositories in the AIDev dataset, measuring documentation co-change: whether code-file modifications are accompanied by a documentation-file update within the same PR. We find that 63.2% of AI PRs change code without co-updating any documentation, varying sharply by task type (feature 55.2% vs. refactor 77.5%). Drift is associated with later fixes: undocumented code files are followed by a same-file fix 8.6–11.7% more often than documented ones across 30–90 day windows. (A raw PR-level comparison shows the opposite because documented PRs are 3.9$\times$ larger and so attract more fixes; controlling for size exposure reverses it.) Documented changes also merge faster despite their larger size (median 40s vs. 184s), although merging here is largely automated. Drift also compounds: a file changed without documentation is later re-documented at roughly half the rate of one changed with documentation (24% vs. 48% within 90 days), so documentation debt tends to accumulate rather than being revisited.

###### Index Terms:

AI coding agents, documentation maintenance, pull requests, documentation drift.
## I Introduction

Documentation is widely recognised as a basis of software maintenance \[[1](#bib.bib1), [2](#bib.bib2)\]. When code evolves without corresponding updates to its documentation, the resulting inconsistency, termed *documentation drift*, may increase defect rates, raise maintenance costs, and hinder developer comprehension \[[1](#bib.bib1), [2](#bib.bib2)\]. Co-changing code and documentation within a single contribution mitigates this risk, keeping knowledge artefacts aligned with the codebase.

AI coding agents (GitHub Copilot, Cursor, Devin, Claude Code, OpenAI Codex) now autonomously generate code and create pull requests (PR) at scale. While prior work has examined agentic code quality \[[3](#bib.bib3)\], security \[[4](#bib.bib4)\], and testing \[[5](#bib.bib5)\], little is known about how these agents maintain documentation alongside the code they produce.

We conduct a large-scale analysis of documentation drift in AI-authored pull requests: for each PR we measure whether code changes are accompanied by documentation updates (taking the absence of any documentation co-change as an observable proxy for drift), and how this relates to resolution time and to later fix activity in the same files.
Through an empirical study of 29,669 AI-generated PRs across 2,585 repositories from the AIDev dataset \[[6](#bib.bib6)\], we answer three research questions:

1. RQ1) 
What is the prevalence of documentation drift in AI-generated pull requests? 
63.2% of AI-generated PRs change code without co-updating documentation, and this rate varies sharply by task type (feature 55.2% vs. refactor 77.5%); every agent drifts in 48–73% of its PRs.
2. RQ2) 
Is drift associated with merge time or with subsequent same-file fixes?
Yes. Undocumented files are followed by a same-file fix 8.6–11.7% (relative) more often than documented ones across 30–90 day windows, and documented changes merge faster despite being larger.
3. RQ3) 
Does drift persist: is code changed without documentation later re-documented? 
Drift persists: a file changed without documentation is re-documented at half the rate of one changed with documentation (24% vs. 48% within 90 days).

## II Related Work

Code–documentation co-evolution and drift.
Code–documentation co-evolution has been studied extensively in
human-authored projects. Fluri et al.  \[[7](#bib.bib7), [8](#bib.bib8)\]
showed that most comment edits occur in the same revision as the associated
code, yet much new code remains undocumented. Later work frames code-documentation divergence as
*drift* \[[9](#bib.bib9)\] and links code–comment inconsistency to
elevated defect risk \[[10](#bib.bib10)\]; surveys catalogue
comment-quality dimensions such as completeness and
freshness \[[11](#bib.bib11)\]. We differ in two respects: we operate at the
level of whole *documentation files* co-changed within a PR rather than
inline comments, and focus on AI-agent contributions.

Empirical studies of AI coding agents.
The AIDev dataset catalogues hundreds of thousands of agent-authored PRs across
five agents and tens of thousands of repositories \[[6](#bib.bib6)\], and
a growing literature uses it to characterise agent behaviour: acceptance rates
depend strongly on task type \[[12](#bib.bib12)\]; general agentic-coding
usage \[[13](#bib.bib13)\], human–AI differences in PR
structure \[[14](#bib.bib14)\], and security-related
PRs \[[15](#bib.bib15)\] have all been examined. Closest to our study, Haque
et al. measure how often agents include *tests* alongside
code \[[16](#bib.bib16)\]. Beyond AIDev, work on AI-generated code has assessed
functional quality \[[3](#bib.bib3)\],
security \[[4](#bib.bib4)\], and
testing \[[5](#bib.bib5)\]. To our knowledge no prior study quantifies
documentation *co-change* within AI-authored PRs or relates it to
subsequent fixes; we provide the first such analysis, a documentation
counterpart to the test co-change of \[[16](#bib.bib16)\].

## III Research Methodology

### III-A Data Collection

We draw on the AIDev dataset (MSR 2026 Mining Challenge) \[[6](#bib.bib6)\],
a public corpus of pull requests authored by five AI coding agents
(Claude\_Code, Cursor, Devin, GitHub Copilot, and OpenAI\_Codex) across tens of
thousands of open-source repositories between 24 December 2024 and
4 August 2025. Our analysis requires *file-level* change information, so we
build on the pr\_commit\_details table, which records each modified file
per commit with its added and deleted line counts; we aggregate these to one row
per (PR, file), summing line changes across a PR’s commits.

We retain a PR only if it (i) has commit-level file details available and (ii) modifies at least one code file (defined in
Section [III-B](#S3.SS2)). PRs that touch no code file (e.g. documentation-only or asset-only PRs) are excluded, as documentation co-change
is undefined for them. Applying these criteria yields 29,669 AI-generated
PRs (merged or not) across 2,585 repositories, on which we measure prevalence. All other analyses use the 19,881 merged PRs (1,513 repositories; 177,743 code-file changes), whose 4,526 bug-fix PRs (task type fix) supply the fix events (Section [III-C](#S3.SS3)).

Our replication package (classification and analysis scripts) is available at [https://doi.org/10.5281/zenodo.21873884](https://doi.org/10.5281/zenodo.21873884).

### III-B Documentation Co-Change Identification

We label each PR in two deterministic steps from its file paths.

Step 1: File-type identification. We assign every changed file to one of three categories from its path, extension, and filename:

- • 
Code: source code (.py, .js, .java, …), configuration (.json, .yaml, .toml), and build files (.tf, .sh, Dockerfile, Makefile).
- • 
Documentation: Markdown and text formats (.md, .mdx, .rst, .txt), any file under a docs/ directory, and conventional documentation filenames (README, LICENSE, CHANGELOG).
- • 
Other: everything else, including images and media assets and machine-generated or binary artefacts. These files do not enter the co-change decision.

Step 2: PR-level labelling. Using the code/documentation split, we label
each PR as either *co-changed* or *drifted*:

- • 
Co-changed: the PR modifies
$\geq$1 code file *and* $\geq$1 documentation file.
- • 
Drifted: the PR modifies
$\geq$1 code file and *0* documentation files.

We use *co-change*/*drift* for the two phenomena and
*co-changed*/*drifted* for the corresponding PR labels throughout.
Drift is thus a proxy,it flags a missing documentation update, not a verified inconsistency between code and its related documentation (Section [V-A](#S5.SS1)).

Task type. PRs are labelled in the dataset with the taxonomy (feat, fix, docs, refactor, chore, …).

### III-C Metrics

Resolution time and friction (PR level). We measure elapsed time from PR
creation to merge. The distribution is right-skewed (most PRs merge almost
instantly, a minority stay open for hours or days), so we report median and mean,
plus the share merged within five minutes (isolating effectively automated
merges). We add two friction
counts from the PR timeline: comments and *review touches* (reviews + label
changes + review requests).

Subsequent same-file fixes (file-level attribution). We count subsequent bug-fix PRs
that touch the files a PR changed, within 30-, 60-, and 90-day windows. From
merged bug-fix PRs (task type fix) we derive *fix events*, one per
(repository, file, merge time). For a code file changed in a PR, a subsequent fix
is a fix event on the same repository and file path whose merge time falls
strictly after the PR’s, within the window (a PR never attributes a fix to
itself). We record per-file counts (summed to PR level) and the binary “at least
one subsequent fix” outcome. Each fix event is credited to every earlier PR that changed the file within the window, so one fix may count for several PRs and a file recurs once per PR that changes it; we report file-level rates descriptively, without independence-based tests. This attribution is temporal, not causal, a
limitation we revisit in Section [V-A](#S5.SS1). We do not restrict to PRs with a complete window: AIDev ends on 4 August 2025, so PRs merged near the cutoff have truncated (right-censored) follow-up, lowering observed rates, especially at 60 and 90 days.

Exposure control. Larger PRs touch more files, offering more surface for later fixes to attach to and confounding PR-level fix comparisons with change size. We address this two ways. (1) We compare co-changed and drifted PRs only within bins of equal code-file count. (2) Since binning is coarse, we shift the unit of analysis to the individual changed code file (177,743 file-changes), holding exposure fixed at a single file. At this granularity we report, per window, the probability that a changed code file is later touched by a fix PR, split by whether its PR co-changed documentation, and examine the pattern within per-file line-change bins, which hold individual file size approximately fixed.

Re-documentation. To test whether drift persists, we track each changed code file forward and ask whether any
later PR touching it co-changes documentation within 90 days (“re-documentation”),
comparing files changed *without* documentation against those changed
*with* it. This captures renewed documentation activity on the file, not verified repayment of the original gap, since the later documentation change may concern other code. We quantify this stickiness across repositories
(repository-clustered logistic regression controlling for per-file lines changed
and agent) and within repositories (repository fixed-effects linear-probability
model over the 487 repositories exhibiting both behaviours), the latter isolating
a file-level dynamic from repository documentation culture.

## IV Results

### IV-A RQ1: Prevalence of Documentation Drift

Prevalence: Of the 29,669 AI-generated PRs analysed, 18,751 (63.2%) do not include a documentation co-change alongside their code modifications, while 10,918 (36.8%) do co-change documentation. This suggests a substantial gap in documentation co-change frequency among current AI coding agents. Lacking a human baseline, we do not claim this rate is specific to agents.

As shown in Figure [1](#S4.F1), co-change rates vary by task type: feature PRs exhibit the highest co-change rate (44.8%), followed by chore (43.9%) and docs (43.2%), while fix (23.2%) and refactor (22.5%) PRs are among the least likely to include documentation co-changes. This pattern suggests that agents are more likely to co-update documentation for additive tasks than for corrective or restructuring work, although internal fixes and refactorings may also less often need a documentation change.

By agent: Drift is widespread across agents rather than concentrated in one (Figure [2](#S4.F2)): it ranges from 48.1% for Claude Code to 72.8% for Devin, and is 65.3% without Codex, which contributes 65.8% of the PRs. Nor is the task-type contrast an artefact of agent mix: within every agent, feature PRs co-change documentation 1.6–2.1$\times$ as often as fix PRs.

Answer: Documentation drift is prevalent: 63.2% of AI PRs (48–73% per agent) change code without co-updating documentation, and co-change tracks task type within every agent: agents document additive work more than corrective or restructuring work.

### IV-B RQ2: Is Drift Associated with Merge Time or Later Fixes?

We examine merge time and subsequent same-file fixes; drift is associated with both, though neither association establishes causation.

Documented changes merge faster despite being larger. Resolution time in this dataset is shaped by automated merging (most AI PRs merge within minutes) so it is a noisy proxy for the human effort a contribution demands, and we read its direction as suggestive rather than conclusive.  As Table [I](#S4.T1) shows, co-changed PRs (which we later establish are $3.9\times$ larger) nonetheless clear *faster*: a lower median time to merge (40s vs. 184s) and a higher share merged within five minutes (67.3% vs. 55.9%).

| Metric | Co-changed | Drifted | 
|---|---|---|
| Median resolution | 40s | 184s | 
| Mean resolution | 17.8h | 10.0h | 
| Merged within 5 min | 67.3% | 55.9% | 
| Comments (mean) | 0.98 | 1.03 | 
| Review touches (mean) | 1.94 | 1.76 | 

The faster clearance is not explained by lighter review: review touches are, if anything, slightly *higher* for co-changed PRs (1.94 vs. 1.76). The mean time to merge is longer for co-changed PRs (17.8h vs. 10.0h), reflecting a heavier tail rather than a slower typical case. One plausible explanation for the faster median is that documentation makes a change’s intent clearer, to reviewers and to the automated pipelines that dominate this workflow, so documented changes merge more readily than their size alone would predict, while drifted changes may take longer to understand. We cannot test this here: merge speed also depends on task type, agent, repository workflow and automation policy, which we do not control.

The PR-level fix view is misleading. Table [II](#S4.T2) shows that, at the PR level, documented (co-changed) PRs are surprisingly followed by 79% *more* file-attributed fixes within a 30-day window (mean 3.78 vs. 2.11, $p<0.001$; 60% vs. 40% followed by at least one such fix).  But co-changed PRs are also 3.9$\times$ larger (24.83 vs. 6.43 files, $p<0.0001$), with 66% of the size gap in code files (16.34 vs. 4.17), and a larger PR simply offers more files for later fixes to attach to. The gap therefore largely reflects exposure to change size rather than documentation; and, as we now show, it inverts once exposure is removed.

| Metric | Co-changed | Drifted | $\Delta$ | 
|---|---|---|---|
| Mean fixes | 3.78 | 2.11 | +79% | 
| Median fixes | 1.0 | 0.0 | - | 
| Files changed | 24.83 | 6.43 | +286% | 
| Code files | 16.34 | 4.17 | +292% | 
| Fixes/file | 0.85 | 1.06 | -20% | 

At the file level, drift is associated with more later fixes. Binning by code-file count does not remove the confound: co-changed PRs still show more fixes in every bin (Figure [4](#S4.F4)), as the PR-level count also matches fixes through the documentation files they also touch, so we move the unit of analysis to the individual changed code file, holding exposure fixed at one file (177,743 file-changes across 1,513 repositories). At this granularity the signal *reverses*: an undocumented (drifted) code file is followed by a same-file fix *more* often than a documented one, by 8.6% at 30 days, 11.3% at 60, and 11.7% at 90 (relative; 1.2–1.7 percentage points; Table [III](#S4.T3)). The gap is not an artefact of a few large files: within every per-file line-change bin below 50 lines (covering the large majority of changes) drifted files are followed by a fix more often (e.g. 15.6% vs. 11.9% for 1–5 line changes).

| Window | Documented | Drifted | Drift excess | 
|---|---|---|---|
| 30 days | 14.1% | 15.3% | +8.6% | 
| 60 days | 14.8% | 16.5% | +11.3% | 
| 90 days | 14.9% | 16.6% | +11.7% | 

Answer: Drift is associated with more subsequent fixes: undocumented files are followed by a same-file fix 8.6–11.7% more often and documented changes merge faster despite being $3.9\times$ larger; the PR-level fix count points the other way because size confounds it.

### IV-C RQ3: Does Drift Persist?

The RQ2 cost is per-change; RQ3 asks whether drift also compounds.  We follow each changed code file forward and ask whether it is subsequently re-documented (a later PR touching the same file that co-changes documentation) within 90 days. A file changed *without* documentation is re-documented only 24.0% of the time, versus 48.2% for a file changed *with* documentation (Figure [5](#S4.F5)), so the initial choice to skip documentation tends to persist. Controlling for per-file lines changed and agent, with errors clustered by repository, a currently-documented file has 3.2$\times$ the odds of later documentation (95% CI 2.20–4.69, $p<10^{-9}$). Because documenting repositories differ systematically from non-documenting ones, we also fit a repository fixed-effects model restricted to the 487 repositories that exhibit both behaviours: *within the same repository*, documenting a file raises its probability of later documentation by 18.9 percentage points (95% CI 3.0–34.8, $p=0.02$). The effect shrinks but survives, suggesting a file-level pattern beyond repository culture. Both rates are lower bounds, as 90-day windows near the cutoff are censored.

Answer: Drift persists: undocumented code is re-documented at roughly half the rate of documented code, and the stickiness holds within repositories.

## V Discussion

Drift as a risk marker. Code changed without documentation is followed by a same-file fix more often than code changed with it. Drift may thus be an indicator of defect-prone change: the file that skipped documentation tends to be the one more likely to come back. We cannot settle *why* from these data (documentation may aid the agent’s own reasoning about a change, its absence may mark hurried edits, or the association may reflect task type, agent or repository differences), nor rule out that the later fixes address older or unrelated defects.

Drift persists. Beyond its association with later fixes (RQ2), drift is sticky (RQ3): once an agent changes a file without documentation, that file is far less likely to be documented later, even within the same repository. The concern is not that any single undocumented change is catastrophic (most are not) but that agents, operating at high volume and merge velocity, lay down documentation debt faster than it is repaid. Over time this widens the gap between what the code does and what is written down, precisely the divergence the human co-evolution literature warns against \[[7](#bib.bib7), [9](#bib.bib9)\].

Recommendations. *Organisations:* trigger human review on change *size* (e.g., $>$5 files), not on the presence of documentation, and treat drift itself as a risk signal, since undocumented changes are more often followed by fixes and drift persists. *Agent developers:* encourage agents to perform documentation co-change, especially when a change alters documented behaviour, and prioritise *repaying* accumulated debt by prompting agents to document previously-undocumented files they revisit, not only files they create. *Researchers:* attribute fixes at file granularity with explicit exposure control, since PR-level fix counts are confounded by size and can invert the sign of the documentation association.

### V-A Threats to Validity

Construct. Our label captures whether any documentation file is updated alongside code, not whether an update was needed or related to the changed code, nor its *quality* or *semantic correctness*: an unrelated CHANGELOG edit counts as co-change, while an internal refactoring that needs no documentation counts as drift. We also see only in-repo documentation *files*: inline comments, docstrings, and out-of-repo docs (wikis, hosted sites, API portals) are invisible to a commit-level method and count as drift, inflating our 63.2% rate (unrelated documentation edits deflate it).

Internal. Beyond change size, our RQ2 comparisons do not control for task type (strongly related to co-change, Figure [1](#S4.F1)), agent, repository workflow and automation policy, prior file churn, or change complexity; RQ3 controls for size, agent and repository but not task type. Second, fix attribution is
file-level and temporal, not causal: a same-file fix need
not stem from or touch the original change, and the defect may be pre-existing or introduced by
intervening PRs. Third, right-censored follow-up windows (Section [III-C](#S3.SS3)) may bias comparisons if co-changed and drifted PRs differ in timing.

External. Findings derive from AIDev (Dec 2024–Aug 2025), which is becoming outdated as agents evolve, and has substantial agent imbalance (Codex 65.8%, Claude Code 1.4%), thus weighting aggregate rates toward Codex-style workflows; drift is widespread across agents (RQ1), but RQ2 and RQ3 pool agents, so their associations may differ by agent. The human PR data lacks file-level detail, precluding a human baseline for the 63.2% rate. As agentic AI evolves rapidly, these results are best read as an empirical baseline rather than a fixed characterisation.

## VI Future Work

A file-level *human baseline* would establish whether the 63.2% drift rate is high or low relative to human practice. Manual validation of a PR sample, moving beyond presence/absence to *documentation quality* (does the doc change reflect the code?), and broadening the unit of documentation to inline comments, docstrings, and out-of-repo sources would sharpen the construct. Finally, *line-level fix attribution*, tracing each subsequent fix to the
exact lines it repairs rather than inferring
it from same-file co-occurrence, would replace our temporal attribution with a
causal link, establishing whether defects genuinely originate in the drifted change.

## VII Conclusion

We present the first large-scale study of documentation co-change in AI-generated pull requests. Across 29,669 PRs from 2,585 repositories, 63.2% modify code without co-updating documentation. Drift is consistently associated with worse outcomes: undocumented files are followed by a same-file fix 8.6–11.7% more often than documented ones across all three windows, and documented changes merge faster despite being 3.9$\times$ larger. Drift also persists: undocumented code is re-documented at roughly half the rate of documented code, suggesting that documentation debt accumulates rather than being repaid. This points to a hidden cost of AI-assisted development, one that may compound over time and is easily missed by per-PR metrics that conflate documentation with change size. Coding agents, and the benchmarks that evaluate them, should treat documentation co-change as a first-class signal rather than an optional by-product.

## References

- \[1\]
 (2010)
Automatic quality assessment of source code comments: the JavadocMiner.
In NLDB,
Cited by: [§I](#S1.p1.1).
- \[2\]
 (2023)
Towards identifying and minimizing customer-facing documentation debt.
In TechDebt,
Cited by: [§I](#S1.p1.1).
- \[3\]
 (2022)
Assessing the quality of GitHub Copilot’s code generation.
In PROMISE,
Cited by: [§I](#S1.p2.1), [§II](#S2.p2.1).
- \[4\]
 (2025)
Security weaknesses of Copilot-generated code in GitHub projects: an empirical study.
ACM Trans. Softw. Eng. Methodol..
Cited by: [§I](#S1.p2.1), [§II](#S2.p2.1).
- \[5\]
 (2024)
Using GitHub Copilot for test generation in Python: an empirical study.
In AST,
Cited by: [§I](#S1.p2.1), [§II](#S2.p2.1).
- \[6\]
 (2025)
The rise of AI teammates in software engineering (SE) 3.0: how autonomous coding agents are reshaping software engineering.
Note: arXiv:2507.15003
Cited by: [§I](#S1.p3.1), [§II](#S2.p2.1), [§III-A](#S3.SS1.p1.1).
- \[7\]
 (2007)
Do code and comments co-evolve? On the relation between source code and comment changes.
In WCRE,
Cited by: [§II](#S2.p1.1), [§V](#S5.p2.1).
- \[8\]
 (2009)
Analyzing the co-evolution of comments and source code.
Softw. Qual. J..
Cited by: [§II](#S2.p1.1).
- \[9\]
 (2024)
Capturing and understanding the drift between design, implementation, and documentation.
In ICPC,
Cited by: [§II](#S2.p1.1), [§V](#S5.p2.1).
- \[10\]
 (2024)
Investigating the impact of code comment inconsistency on bug introducing.
Note: arXiv:2409.10781
Cited by: [§II](#S2.p1.1).
- \[11\]
 (2023)
A decade of code comment quality assessment: a systematic literature review.
J. Syst. Softw..
Cited by: [§II](#S2.p1.1).
- \[12\]
 (2026)
Comparing AI coding agents: a task-stratified analysis of pull request acceptance.
In MSR,
Cited by: [§II](#S2.p2.1).
- \[13\]
 (2026)
On the use of agentic coding: an empirical study of pull requests on GitHub.
Note: arXiv:2509.14745
Cited by: [§II](#S2.p2.1).
- \[14\]
 (2025)
Different by design: understanding human-AI collaboration through GitHub pull requests.
In CASCON,
pp. 613–614.
Cited by: [§II](#S2.p2.1).
- \[15\]
 (2026)
Security in the age of AI teammates: an empirical study of agentic pull requests on GitHub.
Note: arXiv:2601.00477
Cited by: [§II](#S2.p2.1).
- \[16\]
 (2026)
An empirical study of tests in agentic pull requests.
In MSR,
Cited by: [§II](#S2.p2.1).
