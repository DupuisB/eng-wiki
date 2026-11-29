---
title: Generating CAD Code with Vision-Language Models for 3D Designs
url: https://arxiv.org/html/2410.05340
published_at: '2026-01-31'
fetched_at: '2026-11-29T21:02:59.970061+00:00'
tier: 1
research_tag: 3d-design
---

# Generating CAD Code with Vision-Language Models for 3D Designs

###### Abstract

Generative AI has revolutionized the fields of Design and Manufacturing by providing efficient and automated methods for generating and modifying 3D objects. One approach involves using Large Language Models (LLMs) to generate Computer-Aided Design (CAD) scripting code, which can then be executed to render a 3D object; however, the resulting 3D object may not meet the specified requirements. Testing the correctness of CAD-generated code is challenging due to the structural intricacies of 3D objects that are not discernable in code. In this paper, we introduce CADCodeVerify, a novel approach to iteratively verify and improve the design output of 3D objects generated from CAD code. Our approach provides ameliorative feedback by prompting a Vision Language Model (VLM) to generate and answer a set of validation questions to verify the generated object and prompt the VLM to correct deviations. To evaluate CADCodeVerify, we introduce, *CADPrompt*, the first benchmark for CAD code generation, consisting of $200$ natural language prompts paired with expert-annotated scripting code for 3D objects to benchmark progress. Our findings show that CADCodeVerify improves VLM performance by providing visual feedback by enhancing the structure of the 3D objects and increasing the compile rate of the compiled program. When applied to GPT-4, CADCodeVerify achieved a 7.30% reduction in Point Cloud distance and a 5.5% improvement in compile rate compared to prior work. Code and data are available at [https://github.com/Kamel773/CAD\_Code\_Generation](https://github.com/Kamel773/CAD_Code_Generation)

## 1 Introduction

Generative AI, such as Large Language Models (LLMs) offers a unique opportunity to enhance productivity, reduce costs, and increase efficiency within Design and Manufacturing sectors  ([Kumar et al., 2023](#bib.bib17)). These industries are critical contributors to the global economy and responsible for creating products and infrastructure. Recent research has demonstrated that Generative AI can support the generation, evaluation, and correction of 3D object designs ([Nelson et al., 2023](#bib.bib23); [Kodnongbua et al., 2023](#bib.bib15); [Makatura et al., 2023](#bib.bib22)). However, while these solutions improve efficiency for designers and engineers, they often lack effective feedback mechanisms or refinement loops to automatically address inaccuracies in the initially generated 3D object.

Our research explores the potential of using VLMs to generate and refine Computer-Aided Designs (CAD), the CAD a leading approach in industrial design for creating, modifying, analyzing, and optimizing 3D objects ([Sarcar et al., 2008](#bib.bib29)). Designing products with CAD software such as FreeCAD ([Riegel et al., 2016](#bib.bib27)) and AutoCAD ([Yarwood, 2013](#bib.bib39)) generally requires substantial training and domain expertise. CAD software often includes scripting languages that allow users to build parametric 3D objects using code, rather than relying solely on the user interface. Leveraging the code-generating capabilities of Generative AI enables users to bypass the complexities of traditional CAD software by directly generating the underlying scripting code for representing 3D objects.

We define the process of generating and refining 3D objects using LLMs or VLMs, through CAD scripting code, as CAD code generation. Designs produced by off-the-shelf VLMs or LLMs often deviate functionally or structurally from stakeholder specifications as these models often hallucinate on complex, out-of-distribution tasks. Developing refinement methods to correct inaccuracies in a generated design is a critical next step in this research. Current state-of-the-art refinement methods are contingent on human-in-the-loop expertise  ([Makatura et al., 2023](#bib.bib22); [Nelson et al., 2023](#bib.bib23)), which can be time- and cost-prohibitive. Instead, we propose to develop automated feedback mechanisms for CAD code generation to reduce the barrier to entry for design and expedite lengthy design processes.

In this work, we introduce CADCodeVerify, an automated method for refining CAD code generation. CADCodeVerify eliminates the need for human involvement by generating and answering validation questions based on user requirements, offering feedback to refine 3D object code. This feedback is used to iteratively refine the design. To evaluate the performance of CADCodeVerify, we introduce a novel benchmark, CADPrompt contains $200$ 3D objects annotated with natural language prompts and expert-written Python code. This multimodal benchmark enables researchers to evaluate aspects of CAD code generation, including object quality and the syntactical correctness of the generated code. Our experimental results demonstrate that CADCodeVerify not only enhances the quality of generated 3D objects but also improves the performance of LLMs and VLMs by increasing the compile rate of compiled programs. Our work presents three key contributions:

1. 1\. 
We propose CADCodeVerify, a novel CAD code refinement method that enables a VLM to visually inspect generated objects and provide corrective feedback, through a question-generation and answering process, to resolve any deviations from the user’s specifications.
2. 2\. 
With our benchmark, CADPrompt, we provide the first quantitative evaluation of CAD code generation across GPT-4, Gemini 1.5 Pro, and CodeLlama.
3. 3\. 
We demonstrate that CADCodeVerify sets a new state-of-the-art 3D design via CAD scripting, achieving a $7.30\%$ reduction in Point Cloud distance and a $5.5\%$ increase in successful object generation using to GPT-4, the leading VLM for CAD code generation.

## 2 Related Work

### 2.1 LLMs for Code Generation

LLMs have demonstrated impressive results in a variety of code generation applications. The most popular application is the text-to-code task, wherein users prompt LLMs with a code description, enabling the LLM to generate the code ([Rozière et al., 2023](#bib.bib28); [Svyatkovskiy et al., 2020](#bib.bib30); [Brown et al., 2020](#bib.bib5); [Poesia et al., 2022](#bib.bib24)).
Another application is the text-to-SQL task, where a database and a question are provided to the LLMs, which then generate the corresponding SQL query ([Rajkumar et al., 2022](#bib.bib26)). Building on these advances, we explore how LLMs can support non-experts and designers in generating 3D objects via CAD code.

Prior research has demonstrated that LLMs can significantly improve the quality their generated code by incorporating feedback  ([Chen et al., 2023a](#bib.bib6)). One such approach involves LLMs providing their own feedback by generating explanatory rationales for the initially generated code. These rationales are then used as feedback, along with the initial code, to refine the output ([Chen et al., 2023b](#bib.bib7)). Another approach relies on feedback from external tools, such as static code analysis ([Alrashedy et al., 2024](#bib.bib2)), or a Python Interpreter ([Madaan et al., 2023](#bib.bib21)).

In contrast, the self-correction method  ([Welleck et al., 2022](#bib.bib32)) trains two separate models: a generator, which creates the initial output, and a corrector, which refines the generated code. In CAD code refinement, one line of research introduces a basic feedback mechanism ([Yuan et al., 2024](#bib.bib41)), wherein VLMs refine 3D object code based both on a script and an image. However, this method still faces challenges in terms of feedback efficiency and refinement precision. In this work, we propose a novel approach to generating visual feedback that improves the shapes, surfaces, and dimensions of 3D objects through more effective code refinement.

### 2.2 Language for Automated Design and Manufacturing

Learning a shared embedding space between language and 3D objects is essential for integrating language into design and manufacturing. Recent advancements have introduced foundational multimodal transformers for image-text data  ([Radford et al., 2021](#bib.bib25); [Li et al., 2023a](#bib.bib18); [Liu et al., 2023](#bib.bib20)) which can be used to perform a variety of tasks. These techniques have inspired similar approaches for incorporating 3D objects into shared embedding spaces  ([Zeng et al., 2023](#bib.bib43); [Xue et al., 2023](#bib.bib36); [Yu et al., 2022](#bib.bib40); [Guo et al., 2023](#bib.bib11)), enabling a wide range of multimodal tasks such as dialogue, classification, and evaluation involving 3D data ([Hong et al., 2023](#bib.bib13); [Xu et al., 2023](#bib.bib35)). While successfully learning a shared-embedding space, these approaches are not capable of generating 3D objects.

Generative modeling of 3D data has traditionally relied on probabilistic models for 3D space. These include: Generative Adversarial Networks (GANs) ([Goodfellow et al., 2014](#bib.bib10)), Variational AutoEncoders (VAEs) ([Kingma & Welling, 2013](#bib.bib14)), and Diffusion Models ([Ho et al., 2020](#bib.bib12)). While GANs and VAEs ([Wu et al., 2015](#bib.bib34); [Achlioptas et al., 2018](#bib.bib1); [Gadelha et al., 2018](#bib.bib9); [Yang et al., 2019](#bib.bib38); [Yan et al., 2024](#bib.bib37)) have been popular approaches, diffusion models have recently emerged as the state-of-the-art for probabilistic 3D modeling ([Zeng et al., 2022](#bib.bib42); [Koo et al., 2023](#bib.bib16)). Diffusion models enable controllable object generation through language-guided shape generation and completion. However, their application in producing manufacturable designs remains limited  ([Li et al., 2023b](#bib.bib19); [Kodnongbua et al., 2023](#bib.bib15)). These models typically generate point clouds or voxels, which are non-parametric and not easily adapted for manufacturing. As such, there is a need for methods that produce parametric outputs suitable for manufacturing.

Recent research has shown that VLMs can generate designs using parametric CAD code ([Makatura et al., 2023](#bib.bib22); [Nelson et al., 2023](#bib.bib23)). However, these approaches still require significant human feedback to produce code ensure the generated codes meets the user’s specifications. In this paper, we address this limitation by developing CADCodeVerify, which autonomously generates and refines 3D objects.

## 3 CAD Code Generation

As shown in Figure [1](#S1.F1), we employ a three-step process: (1) code generation (§[3.1](#S3.SS1)), (2) code execution (§[3.2](#S3.SS2)), and (3) code refinement via CADCodeVerify for CAD code generation(§[3.3](#S3.SS3)).

### 3.1 Code Generation

We prompt the VLM to generate initial CAD script code, $y_{0}$, based on a natural language description of the 3D object, $x$, along with task specifications. For the few-shot experiment, we incorporate a set of few-shot demonstrations, $E_{g}$, in the prompt (see Appendix [B.4](#A2.SS4)). We utilize CADQuery, a Python-based parametric CAD language with a built-in compiler that interprets code and renders parametric 3D object. This CAD code generation can be broadly formulated as per Eq. [1](#S3.E1).

|  | $$ y_{0}\sim P_{LM}(y_{0}\|x,E_{g}). $$ |  | (1) | 

### 3.2 Code Execution

The generated CAD code, $y_{0}$, is subsequently executed by the CADQuery compiler, $\psi$, to produce the initial CAD design, $d_{0}$, in the Standard Triangle Language (STL) format,<sup>1</sup><sup>1</sup>
              1
              
              
              
              
              
              
              
            Standard Triangle Language is also referred to as “Standard Tessellation Language”. The STL (STereoLithography) file format is an openly documented format for describing the surface of an object as a triangular mesh, that is, as a representation of a 3-dimensional surface in triangular facets. where $0$ indicates the initial version of both the generated code and CAD design. We denote this process as $d_{0}=\psi(y_{0})$. Occasionally, the models generate code that fails to compile, usually due to syntax errors in the Python code. We leverage insights from previous work on code repair ([Chen et al., 2023b](#bib.bib7)) and adapt similar techniques for CAD code generation. To resolve syntactical issues in the code, we leverage the CADQuery compiler error as feedback, $F_{err}$, for the VLM (see Appendix Figure [12](#A4.F12), for the prompt employed in code repair).
This process is repeated until a 3D object, $d_{k}$, is successfully rendered by $\psi(y_{k})$, or the maximum number of iterations, $N$, is reached as per Eq. [2](#S3.E2).

|  | $$ y_{k}\sim\{P_{LM}(y_{k}\|x,y_{k-1},F_{err})\}_{k=1}^{N}. $$ |  | (2) | 

### 3.3 Code Refinement via CADCodeVerify

To address discrepancies in the generated design, we use a feedback loop to further refine the CAD code, $F_{ref}$, to further refine $y_{k}$ as described by Eq. [3](#S3.E3), where $M$ is the number of refinement iterations. Optionally, we include a set of four reference images of the generated object, captured from different angles (0, 90, 180, and 270 degrees), $I_{ref}=\{I_{l}^{0},I_{l}^{90},I_{l}^{180},I_{l}^{270}\}$.

|  | $$ y_{M}\sim\{P_{LM}(y_{l+1}\|x,y_{l},{F_{ref}},I_{ref})\}_{l=N}^{N+M}. $$ |  | (3) | 

The key innovation of CADCodeVerify is its feedback loop, which uses a VLM to generate visual feedback automatically, without human intervention or the need for external tools like geometric solvers  ([Makatura et al., 2023](#bib.bib22)) (see §[5.1](#S5.SS1)). CADCodeVerify is a two-step process consisting of question-answer generation and feedback generation.

#### (1) Question-Answer Generation:

CADCodeVerify first generates a set of binary “Yes/No” verification questions, $\mathrm{Q}=\{q_{1},q_{2},\dots,q_{n}\}$, based on the language description, $x$, and a set of few-shot example questions, $E_{q}$, i.e., $\mathrm{Q}\sim P_{LM}(\mathrm{Q}|x,E_{q})$.
CADCodeVerify generates between two to five questions per example (see Figure [11](#A4.F11) in the Appendix). To answer these questions, CADCodeVerify uses the reference images of the generated 3D object, ${I_{ref}}$, the generated questions, $Q$, and the language description $x$. CADCodeVerify then answers each question as described in Eq. [4](#S3.E4).

|  | $$ A\sim P_{LM}(A\|x,\mathrm{Q},\mathrm{I_{ref}}). $$ |  | (4) | 

CADCodeVerify generates the answers, $\mathrm{A}=(a_{1},a_{2},\dots,a_{n})$, using Chain-of-Thought ([Wei et al., 2022](#bib.bib31)), where each answer is accompanied by supporting reasoning (see Figure [13](#A4.F13) in the Appendix). Furthermore, CADCodeVerify is directed to respond with "Unclear" if it determines that there is insufficient information to answer the question.

#### (2) Feedback Generation:

The question-answer pairs are then used to generate ameliorative feedback to further refine the 3D object as per Eq. [5](#S3.E5).

|  | $$ F_{ref}\sim P_{LM}(F_{ref}\|\mathrm{Q},\mathrm{A}). $$ |  | (5) | 

feedback, $F_{ref}$, is then applied to refine the code, as described Eq. ([3](#S3.E3)). During this step, we omit any questions for which the answer is “Yes” to allow the model to focus on addressing any unresolved issues. If all questions are answered “Yes” we assume no further refinement is necessary. The full feedback generation process is provided in Figure [14](#A4.F14) in the Appendix. Additionally, two examples of full interactions with GPT-4 for a single iteration of CADCodeVerify are included in the Appendix ( Figures [9](#A4.F9) and [10](#A4.F10)).

[4.3](#S4.SS3)).

|  | Structural Complexity of 3D Object |  |  |  |  |  | Natural Language Descriptions |  |  |  |  |  | Python Code |  |  |  |  |  | Total | 
| Category | Vertices |  |  | Faces |  |  | Words |  |  | Sentences |  |  | Lines of Code |  |  | Tokens |  |  | Datapoints | 
|  | min | max | avg. | min | max | avg. | min | max | avg. | min | max | avg. | min | max | avg. | min | max | avg. |  | 
| Simple | 6 | 108 | 25.6 | 8 | 212 | 47.2 | 9 | 18 | 13.4 | 1 | 1 | 1.0 | 6 | 18 | 8.6 | 18 | 48 | 26.5 | 17 | 
| Moderate | 6 | 344 | 78.6 | 8 | 684 | 155.0 | 9 | 87 | 30.6 | 1 | 5 | 2.2 | 7 | 21 | 12.6 | 22 | 60 | 35.2 | 39 | 
| Complex | 8 | 540 | 93.1 | 12 | 1092 | 184.8 | 13 | 104 | 53.9 | 1 | 7 | 3.6 | 7 | 32 | 16.9 | 25 | 82 | 47.3 | 87 | 
| Very Complex | 12 | 531 | 108.0 | 20 | 1070 | 214.4 | 13 | 188 | 68.5 | 1 | 11 | 4.5 | 6 | 46 | 21.3 | 18 | 117 | 53.6 | 57 | 
| All | 6 | 540 | 88.8 | 8 | 1092 | 175.7 | 9 | 188 | 50.13 | 1 | 11 | 3.4 | 6 | 46 | 16.6 | 18 | 117 | 45.0 | 200 | 

## 4 CADPrompt dataset

For evaluating CADCodeVerify on CAD code generation, we introduce a new benchmark the CADPrompt, which consists of $200$ 3D objects, represented both in images and STL. Each object in CADPrompt is annotated with ground truth code, and a natural language prompt.

### 4.1 Prompt Creation

To construct CADPrompt dataset, we first selected $200$ 3D objects from a collection of modular CAD objects from previous work  ([Wu et al., 2021](#bib.bib33)). Each object was manually annotated with a natural language prompt.
For difficult-to-describe objects, two annotators independently provided prompts. An independent third annotator then selected the more suitable prompt. Finally, a fourth independent reviewer, not involved in the original annotation, verified and refined each of the $200$ prompts to ensure accuracy and grammatical correctness.
Table [1](#S3.T1) provides the statistics of CADPrompt.

### 4.2 Code Annotation

We recruited a CAD Design expert to annotate CADPrompt with ground truth code for each object.
The CAD design expert was provided with the language description of the 3D object, the object in STL format, and its geometric properties generated by the geometric solver (Figure [6](#A2.F6)). We then used Blender ([Flavell, 2011](#bib.bib8)) to validate the 3D objects produced by the expert’s Python code against the ground truth and to evaluate their geometric properties (Figure [18](#A4.F18)). In cases where discrepancies were identified, the Python code was returned to the CAD expert for additional refinement. Figures [16](#A4.F16) and [17](#A4.F17) provide examples of Python code from CADPrompt.

### 4.3 Data Stratification

We stratify CADPrompt examples by mesh complexity, geometric complexity and compilation difficulty to gain insights into model performance (§[6](#S6)).

#### Mesh complexity:

We define “mesh complexity” as the total number of faces and vertices of an object. The ground truth of the 3D object is represented in mesh file formats, which consist of a collection of vertices, edges, and faces $(x,y,z)$ used to create the 3D object in the STL format. Objects with more faces and vertices are classified as more complex, while those with fewer faces and vertices are considered simple (Table [1](#S3.T1)). We split the dataset into two groups based on the median complexity: (i) Simple (those with fewer faces and vertices than the median) and (ii) Complex objects (those with more).

#### Compilation difficulty:

We define “compilation difficulty” to be a measure of how difficult it is for a set of three language models (i.e., GPT-4, Gemini, and CodeLlama) to generate code for a given 3D object across two prompting methods (i.e., zero- and few-shot prompting), for a total of six attempts to generate compilable code. 3D objects were labeled then as either (i) Easy (at least four of six methods generated compilable code) and (ii) Hard (otherwise). See Appendix Figure [15](#A4.F15).

#### Geometric complexity:

We enlisted a CAD design expert to evaluate the “geometric complexity” of each object in CADPrompt.
Each object was assigned one of the following levels: (i) Simple: the object is basic, with few features. It may consist of one geometric shape; (ii) Moderate: the object has a moderate amount of detail, with a few distinct features or components; (iii) Complex: the object has many interconnected parts, fine details, or intricate shapes; and (iv) Very Complex: the object is highly intricate, with many components, detailed textures, or complex shapes. It may have a large number of fine details, interlocking parts, or unique geometric features (Figure [3](#S4.F3)).

## 5 Experimental Setup

### 5.1 Baselines

We compare our approach, CADCodeVerify, with two baseline methods for feedback generation: (i) 3D-Premise, and (ii) Geometric solver feedback.

#### 3D Premise ([Yuan et al., 2024](#bib.bib41)):

3D-Premise facilitates code refinement by providing GPT-4 with both the image of a generated object and its original description. GPT-4 is then prompted to correct any discrepancies between the original description and generated objects. To establish a baseline for comparison, we supply the VLM with an image of the generated object and use the same prompts as used in the original work. Note that this baseline is not applicable for approaches lacking multimodal capabilities, such as CodeLlama.

#### Geometric solver feedback (this work):

We develop a novel baseline that leverages FreeCAD, an open-source geometric solver, to provide information about the geometric dimensions and structure of the generated 3D object, $d_{g}$. However, our proposed baseline, which computes geometric properties feedback using the geometric solver, requires access to the ground truth 3D objects, $d_{gt}$ in STL format. Specifically, the feedback, $F_{\mathcal{GS}}$, consists of numerical values across thirteen categories, $S$, each representing a unique geometric dimension or component of the object, such as width, height, number of faces, number of vertices, and volume. Formally, this feedback process is shown in Eq. [6](#S5.E6) and [7](#S5.E7). We compute $F_{\mathcal{GS}}$ for both the generated design, $d_{g}$, and ground truth, $d_{gt}$. In summary, we can describe the role of the geometric solver as follows:

|  | $$ F_{\mathcal{GS}}(d_{g})=\{(s,\mathcal{GS}(s,d_{g})),\forall s\in S\} $$ |  | (6) | 

|  | $$ F_{r}=F_{\mathcal{GS}}(d_{g})\oplus F_{\mathcal{GS}}(d_{gt}) $$ |  | (7) | 

The feedback from the geometric solver consists of numerical values across thirteen categories of geometric information. An example of this feedback, $F_{\mathcal{GS}}$, is shown in Appendix (see Figure [6](#A2.F6)). This feedback method acts as an upper bound for CAD code refinement, as it conveys the exact geometric differences between the generated 3D object and the ground truth.

### 5.2 Evaluation Metrics

This evaluates how accurately VLMs generate and refine 3D objects through CAD code. We use three evaluation metrics to compare the quality of the generated 3D object against the ground truth: (i) Point Cloud distance, (ii) Hausdorff distance, and (iii) Intersection over the Ground Truth (IoGT). We apply the Iterative Closest Point (ICP) algorithm to rotate and translate the generated 3D object for optimal alignment with the ground truth object ([Besl & McKay, 1992](#bib.bib4)). Finally, each point cloud is normalized to fit within a unit cube, as per prior work ([Zheng et al., 2023](#bib.bib44)). We also report the percentage of successfully compiled code as the “compile rate”. The formulas for the evaluation metrics are described as follows:

#### Point Cloud distance:

Point Cloud distance $D(P,Q)$ is shown in Eq. [8](#S5.E8), where $d_{p,q}=\|p-q\|_{2}$.

|  | $$ D(P,Q)=\frac{1}{2\|P\|}\sum_{p\in P}\min_{q\in Q}d_{p,q}+\frac{1}{2\|Q\|}\sum_{p\in Q}\min_{p\in P}d_{p,q} $$ |  | (8) | 

#### Hausdorff distance:

Hausdorff distance, $H(P,Q)$, is given by Eq. [9](#S5.E9), where $\sup$ and $\inf$ represent the supremum and infimum operators, respectively ([Beauchemin et al., 1998](#bib.bib3)).

|  | $$ H(P,Q)=\max\{\sup_{p\in P}\inf_{q\in Q}d_{p,q},\sup_{q\in Q}\inf_{p\in P}d_{q,p}\} $$ |  | (9) | 

#### Intersection over the Ground Truth (IoGT):

This metric used to evaluate how closely the generated 3D object $P$ aligns with the ground truth $Q$. As shown in Eq. [10](#S5.E10), it calculates the ratio of the intersection area between $P$ and $Q$ to the area of $Q$.

|  | $$ IoGT=\frac{\|P\cap Q\|}{\|Q\|} $$ |  | (10) | 

Point Cloud distance and Hausdorff distance are based on the geometric properties (e.g., height, width, and volume) of 3D objects, while the IoGT measures the overlap of the bounding boxes between the generated and ground truth 3D objects. If any generation fails to compile, we set the distance (Point Cloud and Hausdroff) to $\sqrt{3}$ (the largest possible distance between two points in a unit cube) and an IoGT value of zero (the worse possible IoGT value between two 3D objects) to maximally and uniformly penalize unsuccessful 3D object generations.

| Model | Feedback Mechanism | IoGT $\uparrow$ | Point Cloud dist. $\downarrow$ | Hausdorff dist. $\downarrow$ | Compile Rate $\uparrow$ | 
|---|---|---|---|---|---|
| GPT-4: Zero-shot | Generated | 0.935 (0.043) | 0.153 (0.146) | 0.484 (0.405) | 92.0% | 
|  | 3D-Premise | 0.939 (0.034) | 0.150 (0.143) | 0.440 (0.372) | 91.5% | 
|  | CADCodeVerify (Ours) | 0.941 (0.034) | 0.132 (0.137) | 0.455 (0.354) | 94.0% | 
| \[2pt/2pt\] | Geometric solver\* | 0.943 (0.037) | 0.102 (0.159) | 0.378 (0.434) | 91.5% | 
| GPT-4: Few-shot | Generated | 0.939 (0.030) | 0.155 (0.140) | 0.494 (0.368) | 96.0% | 
|  | 3D-Premise | 0.942 (0.033) | 0.137 (0.155) | 0.446 (0.396) | 91.0% | 
|  | CADCodeVerify (Ours) | 0.944 (0.028) | 0.127 (0.135) | 0.419 (0.356) | 96.5% | 
| \[2pt/2pt\] | Geometric solver\* | 0.944 (0.031) | 0.103 (0.152) | 0.399 (0.433) | 95.5% | 
| Gemini: Zero-shot | Generated | 0.905 (0.088) | 0.159 (0.180) | 0.531 (0.451) | 85.0% | 
|  | 3D-Premise | 0.911 (0.079) | 0.150 (0.180) | 0.496 (0.431) | 83.5% | 
|  | CADCodeVerify (Ours) | 0.914 (0.082) | 0.138 (0.165) | 0.497 (0.384) | 84.5% | 
| \[2pt/2pt\] | Geometric solver\* | 0.917 (0.070) | 0.113 (0.188) | 0.416 (0.458) | 83.5% | 
| Gemini: Few-shot | Generated | 0.933 (0.061) | 0.171 (0.174) | 0.521 (0.426) | 85.0% | 
|  | 3D-Premise | 0.939 (0.070) | 0.169 (0.184) | 0.521 (0.516) | 81.5% | 
|  | CADCodeVerify (Ours) | 0.939 (0.052) | 0.147 (0.160) | 0.492 (0.358) | 85.0% | 
| \[2pt/2pt\] | Geometric solver\* | 0.944 (0.060) | 0.104 (0.146) | 0.386 (0.470) | 84.5% | 
| CodeLlama: Zero-shot | Generated | 0.920 (0.943) | 0.237 (1.591) | 0.731 (1.270) | 64.5% | 
|  | CADCodeVerify (Ours) | 0.930 (0.955) | 0.211 (1.599) | 0.641 (1.309) | 70.0% | 
| \[2pt/2pt\] | Geometric solver\* | 0.888 (0.941) | 0.280 (1.595) | 0.823 (1.258) | 55.5% | 
| CodeLlama: Few-shot | Generated | 0.927 (0.949) | 0.224 (1.597) | 0.657 (1.294) | 67.0% | 
|  | CADCodeVerify (Ours) | 0.935 (0.957) | 0.185 (1.620) | 0.582 (1.366) | 73.5% | 
| \[2pt/2pt\] | Geometric solver\* | 0.906 (0.949) | 0.239 (1.606) | 0.727 (1.301) | 60.5% | 

## 6 Experiment Results

We utilize CADPrompt to quantitatively evaluate the capabilities of CADCodeVerify approach across various VLMs. In the rest of this section, we refer to the three stages of the CAD code generation process as “Generate” “Refine-1” and “Refine-2” “Generated” refers to the object generated by the LLM after the Code-Execution Step. “Refine-1” refers to the object after the first step of refinement, and Refine-2 refers to the object after the second step of refinement. Our key findings are as follows:

GPT-4 demonstrates the highest capacity to generate compilable code CADPrompt.
We present our primary results in Table [2](#S5.T2), comparing the distance and success-rate across three LLMs and three refinement methods. Regarding compile rate, GPT-4 shows superior performance at 96.5% on the CADPrompt benchmark, compared to Gemini at 85% and CodeLlama at 73.5%. While previous studies have provided valuable qualitative insights into GPT-4’s ability to produce compilable code ([Makatura et al., 2023](#bib.bib22)), our analysis using CADPrompt offers a concrete evaluation of each LLM’s CAD code generation capability.

CADCodeVerify demonstrates superior performance on more challenging data. 
Figure [4](#S6.F4) shows the compile rates for each feedback mechanism at the generation and refinement stages, using the difficulty and complexity splits of CADPrompt. For "Easy" data, the performance across all baselines is relatively similar. However, results on the "Hard" data underscore the effectiveness of CADCodeVerify, which is the only refinement approach that enhances the compile rate of object generation, achieving approximately a 9% increase at the Refine-1 stage. In contrast, 3D-Premise struggles to provide effective feedback for "Hard" data, resulting in a 20% drop in compile rate at Refine-1, bringing it down to 62%. Real-world data in design and manufacturing is likely to align more closely with the “Complex” and “Hard” data splits, underscoring the value of CADCode. Our findings underscore the value of CADCodeVerify in delivering feedback that can be applied to real-world product design.

CADCodeVerify generates model-agnostic feedback to improve 3D object generation.
Table [2](#S5.T2) presents the distance measure from the ground truth at the generation and refinement stages.
Since CodeLlama lacks multimodal capabilities, we employ GPT-4 to execute CADCodeVerify and generate refinement feedback.
Our results indicate that CADCodeVerify improves the quality of the generated object across all three LLMs/VLMs as measured by IoGT, Point Cloud distance and Hausdorff distance. CADCodeVerify also increases both GPT-4 and CodeLlama’s “compile rate” in producing compilable CAD code. This result highlights the model-agnostic nature of the multimodal “assess and reason” analysis induced by our CADCodeVerify refinement process, to universally provides actionable feedback for correcting object generation errors.

| Ablation Study | IoGT $\uparrow$ | PLC distances $\downarrow$ | Hausdorff dist. $\downarrow$ | Compile Rate $\uparrow$ | 
|---|---|---|---|---|
| Generated | 0.909 (0.062) | 0.156 (0.150) | 0.491 (0.348) | 96.5% | 
| Refine without images | 0.914 (0.058) | 0.153 (0.123) | 0.451 (0.321) | 96.0% | 
| Zero-shot QA generation | 0.919 (0.049) | 0.141 (0.112) | 0.471 (0.280) | 98.0% | 
| CADCodeVerify (Ours) | 0.919 (0.045) | 0.126 (0.122) | 0.444 (0.308) | 97.5% | 

CADCodeVerify outperforms 3D-Premise across VLMs.
In Table [2](#S5.T2), we quantitatively compare our CADCodeVerify approach to a refinement method proposed in prior work, 3D-Premise. Since 3D-Premise requires directly uploading an image of the generated object to the VLM, this approach cannot be applied to the unimodal CodeLlama model. For GPT-4 and Gemini, CADCodeVerify is shown to refine objects more accurately than 3D-Premise for objects in the CADPrompt dataset ($>7\%$ reduction in point cloud distance for GPT-4 and Gemini). This finding establishes CADCodeVerify as the new state-of-the-art for CAD code refinement. Next, we compare our proposed refinement approach to an upper benchmark that uses a geometric solver to provide parametric feedback on specific geometric differences relative to the target object, as per § [5](#S5).
Our results show that through CADCodeVerify, we can achieve comparable performance without requiring access to the target object, which is typically unavailable in real-world applications.

Ablation analysis. We conduct an ablation to evaluate the effectiveness of each independent component of CADCodeVerify (see Table [2](#S5.T2)). This analysis is performed using GPT-4 with a few-shot prompt on 100 randomly selected examples from CADPrompt. First, we test the effect of removing the few-shot example questions in the question-generation component (see Eq. [3](#S3.E3)). The results indicate that zero-shot QA generation increases the distance between the ground truth and refined 3D objects from $0.126$ to $0.141$ in Point Cloud distance and from $0.444$ to $0.471$ in Hausdorff distance. Our second ablation measures the impact of the reference images, $I_{ref}$, during the code refinement step of Eq. [3](#S3.E3). Excluding the reference images worsens the Point Cloud and Hausdorff distances from 0.126 and $0.444$ to $0.153$ and $0.451$, respectively, emphasizing the importance of the reference images.

| Model | Feedback Mechanism | IoGT $\uparrow$ | Point Cloud dist. $\downarrow$ | Hausdorff dist. $\downarrow$ | Compile Rate $\uparrow$ | 
|---|---|---|---|---|---|
| GPT-4: Few-shot | Generated | 0.930 (0.043) | 0.156 (0.138) | 0.495 (0.287) | 98.5% | 
|  | CADCodeVerify | 0.948 (0.036) | 0.137 (0.136) | 0.445 (0.302) | 98.5% | 
|  | Human-in-the-Loop | 0.944 (0.032) | 0.120 (0.140) | 0.397 (0.354) | 99.0% | 

Gold-Standard human feedback outperforms CADCodeVerify slightly. This experiment evaluates the performance of CADCodeVerify compared to a human-in-the-loop approach, where instead of using CADCodeVerify for code refinement, we provide gold standard language feedback which includes the exact changes that need to be made to the object. We performed this experiment on a randomly selected subset of 50 examples using the GPT-4 few-shot setting. The experiment involves two steps: (1) a human participant selects the image with the best viewing angle of the 3D object from four options (see Eq. [3](#S3.E3)), and (2) the human provides written feedback. The results indicate that the human-in-the-loop approach led to a slight improvement in Point Cloud distance and Hausdorff distance, with performance increasing from $0.137$ and $0.445$ to $0.120$ and $0.397$, respectively (see Table [4](#S6.T4)).
The result of the human-in-the-loop contextualizes the performance of CADCodeVerify with respect to a method which injects domain-expertise to provide the best possible feedback.
While CADCodeVerify makes significant strides in refining 3D objects, without any requiring domain expertise, some improvements are still needed to reach the level of a human expert.

Accuracy of generated answers.
In the Question-Answering phase, CADCodeVerify is prompted to respond with “Yes,” “No” or “Unclear,” in situations when there is insufficient information (See Figure [5](#S6.F5)). To evaluate the accuracy of these answers, we randomly selected a subset of 50 examples from the GPT-4 few-shot setting, then manually validated the answers for both refinement stages. The results indicate that CADCodeVerify provides correct answers with an accuracy of 64.6% for Refine 1 and 68.2% for Refine 2 (see Table [9](#A4.T9)). To reduce hallucinations from the LLMs, we instructed it to respond with "Unclear" whenever it lacked confidence in its answers. In future work, we aim to explore how LLMs can interpret 3D objects and investigate methods to teach LLMs to self-verify their generated responses.

## 7 Limitations

It is essential to recognize that Point Cloud distance and Hausdorff distance are noisy metrics, measuring only the spatial similarity between two 3D objects. While they provide a broad estimate of similarity, a more granular metric is needed to capture structural differences between objects. For instance, a desk and a desk with small gaps between the legs and surface might have a low distance measure, but these gaps represent critical logical or structural issues that should be captured in the evaluation. In future work, we plan to investigate evaluation methods for CAD code generation that incorporate logical design principles.

The quality of generated objects and the likelihood of successful code compilation are influenced by the user’s initial prompt. Due to the flexibility of natural language, the interpretation of 3D objects can vary, resulting in multiple valid but functionally different descriptions for the same object. For example, one could describe a desk could be described functionally as “Draw a desk with four legs,” or more geometrically as “Draw an object with a flat rectangular top supported by four long rectangular prisms at each corner”. In our approach, we incorporated review procedures to improve data quality, though it was not feasible to exhaustively explore all possible annotation methods. Future research could delve deeper into this prompt sensitivity and explore strategies for identifying the most effective prompts for specific VLMs.

## 8 Conclusion

In this work, we formally define a novel task, CAD code generation, wherein VLMs are employed to generate code for 3D parametric models. We compiled a novel CADPrompt dataset, comprising 200 3D objects paired with corresponding language descriptions and Python code. Next, we introduce a novel approach for code refinement within CAD code generation, called CADCodeVerify, which enables a VLM to validate and correct its generated object to address any errors in the output. We compare CADCodeVerify to two other relevant approaches for code refinement in CAD code generation, highlighting the strengths and limitations of each method. Our approach represents a substantial improvement over previous CAD code generation methods, which primarily relied on manual human feedback through language interactions with VLMs.

## 9 Acknowledgment

This work was supported by the National Science Foundation under grant number CMMI-2229260. We extend our gratitude to Jamie Adams, a CAD design expert, for annotating our dataset using Python code.

## References

- Achlioptas et al. (2018)
Panos Achlioptas, Olga Diamanti, Ioannis Mitliagkas, and Leonidas Guibas.
Learning representations and generative models for 3d point clouds.
In *International conference on machine learning*, pp.  40–49. PMLR, 2018.
- Alrashedy et al. (2024)
Kamel Alrashedy, Vincent J. Hellendoorn, and Alessandro Orso.
Learning defect prediction from unrealistic data.
*Proceedings of the IEEE International Conference on Software Analysis, Evolution and Reengineering*, 2024.
- Beauchemin et al. (1998)
Mario Beauchemin, Keith P. B. Thomson, and Geoffrey Edwards.
On the hausdorff distance used for the evaluation of segmentation results.
*Canadian Journal of Remote Sensing*, 24:3–8, 1998.
URL [https://api.semanticscholar.org/CorpusID:13813367](https://api.semanticscholar.org/CorpusID:13813367).
- Besl & McKay (1992)
Paul J Besl and Neil D McKay.
Method for registration of 3-d shapes.
In *Sensor fusion IV: control paradigms and data structures*, volume 1611, pp.  586–606. Spie, 1992.
- Brown et al. (2020) Tom B. Brown, Benjamin Mann, Nick Ryder, Melanie Subbiah, Jared Kaplan, Prafulla Dhariwal, Arvind Neelakantan, Pranav Shyam Girish Sastry, Amanda Askell, Sandhini Agarwa, l Ariel Herbert-Voss, Gretchen Krueger, Tom Henighan, Rewon Child, Aditya Ramesh, Daniel M. Ziegler, Clemens Winter Jeffrey Wu, Christopher Hesse, Mark Chen, Eric Sigler, Mateusz Litwin, Scott Gray, Benjamin Chess, Jack Clark, Christopher Berner, Sam McCandlish, Alec Radford, Ilya Sutskever, and Dario Amodei. Language models are few-shot learners. 2020. doi: 877-1901.
- Chen et al. (2023a)
Hailin Chen, Amrita Saha, Steven Hoi, and Shafiq Joty.
Personalised distillation: Empowering open-sourced llms with adaptive learning for code generation.
*arXiv preprint arXiv:2310.18628*, 2023a.
- Chen et al. (2023b) Xinyun Chen, Maxwell Lin, Nathanael Schärli, and Denny Zhou. Teaching large language models to self-debug. 2023b.
- Flavell (2011)
Lance Flavell.
*Beginning blender: open source 3d modeling, animation, and game design*.
Apress, 2011.
- Gadelha et al. (2018)
Matheus Gadelha, Rui Wang, and Subhransu Maji.
Multiresolution tree networks for 3d point cloud processing.
In *Proceedings of the European Conference on Computer Vision (ECCV)*, pp.  103–118, 2018.
- Goodfellow et al. (2014)
Ian Goodfellow, Jean Pouget-Abadie, Mehdi Mirza, Bing Xu, David Warde-Farley, Sherjil Ozair, Aaron Courville, and Yoshua Bengio.
Generative adversarial nets.
*Advances in neural information processing systems*, 27, 2014.
- Guo et al. (2023)
Ziyu Guo, Renrui Zhang, Xiangyang Zhu, Yiwen Tang, Xianzheng Ma, Jiaming Han, Kexin Chen, Peng Gao, Xianzhi Li, Hongsheng Li, et al.
Point-bind & point-llm: Aligning point cloud with multi-modality for 3d understanding, generation, and instruction following.
*arXiv preprint arXiv:2309.00615*, 2023.
- Ho et al. (2020)
Jonathan Ho, Ajay Jain, and Pieter Abbeel.
Denoising diffusion probabilistic models.
*Advances in neural information processing systems*, 33:6840–6851, 2020.
- Hong et al. (2023)
Yining Hong, Haoyu Zhen, Peihao Chen, Shuhong Zheng, Yilun Du, Zhenfang Chen, and Chuang Gan.
3d-llm: Injecting the 3d world into large language models.
*arXiv preprint arXiv:2307.12981*, 2023.
- Kingma & Welling (2013)
Diederik P Kingma and Max Welling.
Auto-encoding variational bayes.
*arXiv preprint arXiv:1312.6114*, 2013.
- Kodnongbua et al. (2023) Milin Kodnongbua, Benjamin T Jones, Maaz Bin Safeer Ahmad, Vladimir G Kim, and Adriana Schulz. Reparamcad: Zero-shot cad program re-parameterization for interactive manipulation. 2023.
- Koo et al. (2023)
Juil Koo, Seungwoo Yoo, Minh Hieu Nguyen, and Minhyuk Sung.
Salad: Part-level latent diffusion for 3d shape generation and manipulation.
In *Proceedings of the IEEE/CVF International Conference on Computer Vision*, pp.  14441–14451, 2023.
- Kumar et al. (2023)
Sachin Kumar, T Gopi, N Harikeerthana, Munish Kumar Gupta, Vidit Gaur, Grzegorz M Krolczyk, and ChuanSong Wu.
Machine learning techniques in additive manufacturing: a state of the art review on design, processes and production control.
*Journal of Intelligent Manufacturing*, 34(1):21–55, 2023.
- Li et al. (2023a)
Junnan Li, Dongxu Li, Silvio Savarese, and Steven Hoi.
Blip-2: Bootstrapping language-image pre-training with frozen image encoders and large language models.
*arXiv preprint arXiv:2301.12597*, 2023a.
- Li et al. (2023b)
Muheng Li, Yueqi Duan, Jie Zhou, and Jiwen Lu.
Diffusion-sdf: Text-to-shape via voxelized diffusion.
In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition*, pp.  12642–12651, 2023b.
- Liu et al. (2023)
Haotian Liu, Chunyuan Li, Qingyang Wu, and Yong Jae Lee.
Visual instruction tuning.
*arXiv preprint arXiv:2304.08485*, 2023.
- Madaan et al. (2023)
Aman Madaan, Niket Tandon, Prakhar Gupta, Skyler Hallinan, Luyu Gao, Sarah Wiegreffe, Uri Alon, Nouha Dziri, Shrimai Prabhumoye, Yiming Yang, et al.
Self-refine: Iterative refinement with self-feedback.
*arXiv preprint arXiv:2303.17651*, 2023.
- Makatura et al. (2023)
Liane Makatura, Michael Foshey, Bohan Wang, Felix HähnLein, Pingchuan Ma, Bolei Deng, Megan Tjandrasuwita, Andrew Spielberg, Crystal Elaine Owens, Peter Yichen Chen, et al.
How can large language models help humans in design and manufacturing?
*arXiv preprint arXiv:2307.14377*, 2023.
- Nelson et al. (2023)
Matt D Nelson, Brady L Goenner, and Bruce K Gale.
Utilizing chatgpt to assist cad design for microfluidic devices.
*Lab on a Chip*, 23(17):3778–3784, 2023.
- Poesia et al. (2022)
Gabriel Poesia, Oleksandr Polozov, Vu Le, Ashish Tiwari, Gustavo Soares, Christopher Meek, and Sumit Gulwani.
Synchromesh: Reliable code generation from pre-trained language models.
*arXiv preprint arXiv:2201.11227*, 2022.
- Radford et al. (2021)
Alec Radford, Jong Wook Kim, Chris Hallacy, Aditya Ramesh, Gabriel Goh, Sandhini Agarwal, Girish Sastry, Amanda Askell, Pamela Mishkin, Jack Clark, et al.
Learning transferable visual models from natural language supervision.
In *International conference on machine learning*, pp.  8748–8763. PMLR, 2021.
- Rajkumar et al. (2022)
Nitarshan Rajkumar, Raymond Li, and Dzmitry Bahdanau.
Evaluating the text-to-sql capabilities of large language models.
*arXiv preprint arXiv:2204.00498*, 2022.
- Riegel et al. (2016)
Juergen Riegel, Werner Mayer, and Yorik van Havre.
Freecad.
*Freecadspec2002. pdf*, 2016.
- Rozière et al. (2023) Baptiste Rozière, Jonas Gehring, Fabian Gloeckle, Sten Sootla, Itai Gat, Xiaoqing Ellen Tan, Yossi Adi, Jingyu Liu, Tal Remez, Jérémy Rapin, Artyom Kozhevnikov, Ivan Evtimov, Joanna Bitton, Manish Bhatt, Cristian Canton Ferrer, Aaron Grattafiori, Wenhan Xiong, Alexandre Défossez, Jade Copet, Faisal Azhar, Hugo Touvron, Louis Martin, Nicolas Usunier, Thomas Scialom, and Gabriel Synnaeve. Code llama: Open foundation models for code. 2023.
- Sarcar et al. (2008)
MMM Sarcar, K Mallikarjuna Rao, and K Lalit Narayan.
*Computer aided design and manufacturing*.
PHI Learning Pvt. Ltd., 2008.
- Svyatkovskiy et al. (2020)
Alexey Svyatkovskiy, Shao Kun Deng, Shengyu Fu, and Neel Sundaresan.
Intellicode compose: Code generation using transformer.
In *Proceedings of the 28th ACM Joint Meeting on European Software Engineering Conference and Symposium on the Foundations of Software Engineering*, pp.  1433–1443, 2020.
- Wei et al. (2022)
Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, Fei Xia, Ed Chi, Quoc V Le, Denny Zhou, et al.
Chain-of-thought prompting elicits reasoning in large language models.
*Advances in neural information processing systems*, 35:24824–24837, 2022.
- Welleck et al. (2022)
Sean Welleck, Ximing Lu, Peter West, Faeze Brahman, Tianxiao Shen, Daniel Khashabi, and Yejin Choi.
Generating sequences by learning to self-correct.
*arXiv preprint arXiv:2211.00053*, 2022.
- Wu et al. (2021)
Rundi Wu, Chang Xiao, and Changxi Zheng.
Deepcad: A deep generative network for computer-aided design models.
In *Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)*, pp.  6772–6782, October 2021.
- Wu et al. (2015)
Zhirong Wu, Shuran Song, Aditya Khosla, Fisher Yu, Linguang Zhang, Xiaoou Tang, and Jianxiong Xiao.
3d shapenets: A deep representation for volumetric shapes.
In *Proceedings of the IEEE conference on computer vision and pattern recognition*, pp.  1912–1920, 2015.
- Xu et al. (2023)
Runsen Xu, Xiaolong Wang, Tai Wang, Yilun Chen, Jiangmiao Pang, and Dahua Lin.
Pointllm: Empowering large language models to understand point clouds.
*arXiv preprint arXiv:2308.16911*, 2023.
- Xue et al. (2023)
Le Xue, Mingfei Gao, Chen Xing, Roberto Martín-Martín, Jiajun Wu, Caiming Xiong, Ran Xu, Juan Carlos Niebles, and Silvio Savarese.
Ulip: Learning a unified representation of language, images, and point clouds for 3d understanding.
In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition*, pp.  1179–1189, 2023.
- Yan et al. (2024)
Xiaoliang Yan, Reed Williams, Elena Arvanitis, and Shreyes Melkote.
Deep learning-based semantic segmentation of machinable volumes for cyber manufacturing service.
*Journal of Manufacturing Systems*, 72:16–25, 2024.
ISSN 0278-6125.
doi: https://doi.org/10.1016/j.jmsy.2023.11.005.
URL [https://www.sciencedirect.com/science/article/pii/S0278612523002285](https://www.sciencedirect.com/science/article/pii/S0278612523002285).
- Yang et al. (2019)
Guandao Yang, Xun Huang, Zekun Hao, Ming-Yu Liu, Serge Belongie, and Bharath Hariharan.
Pointflow: 3d point cloud generation with continuous normalizing flows.
In *Proceedings of the IEEE/CVF international conference on computer vision*, pp.  4541–4550, 2019.
- Yarwood (2013)
Alf Yarwood.
*Introduction to AutoCAD 2004*.
Routledge, 2013.
- Yu et al. (2022)
Xumin Yu, Lulu Tang, Yongming Rao, Tiejun Huang, Jie Zhou, and Jiwen Lu.
Point-bert: Pre-training 3d point cloud transformers with masked point modeling.
In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition*, pp.  19313–19322, 2022.
- Yuan et al. (2024)
Zeqing Yuan, Haoxuan Lan, Qiang Zou, and Junbo Zhao.
3d-premise: Can large language models generate 3d shapes with sharp features and parametric control?
*arXiv preprint arXiv:2401.06437*, 2024.
- Zeng et al. (2022)
Xiaohui Zeng, Arash Vahdat, Francis Williams, Zan Gojcic, Or Litany, Sanja Fidler, and Karsten Kreis.
Lion: Latent point diffusion models for 3d shape generation.
*arXiv preprint arXiv:2210.06978*, 2022.
- Zeng et al. (2023)
Yihan Zeng, Chenhan Jiang, Jiageng Mao, Jianhua Han, Chaoqiang Ye, Qingqiu Huang, Dit-Yan Yeung, Zhen Yang, Xiaodan Liang, and Hang Xu.
Clip2: Contrastive language-image-point pretraining from real-world point cloud data.
In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition*, pp.  15244–15253, 2023.
- Zheng et al. (2023)
Shen Zheng, Jinqian Pan, Changjie Lu, and Gaurav Gupta.
Pointnorm: Dual normalization is all you need for point cloud analysis.
In *2023 International Joint Conference on Neural Networks (IJCNN)*, pp.  1–8. IEEE, 2023.

## Appendix A Ethics Discussion

As our approach utilizes VLMs, we need to be cognizant of the potential pitfalls of utilizing these approaches. VLMs are capable of hallucinations to produce context that is unrelated or unhelpful to the desired context. These hallucinations may also include harmful propagation of the inherent stereotypes within the datasets utilized to train these models. While these concerns are important to note for any VLM-based approach, the potential downstream impact on users via our approach is minimal. Since our approach is employed to produce 3D objects, there is limited harm which may be incurred by any potential hallucinations via our approach. However, a malicious user may choose to leverage our method to generate a 3D object of a weapon or harmful item such as guns, knives, etc. While there are many steps between the process of generating a design and procuring the item, we encourage readers to exercise caution in identifying and reporting any misuse of this approach.

## Appendix B Additional Methodology Details

### B.1 Why CADQuery?

CADQuery is one of several open-source CAD scripting languages, alongside tools like FreeCAD and OpenSCAD. Previous work has primarily used OpenSCAD for CAD code generation. However, we chose to use CADQuery as our parametric CAD programming language instead of OpenSCAD, which has been the dominant language for generating 3D objects. Our decision to switch to CADQuery was based on two key reasons: (1) CADQuery is built in Python, making it more suitable for LLM-generated code, given the vast amount of Python code available online. (2) CADQuery’s "design-intent" approach allows it to generate more concise code for complex objects compared to OpenSCAD.

### B.2 Geometric Solver Verbalization

As an intermediate step, we utilize an LLM to verbalize this feedback, offering detailed insights into how the generated design $d_{g}$ differs from the ground truth design $d_{gt}$. Verbalization has been demonstrated to enhance the model’s understanding and response accuracy ([Madaan et al., 2023](#bib.bib21)).

### B.3 Experimental Parameters

We performed the experiments using GPT-4 ("gpt-v4") via the OpenAI API and Gemini ("gemini-1.5-flash-latest") through the Google API, with the temperature set to 0 for code generation and refinement. In cases where the generated code had bugs or failed to compile, we resubmitted both the code and the compiler error message to the model, adjusting the temperature to 1. For CodeLlama B70, we utilized the Replicate API<sup>2</sup><sup>2</sup>
              2
              
              
              
              
              
              
              
            https://replicate.com/, setting the temperature to 0.8 for code generation, refinement, and bug fixing. Other hyperparameters, such as top\_k = 10, top\_p = 0.9, and repeat\_penalty = 1.1, were kept at their default values. The total cost for running the experiments was approximately $1000: $450 for GPT-4, $5 for Gemini, and $150 for CodeLlama. Experiments were conducted from 06 JAN to 15 FEB, 2024, and May 15 to August 15, 2024. In all our experiments, we set the number of refinements to 2, as no improvement was observed beyond the second refinement. This setting is consistent with prior work on refinement for code generation ([Madaan et al., 2023](#bib.bib21); [Chen et al., 2023a](#bib.bib6)).

To compute distance measures, we converted the generated STL files into point clouds rendered with 1000 points. We used the Open3D and Pandas libraries to calculate the Point Cloud Distance.

### B.4 Few-Shot Prompt

We design a few-shot prompt to enable VLMs to adeptly perform CAD code generation. The prompt, $p\sim y_{1}\oplus y_{2}\ldots\oplus y_{k},$ where the $y$ is CAD code and is comprised of a set of $k$ examples. We can formulate the few shot learning as $P\sim\{(y_{i})\}_{i=1}^{k}$. Each example, $(y_{i})$ is sourced from a memory of code samples, $D$, collected from the CADQuery documentation with a total of 40 examples. We include a text-description of the object or additional comments describing the code, in each code snippet, if it is available in the documentation.

### B.5 Geometric solver feedback

An example of the geometric solver’s feedback for both generated and ground truth 3D objects is shown in Figure [6](#A2.F6).

## Appendix C Qualitative Analysis

We conduct a qualitative analysis on the outputs of CADCodeVerify on a randomly selected set of 50 examples to provide further insights for two salient questions: (1) What types of feedback does CADCodeVerify generate? (2) What kinds of errors are present in the generated 3D objects?

### C.1 Types of feedback generated by CADCodeVerify.

The feedback produced by CADCodeVerify is designed to enhance LLMs in refining the generated 3D objects. To understand the nature of the feedback generated by CADCodeVerify, we conducted a qualitative analysis and manually categorized the feedback into three main types: (i) Structural Feedback: the feedback is to correct the structure of the object (e.g., “make cylindrical or adjust corner shape); (ii) Dimensional Feedback: the feedback is an instructions related to size and scale of objects (e.g., increase height and reduce width); and (iii) Positional Feedback: the feedback focuses on the alignment of the objects (e.g., center object and align with base). As illustrated in Figure [7](#A3.F7), the percentage of Structural Feedback for generated objects starts at 52.0% in Refine 1 and decreases to 38.0% in Refine 2, demonstrating CADCodeVerify’ ability to correct structural errors in the generated 3D objects. Meanwhile, Dimensional Feedback increases from 20% to 26%, likely due to some previously resolved structural errors being recategorized as dimensional issues. In future work, we aim to explore the impact of feedback types and investigate the extent to which LLMs can refine objects based on the specific type of feedback provided.

### C.2 Errors Analysis

We conduct an in-depth analysis to categorize the types of errors present in the generated 3D objects and evaluate how much CADCodeVerify improves these objects in terms of Point Cloud distance. Following the approach in ([Yuan et al., 2024](#bib.bib41)), we identified five types of errors: (i) Structural Configuration Error: errors where the structure of the 3D object is incorrectly arranged; (ii) Spatial Precision Error: a minor error related to spatial parameters (e.g., height, width, and volume); (iii) Logical Error: implausible configurations of 3D objects that do not resemble real-world contexts; (iv) Correct: objects without errors; and (v) Failure Rate: objects that failed to generate due to a compile error. To identify these errors, three annotators independently categorized them, with the final annotation determined by majority vote. Figure [8](#A3.F8) illustrates the findings: a pie chart shows that the largest proportion of errors $48\%$ are due to Structural Configuration Errors, followed by Logical Errors at $18\%$. Additionally, a bar graph compares the Point Cloud distance for generated and refined 3D objects across each error type, highlighting the improvements achieved by CADCodeVerify.

## Appendix D All the results

[2](#S5.T2)reports the Best Refine results. The \* symbol indicates that the geometric solver accesses the ground truth to compute the geometric differences between the ground truth and the generated 3D object.

| Model | Feedback Mechanism | Iterations | IoGT $\uparrow$ | Point Cloud dist. $\downarrow$ | Hausdorff dist. $\downarrow$ | Compile Rate $\uparrow$ | 
|---|---|---|---|---|---|---|
| GPT-4: Zero-shot | Generated | – | 0.935 (0.043) | 0.153 (0.146) | 0.484 (0.405) | 92.0% | 
|  | 3D-Premise | Refine\_1 | 0.934 (0.035) | 0.164 (0.154) | 0.478 (0.383) | 91.5% | 
|  |  | Refine\_2 | 0.935 (0.037) | 0.170 (0.171) | 0.493 (0.436) | 89.5% | 
|  |  | Best Refine | 0.939 (0.034) | 0.150 (0.143) | 0.440 (0.372) | 91.5% | 
|  | CADCodeVerify (Ours) | Refine\_1 | 0.936 (0.032) | 0.146 (0.134) | 0.491 (0.362) | 94.0% | 
|  |  | Refine\_2 | 0.936 (0.039) | 0.159 (0.151) | 0.497 (0.389) | 93.5% | 
|  |  | Best Refine | 0.941 (0.034) | 0.132 (0.137) | 0.455 (0.354) | 94.0% | 
|  | Geometric solver\* | Refine\_1 | 0.939 (0.039) | 0.119 (0.170) | 0.427 (0.470) | 91.5% | 
|  |  | Refine\_2 | 0.940 (0.047) | 0.125 (0.172) | 0.439 (0.457) | 91.0% | 
|  |  | Best Refine | 0.943 (0.037) | 0.102 (0.159) | 0.378 (0.434) | 91.5% | 
| GPT-4: Few-shot | Generated | – | 0.939 (0.030) | 0.155 (0.140) | 0.494 (0.368) | 96.0% | 
|  | 3D-Premise | Refine\_1 | 0.937 (0.032) | 0.156 (0.176) | 0.486 (0.424) | 91.0% | 
|  |  | Refine\_2 | 0.939 (0.039) | 0.154 (0.192) | 0.467 (0.414) | 88.5% | 
|  |  | Best Refine | 0.942 (0.033) | 0.137 (0.155) | 0.446 (0.396) | 91.0% | 
|  | CADCodeVerify (Ours) | Refine\_1 | 0.941 (0.030) | 0.147 (0.148) | 0.470 (0.378) | 96.5% | 
|  |  | Refine\_2 | 0.941 (0.028) | 0.137 (0.139) | 0.460 (0.365) | 95.5% | 
|  |  | Best Refine | 0.944 (0.028) | 0.127 (0.135) | 0.419 (0.356) | 96.5% | 
|  | Geometric solver\* | Refine\_1 | 0.938 (0.037) | 0.120 (0.162) | 0.429 (0.436) | 95.5% | 
|  |  | Refine\_2 | 0.941 (0.043) | 0.110 (0.162) | 0.432 (0.448) | 94.5% | 
|  |  | Best Refine | 0.944 (0.031) | 0.103 (0.152) | 0.399 (0.433) | 95.5% | 

[2](#S5.T2)reports the Best Refine results. The \* symbol indicates that the geometric solver accesses the ground truth to compute the geometric differences between the ground truth and the generated 3D object.

| Model | Feedback Mechanism | Iterations | IoGT $\uparrow$ | Point Cloud dist. $\downarrow$ | Hausdorff dist. $\downarrow$ | Compile Rate $\uparrow$ | 
|---|---|---|---|---|---|---|
| Gemini: Zero-shot | Generated | – | 0.905 (0.088) | 0.159 (0.180) | 0.531 (0.451) | 85.0% | 
|  | 3D-Premise | Refine\_1 | 0.903 (0.083) | 0.167 (0.192) | 0.541 (0.431) | 83.5% | 
|  |  | Refine\_2 | 0.906 (0.082) | 0.163 (0.190) | 0.548 (0.440) | 83.5% | 
|  |  | Best Refine | 0.911 (0.079) | 0.150 (0.180) | 0.496 (0.431) | 83.5% | 
|  | CADCodeVerify (Ours) | Refine\_1 | 0.909 (0.091) | 0.162 (0.188) | 0.527 (0.479) | 84.5% | 
|  |  | Refine\_2 | 0.906 (0.092) | 0.152 (0.170) | 0.529 (0.392) | 84.5% | 
|  |  | Best Refine | 0.914 (0.082) | 0.138 (0.165) | 0.497 (0.384) | 84.5% | 
|  | Geometric solver\* | Refine\_1 | 0.907 (0.083) | 0.146 (0.220) | 0.479 (0.523) | 83.5% | 
|  |  | Refine\_2 | 0.910 (0.085) | 0.139 (0.203) | 0.468 (0.499) | 82.5% | 
|  |  | Best Refine | 0.917 (0.070) | 0.113 (0.188) | 0.416 (0.458) | 83.5% | 
| Gemini: Few-shot | Generated | – | 0.933 (0.061) | 0.171 (0.174) | 0.521 (0.426) | 85.0% | 
|  | 3D-Premise | Refine\_1 | 0.934 (0.067) | 0.180 (0.193) | 0.555 (0.472) | 81.5% | 
|  |  | Refine\_2 | 0.935 (0.063) | 0.182 (0.237) | 0.576 (0.480) | 81.0% | 
|  |  | Best Refine | 0.939 (0.070) | 0.169 (0.184) | 0.521 (0.516) | 81.5% | 
|  | CADCodeVerify (Ours) | Refine\_1 | 0.935 (0.060) | 0.166 (0.173) | 0.541 (0.408) | 85.0% | 
|  |  | Refine\_2 | 0.932 (0.062) | 0.178 (0.187) | 0.543 (0.413) | 83.0% | 
|  |  | Best Refine | 0.939 (0.052) | 0.147 (0.160) | 0.492 (0.358) | 85.0% | 
|  | Geometric solver\* | Refine\_1 | 0.938 (0.067) | 0.124 (0.193) | 0.433 (0.452) | 84.5% | 
|  |  | Refine\_2 | 0.937 (0.064) | 0.124 (0.208) | 0.432 (0.537) | 82.5% | 
|  |  | Best Refine | 0.944 (0.060) | 0.104 (0.146) | 0.386 (0.470) | 84.5% | 

[2](#S5.T2)reports the Best Refine results. The \* symbol indicates that the geometric solver accesses the ground truth to compute the geometric differences between the ground truth and the generated 3D object.

| Model | Feedback Mechanism | Iterations | IoGT $\uparrow$ | Point Cloud dist. $\downarrow$ | Hausdorff dist. $\downarrow$ | Compile Rate $\uparrow$ | 
|---|---|---|---|---|---|---|
| Zero-shot CodeLlama | Generated | – | 0.92 (0.943) | 0.237 (1.591) | 0.731 (1.270) | 64.5% | 
|  | CADCodeVerify (Ours) | Refine\_1 | 0.928 (0.949) | 0.223 (1.590) | 0.685 (1.281) | 70.0% | 
|  |  | Refine\_2 | 0.000 (0.939) | 1.730 (1.553) | 1.730 (1.168) | 47.0% | 
|  |  | Best Refine | 0.930 (0.955) | 0.211 (1.599) | 0.641 (1.309) | 70.0% | 
|  | Geometric solver | Refine\_1 | 0.888 (0.939) | 0.286 (1.590) | 0.794 (1.250) | 55.5% | 
|  |  | Refine\_2 | 0.000 (0.915) | 1.730 (1.477) | 1.730 (0.946) | 30.5% | 
|  |  | Best Refine | 0.888 (0.941) | 0.280 (1.595) | 0.823 (1.258) | 55.5% | 
| Few-shot CodeLlama | Generated | – | 0.927 (0.949) | 0.224 (1.597) | 0.657 (1.294) | 67.0% | 
|  | CADCodeVerify (Ours) | Refine\_1 | 0.928 (0.950) | 0.212 (1.608) | 0.630 (1.324) | 73.5% | 
|  |  | Refine\_2 | 0.924 (0.946) | 0.260 (1.591) | 0.714 (1.290) | 65.0% | 
|  |  | Best Refine | 0.935 (0.957) | 0.185 (1.620) | 0.582 (1.366) | 73.5% | 
|  | Geometric solver | Refine\_1 | 0.903 (0.948) | 0.250 (1.604) | 0.765 (1.298) | 60.5% | 
|  |  | Refine\_2 | 0.000 (0.889) | 1.730 (1.474) | 1.730 (1.018) | 31.0% | 
|  |  | Best Refine | 0.906 (0.949) | 0.239 (1.606) | 0.727 (1.301) | 60.5% | 

[4.3](#S4.SS3). The results are reported using the median and interquartile range (IQR). The \* symbol indicates that the geometric solver accesses the ground truth to compute the geometric differences between the ground truth and the generated 3D object.

| Complexity | Feedback Mechanism | IoGT $\uparrow$ | PLC distances $\downarrow$ | Hausdorff dist. $\downarrow$ | Compile Rate $\uparrow$ | 
|---|---|---|---|---|---|
| Simple | Generated | 0.941 (0.017) | 0.168 (0.174) | 0.373 (0.322) | 100.0% | 
|  | 3D-Premise | 0.943 (0.018) | 0.114 (0.112) | 0.310 (0.298) | 100.0% | 
|  | CADCodeVerify (Ours) | 0.944 (0.026) | 0.119 (0.144) | 0.329 (0.291) | 100.0% | 
| \[2pt/2pt\] | Geometric solver\* | 0.953 (0.021) | 0.035 (0.075) | 0.081 (0.336) | 100.0% | 
| Moderate Complex | Generated | 0.936 (0.052) | 0.146 (0.109) | 0.465 (0.392) | 97.4% | 
|  | 3D-Premise | 0.942 (0.047) | 0.102 (0.107) | 0.341 (0.331) | 100.0% | 
|  | CADCodeVerify (Ours) | 0.943 (0.035) | 0.114 (0.124) | 0.416 (0.332) | 97.4% | 
| \[2pt/2pt\] | Geometric solver\* | 0.937 (0.049) | 0.085 (0.082) | 0.311 (0.319) | 97.4% | 
| Complex | Generated | 0.938 (0.024) | 0.157 (0.184) | 0.504 (0.387) | 94.3% | 
|  | 3D-Premise | 0.939 (0.029) | 0.154 (0.228) | 0.469 (0.427) | 87.4% | 
|  | CADCodeVerify (Ours) | 0.942 (0.022) | 0.114 (0.133) | 0.412 (0.297) | 96.6% | 
| \[2pt/2pt\] | Geometric solver\* | 0.946 (0.027) | 0.110 (0.159) | 0.429 (0.447) | 94.3% | 
| Very Complex | Generated | 0.941 (0.038) | 0.165 (0.140) | 0.541 (0.273) | 96.5% | 
|  | 3D-Premise | 0.946 (0.030) | 0.156 (0.198) | 0.498 (0.478) | 87.7% | 
|  | CADCodeVerify (Ours) | 0.954 (0.039) | 0.144 (0.123) | 0.475 (0.359) | 94.7% | 
| \[2pt/2pt\] | Geometric solver\* | 0.943 (0.047) | 0.114 (0.152) | 0.465 (0.330) | 94.7% | 

| Answers | Refine 1 | Refine 2 | Description | 
| Total answers | 219 | 176 | Total number of responses evaluated | 
| Correct answers | 64.6% | 68.2% | We evaluate each answer as either “Yes” or “No” and calculate the percentage of these responses, including incorrect and “Unclear” answers. For Refine 1: Out of 214 answers labeled as “Yes” or “No,” only 19 were incorrect, resulting in an accuracy rate of 91%. For Refine 2: Out of 176 answers labeled as “Yes” or “No,” 22 were incorrect, yielding an accuracy rate of 87.5%. | 
| Incorrect answers | 8.8% | 12.5% | The percentage of incorrect answers where the CADCodeVerify response was "Yes" or "No," but the answer was incorrect. | 
| Answers with “Unclear” | 26.6% | 19.3% | To minimize hallucinations from the LLM, we instructed it to respond with "Unclear" when it lacked confidence in its answer. Any response labeled as "Unclear" was sent back to the LLM during the refinement phase for further evaluation. |
