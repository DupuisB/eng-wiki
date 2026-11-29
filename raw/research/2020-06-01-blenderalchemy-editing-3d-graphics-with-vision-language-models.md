---
title: 'BlenderAlchemy: Editing 3D Graphics with Vision-Language Models'
url: https://arxiv.org/html/2404.17672
published_at: '2020-06-01'
fetched_at: '2026-11-29T21:02:59.416716+00:00'
tier: 1
research_tag: 3d-design
---

# BlenderAlchemy: Editing 3D Graphics with Vision-Language Models

###### Abstract

Graphics design is important for various applications, including movie production and game design. To create a high-quality scene, designers usually need to spend hours in software like Blender, in which they might need to interleave and repeat operations, such as connecting material nodes, hundreds of times. Moreover, slightly different design goals may require completely different sequences, making automation difficult. In this paper, we propose a system that leverages Vision-Language Models (VLMs), like GPT-4V, to intelligently search the design action space to arrive at an answer that can satisfy a user’s intent. Specifically, we design a vision-based edit generator and state evaluator to work together to find the correct sequence of actions to achieve the goal. Inspired by the role of visual imagination in the human design process, we supplement the visual reasoning capabilities of VLMs with ‘‘imagined’’ reference images from image-generation models, providing visual grounding of abstract language descriptions. In this paper, we provide empirical evidence suggesting our system can produce simple but tedious Blender editing sequences for tasks such as editing procedural materials and geometry from text and/or reference images, as well as adjusting lighting configurations for product renderings in complex scenes. <sup>1</sup><sup>1</sup>
          1
          
          
          
          
          
          
          
        For project website and code, please go to: [https://ianhuang0630.github.io/BlenderAlchemyWeb/](https://ianhuang0630.github.io/BlenderAlchemyWeb/)

## 1 Introduction

To produce the compelling graphics content we see in movies or video games, 3D artists usually need to spend hours in software like Blender to find appropriate surface materials, object placements, and lighting arrangements. These operations require the artist to create a mental picture of the target, experiment with different parameters, and visually examine whether their edits get closer to the end goal. One can imagine automating these processes by converting language or visual descriptions of user intent into edits that achieve a design goal. Such a system can improve the productivity of millions of 3D designers and impact various industries that depend on 3D graphic design.

Graphic design is very challenging because even a small design goal requires performing a variety of different tasks.
For instance, modeling of a game environment requires the 3D artist to cycle between performing modeling, material design, texture painting, animation, lighting, and scene composition.
Prior attempts usually focus on specific editing tasks, like material synthesis \[[12](#bib.bib12), [66](#bib.bib66)\].
While these approaches show promising performance in the tasks they are designed for, it is non-trivial to combine these task-specific methods to satisfy an intended design goal.
An alternative is to leverage Large Language Models (LLMs) \[[31](#bib.bib31), [49](#bib.bib49), [26](#bib.bib26)\] to digest user intent and suggest design actions by proposing intelligent combination of existing task-specific tools \[[40](#bib.bib40)\] or predicting edits to programs step-by-step \[[53](#bib.bib53), [61](#bib.bib61)\].
While LLMs have excellent abilities to understand user intentions and suggest sequences of actions to satisfy them, applying LLMs to graphical design remains challenging largely because language cannot capture the visual consequences of actions performed in software like Blender.

One promising alternative is to leverage vision language models (VLM), such as LLaVA \[[27](#bib.bib27)\], GPT-4V \[[32](#bib.bib32)\], Gemini \[[48](#bib.bib48)\], and DallE-3 \[[11](#bib.bib11)\].
These VLMs have shown to be highly capable of understanding detailed visual information \[[60](#bib.bib60), [63](#bib.bib63), [62](#bib.bib62), [17](#bib.bib17)\] and generating compelling images \[[11](#bib.bib11)\].
We posit that these VLMs can be leveraged to complete different kinds of design tasks within the Blender design environment, like editing materials, geometry and lighting setups.

In this paper, we provide a proof-of-concept system using the vision foundation model GPT-4V to generate and edit programs that modify the state of a Blender workspace to satisfy a user intention.
Specifically, we first initialize the state of a workspace within Blender.
The Blender state is parameterized as a short Python program, and a base Blender file.
The user will then input a text description and potentially a reference image to communicate the desirable design outcome.
The system is tasked to edit the program so that, when executed on the base Blender file, the rendered image can satisfy the user’s intention.
Figure [1](#S1.F1) provides an illustration of the problem setup.

Naively applying VLMs to this editing setting gives rise to many failure cases, possibly due to the fact that out-of-the-box VLMs have a poor understanding of the visual consequences of Blender program edits.
To counter this, we propose a visually-guided program search procedure that combines a vision-aware edit generator and a visual state evaluator to iteratively search for a suitable program edit (Figure [2](#S1.F2)).
Inspired by the human design process, our system performs guided trial-and-error, capped by some computation budget.
Within each iteration, the visual program generator will propose several possible edits on the current program.
These edits will be applied and executed in Blender to produce a rendered image.
These rendered images will be provided to visual evaluator, which will select the best renders via pairwise comparison by assessing which choice better satisfies the design goal specified by text and reference image.
The program achieving the best render will replace the current program as a starting point for the visual program generator.
This iterative search process, however, has very low success rate because of the sparsity of correct program edits in the vast program space.
To improve the success rate, we further propose two techniques.
First, when the proposed program of the new iteration does not contain a viable candidate, we revert to the best candidate of the prior program.
This reversion mechanism make sure the search procedure will not diverge when facing a batch of bad edit candidates.
Second, to facilitate our visual evaluator and generator to better understand user intent, we leverage the “visual imagination” of text-to-image generative model to imagine a reference image.
We show that our method is capable of accomplishing graphical design tasks within Blender, guided by user intention in the form of text and images.
We demonstrate the effectiveness of our system on material, geometry and lighting design tasks, all parts of the 3D design process where artists spend a significant amount of time, ranging from 20 hrs to 4-6 workdays per model \[[5](#bib.bib5), [4](#bib.bib4)\].
We show that our method can outperform prior works designed for similar problem settings, such as BlenderGPT \[[2](#bib.bib2)\]. In summary, the main contributions of this paper include:

1. 1\. 
We propose BlenderAlchemy, a system that’s able to edit visual programs based on user input in the form of text or images.
2. 2\. 
We identify key components that make the system work: a visual state evaluator, a visual edit generator, a search algorithm with an edit reversion mechanism, and a visual imagination module to facilitate the search.
3. 3\. 
We provide evidence showing that our system can outperform prior works in text-based procedural material editing, as well as its applicability to other design tasks including editing geometry and lighting configurations.

## 2 Related works

##### Task-specific tools for Material Design.

Large bodies of works have been dedicated to using learning-based approaches to generate materials.
Prior works exploit 2D diffusion models to generate texture maps either in a zero-shot way \[[12](#bib.bib12), [37](#bib.bib37), [58](#bib.bib58), [25](#bib.bib25), [54](#bib.bib54)\] or through fine-tuning \[[41](#bib.bib41), [64](#bib.bib64)\].
Though these works open the possibility of generating and modifying textures of objects using natural language for 3D meshes, these works do not model the material properties in a way that allows such objects to be relit.
Other methods directly predict the physical properties of the surface of a material through learning, using diffusion \[[51](#bib.bib51), [50](#bib.bib50)\] or learning good latent representations from data \[[66](#bib.bib66), [21](#bib.bib21), [43](#bib.bib43), [29](#bib.bib29), [24](#bib.bib24), [14](#bib.bib14)\].
However, for all of the work mentioned so far, their fundamentally image-based or latent-based representations make the output materials difficult to edit in existing 3D graphics pipelines.
People have also explored combining learning-based approaches with symbolic representations of materials \[[38](#bib.bib38), [47](#bib.bib47)\].
These works often involve creating differentiable representations of the procedural material graph often used in 3D graphical design pipelines, and backpropagating gradients throughout the graph to produce an image that can match the target\[[42](#bib.bib42), [20](#bib.bib20), [23](#bib.bib23)\].
Other works like Infinigen \[[36](#bib.bib36)\]
use rule-based procedural generation over a library of procedural materials.
However, no prior works in this direction have demonstrated the ability to edit procedural material graphs using user intention specified by language \[[38](#bib.bib38)\], a task that we are particularly interested in.
Though the aforementioned works excel at material design, they aren’t generalizable to other 3D graphics design task settings. BlenderAlchemy, on the other hand, aims to produce a system that can perform various design tasks according to user intents.
This usually requires combining different methods together in a non-trivial way.

##### LLM as general problem solvers.

Large language models (LLMs) like GPT-4 \[[31](#bib.bib31), [32](#bib.bib32)\], Llama \[[49](#bib.bib49)\], and Mistral \[[26](#bib.bib26)\] have in recent years demonstrated unprecedented results in a variety of problem settings, like robotics \[[22](#bib.bib22), [65](#bib.bib65), [16](#bib.bib16), [56](#bib.bib56), [45](#bib.bib45), [28](#bib.bib28), [8](#bib.bib8)\], program synthesis \[[30](#bib.bib30), [44](#bib.bib44), [39](#bib.bib39)\], and graphic design \[[25](#bib.bib25), [54](#bib.bib54), [59](#bib.bib59)\].
Other works have shown that by extending such models with an external process like Chain-of-Thought \[[53](#bib.bib53)\], Tree-of-Thought \[[61](#bib.bib61)\] or memory/skill database \[[33](#bib.bib33), [34](#bib.bib34), [15](#bib.bib15), [52](#bib.bib52)\], or by embedding such systems within environments where it can perceive and act \[[52](#bib.bib52), [40](#bib.bib40), [33](#bib.bib33), [15](#bib.bib15)\], a range of new problems that require iterative refinement can be solved.
Their application to visual problem settings, however, has mostly been limited due to the nonexistent visual perception capabilities of the LLMs \[[19](#bib.bib19), [54](#bib.bib54), [59](#bib.bib59), [57](#bib.bib57), [15](#bib.bib15), [52](#bib.bib52)\].
While this could be sidestepped by fully condensing the visual state of the environment using text \[[33](#bib.bib33)\] or some symbolic representation \[[15](#bib.bib15), [52](#bib.bib52)\], doing so for 3D graphic design works poorly.
For instance, the task of editing a Blender material graph to create a desired material requires many trial-and-error cycles and an accurate understanding of the consequences certain design actions can have on the visual output.
Recent works that apply LLMs to graphical design settings \[[19](#bib.bib19), [15](#bib.bib15)\] and ones that more specifically do so within Blender (like BlenderGPT \[[2](#bib.bib2)\], 3D-GPT\[[46](#bib.bib46)\] and L3GO \[[57](#bib.bib57)\]) do not use visual information to inform or refine their system’s outputs, leading to unsatisfactory results.
BlenderAlchemy borrows ideas from existing LLM literature and tries to address this issue by inputting visual perception into the system.

##### Vision-Language Models.

State-of-the-art vision language models, such as LLaVA \[[27](#bib.bib27)\], GPT-4V \[[32](#bib.bib32)\], and Gemini \[[48](#bib.bib48)\] have demonstrated impressive understanding of the visual world and its connections to language and semantics, enabling many computer vision tasks like scene understanding, visual question answering, and object detection to be one API call away \[[60](#bib.bib60), [62](#bib.bib62), [17](#bib.bib17), [63](#bib.bib63), [18](#bib.bib18)\].
Works such as \[[55](#bib.bib55), [10](#bib.bib10)\] suggest that such models can also be used as a replacement for human evaluators for a lot of tasks, positioning them as tools for guiding planning and search by acting as flexible reward functions.
BlenderAlchemy takes the first steps to apply VLMs to solve 3D graphic design tasks, a novel yet challenging application rather unexplored by existing works.

## 3 Method

The goal of our system is to perform edits within the Blender 3D graphic design environment through iteratively refining programs that define a sequence of edits in Blender. This requires us to (1) decompose the input initial Blender input into a combination of programs and a “base” Blender state (Section [3.1](#S3.SS1)) and (2) develop a procedure to edit each program to produce the desired visual state within Blender to match a user intention (Sections [3.2](#S3.SS2)).

### 3.1 Representation of the Blender Visual State

The state of the initial Blender design environment can be decomposed into an “base” Blender state $S_{\text{base}}$ and a set of initial programs $\{p_{0}^{(1)},p_{0}^{(2)},...,p_{0}^{(k)}\}$ that acts on state $S_{\text{base}}$ to produce the initial Blender environment through a dynamics function $F$ that transitions from one state to another based on a set of programmatic actions:

|  | $$ S_{\text{init}}=F\left(\left\{p_{0}^{(i)}\right\}_{i=1...k},S_{\text{base}}\right) $$ |  | 

In our problem setting, $F$ is the python code executor within the Blender environment that executes $\{p_{0}^{(i)}\}_{i=1...k}$ in sequence. We set each initial program $p_{0}^{(i)}$ to be a program that concerns a single part of the 3D graphical design workflow – for instance, $p_{0}^{(1)}$ is in charge of the material on one mesh within the scene, and $p_{0}^{(2)}$ is in charge of the lighting setup of the entire scene. The decomposition of $S_{\text{init}}$ into $S_{\text{base}}$ and $p_{0}^{1}...p_{0}^{k}$ can be done using techniques like the “node transpiler” from Infinigen \[[36](#bib.bib36)\], which converts entities within the Blender instance into lines of Python code that can recreate a node graph, like a material shader graph. We develop a suite of tools to do this in our own problem setting.

Though it’s possible for all edits to be encompassed in a single program instead of $k$ programs, this is limiting in practice – either because the VLM’s output length isn’t large enough for the code necessary or because the VLM has a low success rate, due to the program search space exploding in size. Although it is possible that future VLMs will substantially mitigate this problem, splitting the program into $k$ task-specific programs may still be desirable, given the possibility of querying $k$ task-specific fine-tuned/expert VLMs in parallel.

### 3.2 Iterative Refinement of Individual Visual Programs

Suppose that to complete a task like material editing for a single object, it suffices to decompose the initial state into $S_{\text{base}}$ and a single script, $p_{0}$ – that is, $S_{\text{init}}=F(\{p_{0}\},S_{\text{base}})$. Then our goal is to discover some edited version of $p_{0}$, called $p_{1}$, such that $F(\{p_{1}\},S_{\text{base}})$ produces a visual state better aligned with some user intention $I$. Our system assumes that the user intention $I$ is provided in the form of language and/or image references, leveraging the visual understanding of the latest VLM models to understand user intention.

To discover a good edit to $p_{0}$, we introduce the procedure outlined in Algorithm [1](#alg1), an iterative refinement loop that repeatedly uses a visual state evaluator $V$ to select among the hypotheses from an edit generator $G$. A single “agent” for a certain task like procedural material design can be fully described by $(G,V)$.

Inspired by works like \[[55](#bib.bib55)\], we propose a visual state evaluator $V(S_{1},S_{2},I)$, which is tasked with returning whichever of the two visual states ($S_{1}$ or $S_{2}$) better matches the user intention $I$. This evaluator is applied recursively to choose the most suitable visual state candidate among $b$ visual state candidates by making $\mathcal{O}(\log(b))$ queries, as done in Tournament in Algorithm [1](#alg1).

Though it seems straightforward to ask the same VLM to edit the code in a single pass, this leads to many failure cases (Section [5](#S5)).
Due to the VLM’s lack of baked-in understanding of the visual consequences of various programs within Blender, a multi-hypothesis and multi-step approach is more appropriate.
Extending Tree-of-Thoughts \[[61](#bib.bib61)\] to the visual domain, $G(p,S,I,b,\mathcal{P})$ is a module tasked with generating $b$ different variations of program $p$, conditioned on the current visual state $S$ and user intention $I$, constrained such that the output programs fall within some family of programs $\mathcal{P}$, which can be used to instill useful priors to the edit generator.

Below we describe some additional system design decisions that ensured better alignment of the resultant edited program to the user intention, either by improving the stability of the procedure or by supplementing the visual understanding of VLMs. The effect of each is investigated in Section [5](#S5).

##### Hypothesis Reversion.

To improve the stability of the edit discovery process, we add the visual state of the program being edited at every timestep ($S_{\text{best}}$ for $p_{\text{best}}$) as an additional candidate to the selection process, providing the option for the process to revert to an earlier version if the search at a single iteration was unsuccessful. Line [16](#alg1.l16) in Algorithm [1](#alg1) shows this.

##### Tweak and Leap Edits.

An important characteristic of visual programs is that continuous values hard-coded within the program can modify the output just as much as structural changes. This is in contrast to
non-visual program synthesis tasks based on unit-tests of I/O specs, like \[[13](#bib.bib13), [9](#bib.bib9)\], where foundation models are mostly tasked to produce the right structure of the program with minimal hard-coded values.
Given a a single visual program $p\in\mathcal{P}$, the space of visual outputs achievable through only tweaking the numerical values to function parameters and variable assignments can cover a wide range, depending on the fields available in the program.
In Algorithm [1](#alg1), we refer this space as the “neighborhood” of $p$ or “tweak” edits, $\mathcal{N}(p)$. Though this can result in a very small change to the program, this can lead to a large visual difference in the final output, and in a few edits can change the “wrong” program into one more aligned with the user intention. On the other hand, more drastic changes (or “leap” edits) may be needed to accomplish a task. Consider for example the task of changing a perfectly smooth material to have a noised level of roughness scattered sparsely across the material surface. This may require the programmatic addition of the relevant nodes (e.g. color ramps or noise texture nodes), and thus the edited program falls outside of $\mathcal{N}(p)$.

Empirically, we find that the optimal edits are often a mix of tweak and leap edits. As such, our procedure cycles between restricting the edits of $G$ to two different sets: the neighborhood of $p_{\text{best}}$, and the whole program space $\mathcal{P}$ (Line [13](#alg1.l13) in Algorithm [1](#alg1)). In practice, such restrictions are softly enforced through in-context prompting of VLMs, and though their inputs encourage them to abide by these constraints, the model can still produce more drastic “tweak” edits or conservative “leap” edits as needed.

##### Visual Imagination.

In the case when the user intention is communicated purely textually, their intention may be difficult for the VLM to turn into successful edits.
Prior works like \[[25](#bib.bib25), [54](#bib.bib54), [59](#bib.bib59)\] have made similar observations of abstract language for 3D scenes. Consider, for example, the prompt “make me a material that resembles a celestial nebula”. To do this, the VLM must know what a celestial nebula looks like, and how it should change the parameters of the material shader nodes of, say, a wooden material. We find that in such cases, it’s hard for the VLM to directly go from abstract descriptions to low-level program edits that affect low-level properties of the Blender visual state.

Instead, we propose supplementing the text-to-program understanding of VLM’s with the text-to-image understanding in state-of-the-art image generation models. Intermediary visual artifacts (images generated using the user intention) are created and used to guide the refinement process towards a more plausible program edit to match the desired outcome, as shown in Figure [1](#S1.F1). The generated images act as image references in addition to the textual intention provided by the user. This constitutes a simple visual chain of thought \[[53](#bib.bib53)\] for visual program editing, which not only creates a reference image for $G$ and $V$ to guide their low-level visual comparisons (e.g. color schemes, material roughness… *etc*.), but also provides a user-interpretable intermediary step to confirm the desired goals behind an otherwise vague user intention.

## 4 Experiments

We demonstrate BlenderAlchemy on editing procedural materials, geometry and lighting setups within Blender, three of the most tedious parts of 3D design.

### 4.1 Procedural Material Editing

Procedural material editing has characteristics that make it difficult for the same reason as a lot of other visual program settings: (1) small edit distances of programs may result in very large visual differences, contributing to potential instabilities in the edit discovery process, (2) it naturally requires trial-and-error when human users are editing them as the desired magnitude of edits depends on the visual output and (3) language descriptions of edit intent typically do not contain low-level information for the editor to know immediately which part of the program to change.

We demonstrate this on two different kinds of editing tasks: (1) turning the same initial material (a synthetic wooden material) into other materials described by a list of language descriptions and (2) editing many different initial materials to resemble the same target material described by an image input.
For the starting materials, we use the synthetic materials from Infinigen \[[36](#bib.bib36)\].

#### Text-based material-editing

An attractive application of our system is in the modification of preexisting procedural materials using natural language descriptions that communicate user intent, a desireable but thus far undemonstrated capability of neurosymbolic methods \[[38](#bib.bib38)\]. We demonstrate our system’s capabilities by asking it to edit a wooden material from Infinigen \[[36](#bib.bib36)\] into many other materials according to diverse language descriptions of target materials that are, importantly, not wood. In reality, this is a very challenging task, since this may require a wide range in the size of edits even if the language describing desired target material may be very similar.

Figure [3](#S4.F3) shows examples of edits of the same starter wood material using different language descriptions, and Figure [4](#S4.F4) demonstrates the intermediary steps of the problem solving process for a single instance of the problem. Our system is composed of an edit generator that generates 8 hypotheses per iteration, for 4 iterations ($d=4,b=8$), cycling between tweak and leap edits. It uses GPT-4V for edit generation and state evaluation, and DallE-3 for visual imagination.

We compare against BlenderGPT, the most recent open-sourced Blender AI agent that use GPT-4 to execute actions within the Blender environment through the Python API. <sup>2</sup><sup>2</sup>
                2
                
                
                
                
                
                
                
              At the time of publishing, works like 3DGPT\[[46](#bib.bib46)\], L3GO\[[57](#bib.bib57)\] have not yet open-sourced their code.
We provide the same target material text prompt to BlenderGPT, as well as the starter code for the initial wood material for reference.
We compare the CLIP similarity of their output material to the input text description against our system. BlenderGPT reasons only about how to edit the program using the input text description, doing so in a single pass without state evaluation or multi-hypothesis edit generation. To match the number of edit generator queries we make, we run their method a maximum of 32 times, using the first successful example as its final output. Everything else remains the same, including the starter material program, text description, base Blender state, and lighting setup.

We find that qualitatively, BlenderGPT produces much shallower and more simplistic edits of the input material, resulting in low-quality output materials and poor alignment with the user intention. Examples can be seen in Figure [5](#S4.F5). For instance, observe that for the “digital camouflage” example, BlenderAlchemy is able to produce the “sharper angles” that the original description requests (See Figure [3](#S4.F3)) whereas BlenderGPT produces the right colors but fails to create the sharp, digital look. For “metallic swirl” example, our system’s visual state selection process would weed out insufficiently swirly examples such as the one given by BlenderGPT, enabling our method to produce a material closer to the prompt.

Table [1](#S4.T1) demonstrates the comparison in terms of the average ViT-B/32 and ViT-L/14 CLIP similarity scores \[[35](#bib.bib35)\] with respect to the language description. Our system’s ability to iteratively refine the edits based on multiple guesses at each step gives it the ability to make more substantive edits over the course of the process. Moreover, visual grounding provided both by the visual state evaluator as well as the output of the visual imagination stage guides the program search procedure to better align with the description.

We additionally conducted a user preference study to compare BlenderAlchemy’s performance with two material
generation baselines that use diffusion: TEXTure \[[37](#bib.bib37)\] and Paint3D \[[64](#bib.bib64)\].
We collect 592
Mechanical Turk comparisons between BlenderAlchemy and the baselines
from 24 Turkers on materials created using 32 different text prompts.
Users must choose the material that best matches the text-prompt.
The results show that BlenderAlchemy is preferred to Paint3D 73% of the time.
Users picked BlenderAlchemy over TEXTure 56% of the time.
We found that in 71% of comparisons, human users also prefer
BlenderAlchemy outputs selected by our visual evaluator.
This suggests that our visual evaluator makes decisions that align with users’ preferences.

| Metric | BlenderGPT | -Vision | -Vision G | Ours | 
|---|---|---|---|---|
| ViT-B/32 ($\uparrow$) | 25.2 | 25.7 | 27.8 | 28.2 | 
| ViT-L/14 ($\uparrow$) | 21.1 | 21.8 | 23.4 | 24.0 | 

#### Image-based material-editing

Given an image of a desired material, the task is to convert the code of the starter material into a material that contains many of the visual attributes of the input image, akin to doing a kind of style transfer for procedural materials.

At each step, the edit generator is first asked to textually enumerate a list of obvious visual differences between the current material and the target, then asked to locate lines within the code that may be responsible for these visual differences (*e.g*. “the target material looks more rough” $\rightarrow$ “line 23 sets a roughness value, which we should try to increase”) before finally suggested an edited version of the program. As such, low-level visual differences (*e.g*. color discrepancies) are semantically compressed first into language descriptions (*e.g*. “the target is more red”), before being fed into the editing process, resulting in the behavior that our system produces variations of the input material that resembles the target image along many attributes, even if its outputs don’t perfectly match the target image (See Figure [6](#S4.F6)).
Our system is the same as for text-based material editing, but without the need for visual imagination.

## 5 Ablation Experiments on Material Editing

#### Value of visually-grounded edit generators and state evaluators

How important is it that the edit generator $G$ and state evaluator $V$ have access to vision? We ablate (1) visual perception of $G$ by prompting it to only propose edits based on the text of the initial program $p_{0}$, without any visual information (neither the initial rendering $S_{0}$ or, if applicable, images of intentions) and (2) additionally the visual perception of $V$, by letting it decide which of two programs is better purely on the basis of the program code and the textual description of the user intention $I$. Table [3](#S5.T3) shows the consequences of such ablations to the alignment to the user intention.

#### Value of the multi-hypothesis, multi-step approach

We vary the dimensions of our system ($d$ and $b$ within Algorithm 1 in the main paper ) to demonstrate the importance of having a well-balanced dimensions. We keep the total number of calls to the edit generator constant ($d\times b$) at 32 requests. Table [2](#S5.T2) shows the result of this on the image-based material editing task. This suggests that there’s a sweet-spot in the system dimensions ($8\times 4$ or $4\times 8$) where the system is neither too wide (large $b$, in which case the system tends to overly explore the program space, and produce insubstantial edits) or too tall (large $d$, and in which case the system has high risk of overly exploiting suboptimal edit candidates). By the same argument, even if BlenderGPT \[[2](#bib.bib2)\] was equipped with visual perception and a state evaluator to choose among 32 candidates, it would still suffer from the same issues as the $1\times 32$ version of our method.

|  | $1\times 32$ | $2\times 16$ | $4\times 8$ | $8\times 4$ | $16\times 2$ | $32\times 1$ | 
|---|---|---|---|---|---|---|
| ViT-B/32 ($\uparrow$) | 81.7 | 82.9 | 81.7 | 84.1 | 83.6 | 81.6 | 
| Photometric ($\downarrow$) | 0.066 | 0.066 | 0.049 | 0.050 | 0.056 | 0.087 | 
| LPIPS ($\downarrow$) | 0.64 | 0.54 | 0.52 | 0.50 | 0.52 | 0.59 | 

|  | -Vision | -Vision G | -Imagin. | -Revert | -Leap | -Tweak | Ours | 
|---|---|---|---|---|---|---|---|
| Edit 1 | 27.4 | 27.6 | 26.8 | 27.1 | 27.1 | 27.2 | 27.8 | 
| Edit 2 | 26.1 | 27.6 | 27.1 | 26.4 | 27.6 | 27 | 27.9 | 
| Edit 3 | 26.5 | 27.6 | 26.8 | 26.6 | 27.7 | 26.9 | 28.4 | 
| Edit 4 | 25.7 | 27.8 | 26.9 | 25.8 | 27.8 | 26.6 | 28.2 | 

#### Hypothesis Reversion

The intended effect of hypothesis reversion is to ensure the stability of the procedure, especially when (1) the tree’s depth is sufficient for the edit search to go astray and (2) when leap edits can cause large and potentially disruptive edits in a single iteration of our procedure. As seen in Table [3](#S5.T3), removing the ability to revert hypotheses causes divergence of the alignment to the text description over several edits, and larger drops in average CLIP-similarity corresponds to when leap edits happen (Edit 2 and Edit 4).

#### Tweak/Leap Edits

When we ablate all “tweak” edits (“-Tweak” in Table [3](#S5.T3)) by making all edits “leap” edits, we observe a strong divergence from the user intention. Conversely, ablating all “leap” edits (“-Leap” in Table [3](#S5.T3)) leads to slow but steady increase in alignment with the user intention, but too conservative to match the “tweak+leap” variant (“Ours” in Table [3](#S5.T3)).

#### Visual Imagination

Visual imagination is an additional image-generation step before launching the procedure in Algorithm 1 in the main paper
, with the intended effect of guiding the edit generator and state evaluator with text-to-image understanding of state of the art image diffusion models. Without it, user intentions communicated using abstract language descriptions lead to poorer edits due to having limited information to properly guide the low-level visual comparisons (e.g. color, textures, …*etc*.) by the state evaluator and edit generator (See Table [3](#S5.T3)).

### 5.1 Geometry Editing

BlenderAlchemy can also be used to manipulate geometry. We show qualitative examples of our system controlling geometry by programmatically 1) interpolating between preset blend shapes, 2) editing of geometry node graphs, and 3) the precise placement of objects within scenes. The blend weights, geometry node graphs and object placements can all be represented programmatically.

As shown in Figure [7](#S5.F7), given an input shape and pre-defined blend shapes, BlenderAlchemy can modify the shape by finding the appropriate blend weights between different shapes to match language, which is non-trivial for human users given the number of blend shapes
to interpolate for complex characters and shapes. For instance, the facial expression editing example requires coordinated interpolation between 19 different blend shapes, each which controls a specific kind of motion in one part of the face (e.g. an left eye-brow raise). To aid it in this task, our task description to BlenderAlchemy includes language labels for each blend shape.

In Figure [8](#S5.F8)(a),
BlenderAlchemy is presented with a scene layout editing task, where assets are initially dropped out of camera view and must be iteratively moved to fit the scene of a living room and the requirement that the couch is “facing the window”, through calling a set of object placement helper functions. Figure [8](#S5.F8)(b) shows examples of BlenderAlchemy editing the procedural geometry of a set of roses to match a nuanced instruction that influences the number and angle of pedals, as well as the density of leaves. The full geometry node graph that
BlenderAlchemy edits contains 60 geometry nodes.

### 5.2 Lighting Setup Editing

We show that BlenderAlchemy can be used to adjust the lighting of scenes according to language instructions as well. Figure [9](#S5.F9) shows this being done for an input product visualization designed by a Blender artist.

As mentioned in Section [3.1](#S3.SS1), we can consider iteratively optimizing two separate programs, one controlling the lighting of the whole scene and another controlling the material of an object within the scene. That is, $S_{\text{init}}=F(\{p_{0}^{(L)},p_{0}^{(M)}\},S_{\text{base}})$ for initial lighting program $p_{0}^{(L)}$ and material program $p_{0}^{(M)}$. Figure [10](#S5.F10) shows an example of this, where two separate pairs of edit generators and state evaluators, $(G_{M},V_{M})$ and $(G_{L},V_{L})$, are used to achieve an edit to the scene that aligns with the user intention.
Algorithm [2](#alg2)
outlines how that can be done.

## 6 Conclusion & Discussion

In this paper, we introduce BlenderAlchemy, a system that performs edits within the Blender 3D design environment by leveraging vision-language models to iteratively refining a program to be more aligned with the user intention, by using visual information to both explore and prune possibilities within the program space. We equip our system with visual imagination by providing it access to text-to-image models, a tool it uses to guide itself towards program edits that better align with user intentions. We’ve demonstrated BlenderAlchemy on editing materials, geometry and lighting, and hope that future works will extend this to other workflows as well.

## Acknowledgements

We acknowledge the support of ARL grant W911NF-21-2-0104 and a Vannevar Bush Faculty Fellowship. We’d additionally like to thank Maneesh Agrawala for general discussions, and Purvi Goel, Mika Uy, Vishnu Sarukkai, Fan-yun Sun and Sharon Lee for feedback on paper revisions.

## References

- \[1\]
Blender github, [https://github.com/blender/blender](https://github.com/blender/blender)
- \[2\]
Blendergpt, [https://github.com/gd3kr/BlenderGPT](https://github.com/gd3kr/BlenderGPT)
- \[3\]
Blenderkit, [https://www.blenderkit.com/](https://www.blenderkit.com/)
- \[4\]
How long does it take to create a 3d model?, [https://3d-ace.com/blog/how-long-does-it-take-to-create-a-3d-model/](https://3d-ace.com/blog/how-long-does-it-take-to-create-a-3d-model/)
- \[5\]
How long does it take to make a 3d model?, [https://pixune.com/blog/how-long-does-it-take-to-create-a-3d-model/](https://pixune.com/blog/how-long-does-it-take-to-create-a-3d-model/)
- \[6\]
Ollama, [https://ollama.com/](https://ollama.com/)
- \[7\]
Reddit r/blender, [https://www.reddit.com/r/blender/](https://www.reddit.com/r/blender/)
- \[8\] Ahn, M., Brohan, A., Brown, N., Chebotar, Y., Cortes, O., David, B., Finn, C., Fu, C., Gopalakrishnan, K., Hausman, K., et al.: Do as i can, not as i say: Grounding language in robotic affordances. arXiv preprint arXiv:2204.01691 (2022)
- \[9\] Austin, J., Odena, A., Nye, M., Bosma, M., Michalewski, H., Dohan, D., Jiang, E., Cai, C., Terry, M., Le, Q., et al.: Program synthesis with large language models. arXiv preprint arXiv:2108.07732 (2021)
- \[10\] Baumli, K., Baveja, S., Behbahani, F., Chan, H., Comanici, G., Flennerhag, S., Gazeau, M., Holsheimer, K., Horgan, D., Laskin, M., et al.: Vision-language models as a source of rewards. arXiv preprint arXiv:2312.09187 (2023)
- \[11\] Betker, J., Goh, G., Jing, L., Brooks, T., Wang, J., Li, L., Ouyang, L., Zhuang, J., Lee, J., Guo, Y., et al.: Improving image generation with better captions. Computer Science. https://cdn. openai. com/papers/dall-e-3. pdf 2(3), 8 (2023)
- \[12\] Chen, D.Z., Siddiqui, Y., Lee, H.Y., Tulyakov, S., Nießner, M.: Text2tex: Text-driven texture synthesis via diffusion models. arXiv preprint arXiv:2303.11396 (2023)
- \[13\] Chen, M., Tworek, J., Jun, H., Yuan, Q., de Oliveira Pinto, H.P., Kaplan, J., Edwards, H., Burda, Y., Joseph, N., Brockman, G., Ray, A., Puri, R., Krueger, G., Petrov, M., Khlaaf, H., Sastry, G., Mishkin, P., Chan, B., Gray, S., Ryder, N., Pavlov, M., Power, A., Kaiser, L., Bavarian, M., Winter, C., Tillet, P., Such, F.P., Cummings, D., Plappert, M., Chantzis, F., Barnes, E., Herbert-Voss, A., Guss, W.H., Nichol, A., Paino, A., Tezak, N., Tang, J., Babuschkin, I., Balaji, S., Jain, S., Saunders, W., Hesse, C., Carr, A.N., Leike, J., Achiam, J., Misra, V., Morikawa, E., Radford, A., Knight, M., Brundage, M., Murati, M., Mayer, K., Welinder, P., McGrew, B., Amodei, D., McCandlish, S., Sutskever, I., Zaremba, W.: Evaluating large language models trained on code (2021)
- \[14\] Chen, Y., Chen, R., Lei, J., Zhang, Y., Jia, K.: Tango: Text-driven photorealistic and robust 3d stylization via lighting decomposition. Advances in Neural Information Processing Systems 35, 30923–30936 (2022)
- \[15\] De La Torre, F., Fang, C.M., Huang, H., Banburski-Fahey, A., Fernandez, J.A., Lanier, J.: Llmr: Real-time prompting of interactive worlds using large language models. arXiv preprint arXiv:2309.12276 (2023)
- \[16\] Firoozi, R., Tucker, J., Tian, S., Majumdar, A., Sun, J., Liu, W., Zhu, Y., Song, S., Kapoor, A., Hausman, K., et al.: Foundation models in robotics: Applications, challenges, and the future. arXiv preprint arXiv:2312.07843 (2023)
- \[17\] Fu, C., Chen, P., Shen, Y., Qin, Y., Zhang, M., Lin, X., Yang, J., Zheng, X., Li, K., Sun, X., Wu, Y., Ji, R.: Mme: A comprehensive evaluation benchmark for multimodal large language models. arXiv preprint arXiv:2306.13394 (2023)
- \[18\] Fu, C., Zhang, R., Wang, Z., Huang, Y., Zhang, Z., Qiu, L., Ye, G., Shen, Y., Zhang, M., Chen, P., Zhao, S., Lin, S., Jiang, D., Yin, D., Gao, P., Li, K., Li, H., Sun, X.: A challenger to gpt-4v? early explorations of gemini in visual expertise. arXiv preprint arXiv:2312.12436 (2023)
- \[19\] Goel, P., Wang, K.C., Liu, C.K., Fatahalian, K.: Iterative motion editing with natural language. arXiv preprint arXiv:2312.11538 (2023)
- \[20\] Guerrero, P., Hašan, M., Sunkavalli, K., Měch, R., Boubekeur, T., Mitra, N.J.: Matformer: A generative model for procedural materials. arXiv preprint arXiv:2207.01044 (2022)
- \[21\] Henzler, P., Deschaintre, V., Mitra, N.J., Ritschel, T.: Generative modelling of brdf textures from flash images. arXiv preprint arXiv:2102.11861 (2021)
- \[22\] Hu, Y., Xie, Q., Jain, V., Francis, J., Patrikar, J., Keetha, N., Kim, S., Xie, Y., Zhang, T., Zhao, Z., et al.: Toward general-purpose robots via foundation models: A survey and meta-analysis. arXiv preprint arXiv:2312.08782 (2023)
- \[23\] Hu, Y., Guerrero, P., Hasan, M., Rushmeier, H., Deschaintre, V.: Node graph optimization using differentiable proxies. In: ACM SIGGRAPH 2022 conference proceedings. pp. 1–9 (2022)
- \[24\] Hu, Y., He, C., Deschaintre, V., Dorsey, J., Rushmeier, H.: An inverse procedural modeling pipeline for svbrdf maps. ACM Transactions on Graphics (TOG) 41(2), 1–17 (2022)
- \[25\] Huang, I., Krishna, V., Atekha, O., Guibas, L.: Aladdin: Zero-shot hallucination of stylized 3d assets from abstract scene descriptions. arXiv preprint arXiv:2306.06212 (2023)
- \[26\] Jiang, A.Q., Sablayrolles, A., Mensch, A., Bamford, C., Chaplot, D.S., Casas, D.d.l., Bressand, F., Lengyel, G., Lample, G., Saulnier, L., et al.: Mistral 7b. arXiv preprint arXiv:2310.06825 (2023)
- \[27\] Li, C., Wong, C., Zhang, S., Usuyama, N., Liu, H., Yang, J., Naumann, T., Poon, H., Gao, J.: Llava-med: Training a large language-and-vision assistant for biomedicine in one day. Advances in Neural Information Processing Systems 36 (2024)
- \[28\] Liang, J., Huang, W., Xia, F., Xu, P., Hausman, K., Ichter, B., Florence, P., Zeng, A.: Code as policies: Language model programs for embodied control. In: 2023 IEEE International Conference on Robotics and Automation (ICRA). pp. 9493–9500. IEEE (2023)
- \[29\] Liu, J., Gan, Y., Dong, J., Qi, L., Sun, X., Jian, M., Wang, L., Yu, H.: Perception-driven procedural texture generation from examples. Neurocomputing 291, 21–34 (2018)
- \[30\] Olausson, T.X., Inala, J.P., Wang, C., Gao, J., Solar-Lezama, A.: Is self-repair a silver bullet for code generation? In: The Twelfth International Conference on Learning Representations (2023)
- \[31\]
OpenAI: Gpt-4 system card. OpenAI (2023), [https://cdn.openai.com/papers/gpt-4-system-card.pdf](https://cdn.openai.com/papers/gpt-4-system-card.pdf)
- \[32\]
OpenAI: Gpt-4v(ision) system card. OpenAI (2023), [https://api.semanticscholar.org/CorpusID:263218031](https://api.semanticscholar.org/CorpusID:263218031)
- \[33\] Park, J.S., O’Brien, J., Cai, C.J., Morris, M.R., Liang, P., Bernstein, M.S.: Generative agents: Interactive simulacra of human behavior. In: Proceedings of the 36th Annual ACM Symposium on User Interface Software and Technology. pp. 1–22 (2023)
- \[34\] Patil, S.G., Zhang, T., Wang, X., Gonzalez, J.E.: Gorilla: Large language model connected with massive apis. arXiv preprint arXiv:2305.15334 (2023)
- \[35\] Radford, A., Kim, J.W., Hallacy, C., Ramesh, A., Goh, G., Agarwal, S., Sastry, G., Askell, A., Mishkin, P., Clark, J., et al.: Learning transferable visual models from natural language supervision. In: International conference on machine learning. pp. 8748–8763. PMLR (2021)
- \[36\] Raistrick, A., Lipson, L., Ma, Z., Mei, L., Wang, M., Zuo, Y., Kayan, K., Wen, H., Han, B., Wang, Y., et al.: Infinite photorealistic worlds using procedural generation. In: Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition. pp. 12630–12641 (2023)
- \[37\] Richardson, E., Metzer, G., Alaluf, Y., Giryes, R., Cohen-Or, D.: Texture: Text-guided texturing of 3d shapes. arXiv preprint arXiv:2302.01721 (2023)
- \[38\] Ritchie, D., Guerrero, P., Jones, R.K., Mitra, N.J., Schulz, A., Willis, K.D., Wu, J.: Neurosymbolic models for computer graphics. In: Computer Graphics Forum. vol. 42, pp. 545–568. Wiley Online Library (2023)
- \[39\] Romera-Paredes, B., Barekatain, M., Novikov, A., Balog, M., Kumar, M.P., Dupont, E., Ruiz, F.J., Ellenberg, J.S., Wang, P., Fawzi, O., et al.: Mathematical discoveries from program search with large language models. Nature 625(7995), 468–475 (2024)
- \[40\] Schick, T., Dwivedi-Yu, J., Dessì, R., Raileanu, R., Lomeli, M., Hambro, E., Zettlemoyer, L., Cancedda, N., Scialom, T.: Toolformer: Language models can teach themselves to use tools. Advances in Neural Information Processing Systems 36 (2024)
- \[41\] Sharma, P., Jampani, V., Li, Y., Jia, X., Lagun, D., Durand, F., Freeman, W.T., Matthews, M.: Alchemist: Parametric control of material properties with diffusion models. arXiv preprint arXiv:2312.02970 (2023)
- \[42\] Shi, L., Li, B., Hašan, M., Sunkavalli, K., Boubekeur, T., Mech, R., Matusik, W.: Match: Differentiable material graphs for procedural material capture. ACM Transactions on Graphics (TOG) 39(6), 1–15 (2020)
- \[43\] Shimizu, E., Fisher, M., Paris, S., McCann, J., Fatahalian, K.: Design adjectives: A framework for interactive model-guided exploration of parameterized design spaces. In: Proceedings of the 33rd Annual ACM Symposium on User Interface Software and Technology. pp. 261–278 (2020)
- \[44\] Shinn, N., Cassano, F., Labash, B., Gopinath, A., Narasimhan, K., Yao, S.: Reflexion: Language agents with verbal reinforcement learning.(2023). arXiv preprint cs.AI/2303.11366 (2023)
- \[45\] Singh, I., Blukis, V., Mousavian, A., Goyal, A., Xu, D., Tremblay, J., Fox, D., Thomason, J., Garg, A.: Progprompt: Generating situated robot task plans using large language models. In: 2023 IEEE International Conference on Robotics and Automation (ICRA). pp. 11523–11530. IEEE (2023)
- \[46\] Sun, C., Han, J., Deng, W., Wang, X., Qin, Z., Gould, S.: 3d-gpt: Procedural 3d modeling with large language models. arXiv preprint arXiv:2310.12945 (2023)
- \[47\] Tchapmi, L.P., Ray, T., Tchapmi, M., Shen, B., Martin-Martin, R., Savarese, S.: Generating procedural 3d materials from images using neural networks. In: 2022 4th International Conference on Image, Video and Signal Processing. pp. 32–40 (2022)
- \[48\] Team, G., Anil, R., Borgeaud, S., Wu, Y., Alayrac, J.B., Yu, J., Soricut, R., Schalkwyk, J., Dai, A.M., Hauth, A., et al.: Gemini: a family of highly capable multimodal models. arXiv preprint arXiv:2312.11805 (2023)
- \[49\] Touvron, H., Lavril, T., Izacard, G., Martinet, X., Lachaux, M.A., Lacroix, T., Rozière, B., Goyal, N., Hambro, E., Azhar, F., et al.: Llama: Open and efficient foundation language models. arXiv preprint arXiv:2302.13971 (2023)
- \[50\] Vecchio, G., Martin, R., Roullier, A., Kaiser, A., Rouffet, R., Deschaintre, V., Boubekeur, T.: Controlmat: A controlled generative approach to material capture. arXiv preprint arXiv:2309.01700 (2023)
- \[51\] Vecchio, G., Sortino, R., Palazzo, S., Spampinato, C.: Matfuse: Controllable material generation with diffusion models. arXiv preprint arXiv:2308.11408 (2023)
- \[52\] Wang, G., Xie, Y., Jiang, Y., Mandlekar, A., Xiao, C., Zhu, Y., Fan, L., Anandkumar, A.: Voyager: An open-ended embodied agent with large language models. arXiv preprint arXiv:2305.16291 (2023)
- \[53\] Wei, J., Wang, X., Schuurmans, D., Bosma, M., Xia, F., Chi, E., Le, Q.V., Zhou, D., et al.: Chain-of-thought prompting elicits reasoning in large language models. Advances in Neural Information Processing Systems 35, 24824–24837 (2022)
- \[54\] Wen, Z., Liu, Z., Sridhar, S., Fu, R.: Anyhome: Open-vocabulary generation of structured and textured 3d homes. arXiv preprint arXiv:2312.06644 (2023)
- \[55\] Wu, T., Yang, G., Li, Z., Zhang, K., Liu, Z., Guibas, L., Lin, D., Wetzstein, G.: Gpt-4v (ision) is a human-aligned evaluator for text-to-3d generation. arXiv preprint arXiv:2401.04092 (2024)
- \[56\] Xiao, X., Liu, J., Wang, Z., Zhou, Y., Qi, Y., Cheng, Q., He, B., Jiang, S.: Robot learning in the era of foundation models: A survey. arXiv preprint arXiv:2311.14379 (2023)
- \[57\] Yamada, Y., Chandu, K., Lin, Y., Hessel, J., Yildirim, I., Choi, Y.: L3go: Language agents with chain-of-3d-thoughts for generating unconventional objects. arXiv preprint arXiv:2402.09052 (2024)
- \[58\] Yang, H., Chen, Y., Pan, Y., Yao, T., Chen, Z., Mei, T.: 3dstyle-diffusion: Pursuing fine-grained text-driven 3d stylization with 2d diffusion models. In: Proceedings of the 31st ACM International Conference on Multimedia. pp. 6860–6868 (2023)
- \[59\] Yang, Y., Sun, F.Y., Weihs, L., VanderBilt, E., Herrasti, A., Han, W., Wu, J., Haber, N., Krishna, R., Liu, L., et al.: Holodeck: Language guided generation of 3d embodied ai environments. In: The IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR 2024). vol. 30, pp. 20–25. IEEE/CVF (2024)
- \[60\] Yang, Z., Li, L., Lin, K., Wang, J., Lin, C.C., Liu, Z., Wang, L.: The dawn of lmms: Preliminary explorations with gpt-4v (ision). arXiv preprint arXiv:2309.17421 9(1), 1 (2023)
- \[61\] Yao, S., Yu, D., Zhao, J., Shafran, I., Griffiths, T., Cao, Y., Narasimhan, K.: Tree of thoughts: Deliberate problem solving with large language models. Advances in Neural Information Processing Systems 36 (2024)
- \[62\] Yin, S., Fu, C., Zhao, S., Li, K., Sun, X., Xu, T., Chen, E.: A survey on multimodal large language models. arXiv preprint arXiv:2306.13549 (2023)
- \[63\] Yin, S., Fu, C., Zhao, S., Xu, T., Wang, H., Sui, D., Shen, Y., Li, K., Sun, X., Chen, E.: Woodpecker: Hallucination correction for multimodal large language models. arXiv preprint arXiv:2310.16045 (2023)
- \[64\] Zeng, X.: Paint3d: Paint anything 3d with lighting-less texture diffusion models. arXiv preprint arXiv:2312.13913 (2023)
- \[65\] Zhou, H., Yao, X., Meng, Y., Sun, S., BIng, Z., Huang, K., Knoll, A.: Language-conditioned learning for robotic manipulation: A survey. arXiv preprint arXiv:2312.10807 (2023)
- \[66\] Zsolnai-Fehér, K., Wonka, P., Wimmer, M.: Gaussian material synthesis. arXiv preprint arXiv:1804.08369 (2018)

Section [0.A](#Pt0.A1) studies the qualitative outcomes of ablation demonstrated in the main paper. We outline the prompts we use for the state evaluator and edit generator in Section [0.B](#Pt0.A2). In Section [0.C](#Pt0.A3), we provide insights on the code edits that BlenderAlchemy produces, and the resultant changes to the material node graph. Finally, we showcase some renderings of scenes that feature BlenderAlchemy materials in Section [0.D](#Pt0.A4).
Lastly, we discuss the societal impact and limitations of our work in Sections [0.E](#Pt0.A5) and [0.F](#Pt0.A6).

## Appendix 0.A Explaining System Design Decisions Through Qualitative Examples

So far, we’ve investigated the quantitative effects of ablating various parts of our system on metrics measuring the alignment of a material with a user’s intention. We now discuss the qualitative effects of these ablations on the output on the material editing task, with reference to a sample shown in Figure [11](#Pt0.A1.F11).

##### Tweak and leap edits.

The columns “- Tweak” and “- Leap” correspond to leap-only and tweak-only versions of BlenderAlchemy. When leap edits are disabled (“- leap”), we can see that the edits fail to change the structure of the swirls, but instead produce darker stripes in an attempt to make the output look more marble-like, a change that can be associated with continuous parameters of certain graph nodes. On the other hand, when tweak edits are disabled, BlenderAlchemy produces drastic changes to the swirling patterns of the wood in Edit 1, but leads to a plateauing of progress, as all subsequent edits are drastic enough that reversion reverts back to edit 1, making no progress beyond the pale white material in edit 1.

##### Visual imagination.

The column “- Imag.” corresponds to ablations of visual imagination for the text-based material editing task. Note how though edits are being made in every edit iteration, the verisimilitude of the material plateaus very quickly. Without a visual target to compare against, the edit generator has a difficult time knowing how to adjust the parameters of the shader node graph.

##### Visual perception

Columns “-Vision” and “- Vision G” correspond to ablating (1) the vision of the edit generator and the visual state evaluator and (2) ablating the vision of the edit generator only. In both cases, we see that it’s mostly adjusting the color of the input wood material, making it light grey to match the prompt. However, the end result does not look like marbled granite.

##### Edit hypothesis reversion.

Column “- Revert” shows what happens when edit hypothesis reversion is disabled. As can be seen in Edit 3, the best candidate among the edit hypotheses is chosen to be a material that is less similar to granite marble than Edit 1. Edit 4 recuperates a little, but the instability has costed BlenderAlchemy 2 edit cycles, all just to eventually end up with a material that fits the prompt as much as Edit 1. This shows the importance of providing BlenderAlchemy the ability to revert to earlier edit hypotheses.

## Appendix 0.B Prompting the State Evaluator and the Edit Generator

For the material-editing task setting, the prompts used for our edit generator are shown in Figures [16](#Pt0.A2.F16) (for leap edits) and [17](#Pt0.A2.F17) (for tweak edits). The prompt used for our visual state evaluator is shown in Figure [18](#Pt0.A2.F18). For the ablations of visual perception and visual imagination in our main paper, we adapt each of these prompts. For ablation of visual imagination, we remove the target image from the $G$ prompt and the $V$ prompt, and use the target description instead. An example of this for $V$’s prompt can be seen in Figure [20](#Pt0.A2.F20). For ablation of visual perception of either (or both) $G$ and/or $V$, we modify the prompts for the state evaluator to judge between two candidates based on their code only (Figure [19](#Pt0.A2.F19)) and do the equivalent with $G$, where we provide only the target description and the source code, and ask it to generate code directly. For the images of materials, we render a $512\times 512$ image from the same camera in the Blender design space, on one side of a sphere onto which a material is applied.

The prompts that we use for editing lighting configurations are essentially the same as the ones shown for materials, with minor changes to swap mentions of materials to mentions of lighting setup.

## Appendix 0.C Analysis of Program Edits

What kinds of qualitative changes to programs and material ndoe graphs does BlenderAlchemy affect? Figure [12](#Pt0.A1.F12) shows the wood material shader node graph corresponding to the input material to the text-based material editing task setting. As a few samples, Figures [13](#Pt0.A1.F13), [15](#Pt0.A1.F15), [14](#Pt0.A1.F14) show the material shader node graph of 3 materials edited from the input material.

Starting with the wood shader graph, one can observe changes of graph node types (e.g. insertion of the Voronoi node in camo material) or connectivity (e.g. changing the ports of the Principled BSDF node that receive inputs from the color ramps in the marbled granite material), continuous values (e.g. color values of the color ramps of the celestial nebula material) or categorical values in nodes (e.g. changing 4D to 3D noise textures in the marbled granite material).

We can observe this in the code as well. An example an be seen in the code edits for the digital camouflage material, in Figure [21](#Pt0.A3.F21). Figure [21a](#Pt0.A3.F21.sf1) shows the input Blender script of the wooden material (whose graph and rendering are shown in Figure [12](#Pt0.A1.F12)). BlenderAlchemy eventually edits the material by outputting the code in [21b](#Pt0.A3.F21.sf2). We see that not only does the code replace many lines, eliminating numerous nodes in the wooden material, but also instantiates new nodes like the Voronoi Texture node with appropriate parameters to match the input text description (e.g. see the line setting voronoi\_texture\_1.inputs\[‘Randomness’\], with the comment, “# Eliminate randomness to create sharper edges”). See top left of Figure [14](#Pt0.A1.F14) for the original text description.

Figure [22](#Pt0.A3.F22) shows the size of the code edits at each iteration of a $4\times 8$ version of BlenderAlchemy, measured in terms of the total number of characters added/deleted (Figure [22a](#Pt0.A3.F22.sf1)), and the number of lines added/deleted ([22b](#Pt0.A3.F22.sf2)). The size of the edit of the best of iteration $i$ is measured with respect to the best of iteration $i-1$, starting at the input script of the wooden material.

We see that even though the restrictions of edits to tweak and leap edits are not strictly enforced in our procedure (and only softly done through VLM prompting), the distribution of edit size measured in both ways suggest that (1) the size of leap edits are substantially larger than those of tweak edits, and that (2) our method of oscillating between tweak and leap edits (tweaking for iterations 1 and 3, leaping for iterations 2 and 4) allows the distribution of edit size to spend every other iteration looking more similar to either tweak or leap edits. Interestingly, consistently across all the graphs shown, even when our method is producing leap edits, the average size is still lower than those of leap-only edits. We suspect that this is because tweaking in iterations (3 and 4) gets the material closer to the desired outcome, and the need for radical changes is lowered in the 2nd and 4th iterations, compared to the potentially destabilizing effects of leap-only edits.

## Appendix 0.D BlenderAlchemy Materials In Scenes

In this section we show the results of applying the material outputs of BlenderAlchemy onto meshes that we download from the internet. Skip to Figures [24](#Pt0.A4.F24),[25](#Pt0.A4.F25),[26](#Pt0.A4.F26),[27](#Pt0.A4.F27),[28](#Pt0.A4.F28), [29](#Pt0.A4.F29) to see the final visualizations. We start with a concise language description, like “demascus steel”, and then expand the description into a more detailed one by prompting GPT4, using the prompt in Figure [23](#Pt0.A4.F23), following the semantic-upsampling idea in \[[25](#bib.bib25)\].

As the outcome of this, here’s the list of (expanded) language descriptions that we use to synthesize the materials for this section:

1. 1\. 
Damascus Steel: Swirls of contrasting steely grays and blacks, interwoven to create a mesmerizing, wavelike pattern on the metal’s surface, exhibiting a unique blend of toughness and flexibility with a semi-matte finish.
2. 2\. 
Brushed Aluminum: Present a sleek, matte finish with fine, unidirectional satin lines, exuding an industrial elegance in shades of silver that softly diffuse light.
3. 3\. 
Surface of the Sun: Envision a vibrant palette of fiery oranges, deep reds, and brilliant yellows, swirling and blending in a tumultuous dance, with occasional brilliant white flares erupting across a textured, almost liquid-like surface that seems to pulse with light and heat.
4. 4\. 
Ice Slabs: Crystal-clear with subtle blue undertones, showcasing intricate patterns of frozen bubbles and fractures that glisten as they catch the light, embodying the serene, raw beauty of nature’s artistry.
5. 5\. 
Tron Legacy Material: A sleek, electric blue and black surface with a high gloss finish, featuring circuit-like patterns that glow vibrantly against the dark backdrop, evoking the futuristic aesthetic of the Tron digital world.
6. 6\. 
Paint Splash Material: A vibrant array of multicolored droplets scattered randomly across a stark, matte surface, creating a playful yet chaotic texture that evokes a sense of spontaneity and artistic expression.
7. 7\. 
Rusted Metal: A textured blend of deep oranges and browns, with irregular patches and streaks that convey the material’s weathered and corroded surface, giving it a rough, tactile feel.

Since BlenderAlchemy requires a starter material script as input, we choose this for each of the above among (1) available procedural materials in Infinigen \[[36](#bib.bib36)\] and (2) materials BlenderAlchemy has synthesized thus far. For the starter materials for each, the following were decided manually:

1. 1\. 
Damascus Steel: We start from the metallic swirl material (previously synthesized by BlenderAlchemy from an input wood material – see main paper).
2. 2\. 
Brushed Aluminum: We start from the metallic swirl material (previously synthesized by BlenderAlchemy from an input wood material – see main paper).
3. 3\. 
Surface of the sun: we start from the acid trip material (previously synthesized by BlenderAlchemy from an input wood material – see main paper).
4. 4\. 
Ice Slabs: we start from the chunky rock material from the Infinigen \[[36](#bib.bib36)\] procedural material library.
5. 5\. 
Tron Legacy Material: we start from the acid trip material (previously synthesized by BlenderAlchemy from an input wood material – see main paper).
6. 6\. 
Paint Splash Material: we start from the celestial nebula material (previously synthesized by BlenderAlchemy from an input wood material – see main paper).
7. 7\. 
Rusted Metal : We start from the stone material from the Infinigen \[[36](#bib.bib36)\] procedural material library.

We use a 4x8 version of Blender Alchemy with visual imagination enabled. Look at Figures [24](#Pt0.A4.F24), [25](#Pt0.A4.F25), [26](#Pt0.A4.F26) for the application of the brushed aluminum, paint splash and Tron Legacy materials applied to a McLaren. Figures [27](#Pt0.A4.F27) and [28](#Pt0.A4.F28) show the application of the ice slabs and surface-of-the-sun materials onto a product visualization of a pair of Nikes. Finally, Figure [29](#Pt0.A4.F29) shows the application of Damascus steel and rusted metal onto two different katanas within an intriguing scene. All scenes are created using assets found on BlenderKit \[[3](#bib.bib3)\].

## Appendix 0.E Societal Impact

##### Impact on the creative community.

Blender is the most popular free and open sourced 3D creation suite for both professional and hobbyist 3D designers, and has developed a huge community of artists (r/blender has, as of March 2024, close to 1.2 million members \[[7](#bib.bib7)\]) and developers (the Blender github has 4.1K followers, and 134K commits to their official Blender repo \[[1](#bib.bib1)\]). Community efforts like Blender open movies ( [https://studio.blender.org/films/](https://studio.blender.org/films/)) not only demonstrate the versatility and expressive power of the tool itself, but also the collective drive of human imagination. Lowering the barrier to entry for the regular user to participate in such community art projects is the main motivation of BlenderAlchemy. BlenderAlchemy does not (and does not intend to) replace the intention of the human creator, and is the reason why we’ve made the starting point of BlenderAlchemy an existing project file, and a specification of intent. This is in contrast to all the other works like \[[15](#bib.bib15), [2](#bib.bib2), [46](#bib.bib46), [57](#bib.bib57)\], which attempt to generate everything from scratch. The goal of this project is not about the creator doing less as much as it is about enabling the creator to create more.

##### Systematic Biases.

LLMs and VLMs have inherent biases that are inherited by BlenderAlchemy. For now, safeguarding against such biases from making it into the final 3D creation requires the careful eye of the human user in the process – the fact that edits are made directly in Blender means that an established UI already exist to correct / remove / reject problematic edits. The multi-hypothesis nature of the edit generator also allows multiple possibilities to be generated, increasing the chances that there is one that is both usable and unproblematic.

## Appendix 0.F Limitations

##### Cost and speed of inference

Our system uses state of the art vision-language models. We’ve demonstrated this with GPT-4V, which as of March of 2024, remains very expensive and high-latency. For each of the material examples shown in the paper synthesized by a $4\times 8$ dimensional system, the cost stands at just under $3 per material, the bulk of which is spent on the edit generator $G$. In practice, it’s likely that BlenderAlchemy will need to synthesize many candidate materials for one to be usable for the end product, further increasing the average costs per usable material. Beyond optimizing our system further (e.g. instead of pairwise comparisons for the visual state evaluator, ask it to choose the best candidate in batches), we expect that the cost and speed of VLMs will substantially improve in the near future. Efforts that develop applications that can run large pretrained models locally \[[6](#bib.bib6)\] also hold promise that we can further lower the latency/costs by running open-source pretrained models locally, concurrently with 3D design processes.

##### Library of skills

##### Edit-only

We’ve made editing 3D graphics our main objective, and though the method can, in theory, be trivially extended to iteratively edit an initial empty scene into the full generated scene, we do not demonstrate this. We believe that stronger VLMs than what exists today will be necessary to do end-to-end generation without humans in the loop, unless such generation is done in simple settings like \[[57](#bib.bib57)\] and \[[46](#bib.bib46)\].

##### VLM not fine-tuned to Blender scripting

GPT-4V still hallucinates when producing Blender python code with imports of libraries that don’t exist or assigning values of the wrong dimensions to fields. In such cases, our system does rejection sampling of edit generations based on whether errors are returned when run in Blender, but such a method can incur penalties in runtime and cost. Future work can look to fine-tune on real and synthetic datasets of Blender scripts and resultant visual outputs. We believe in such cases, the iterative refinement procedure of BlenderAlchemy may likely still be useful due to the inherent multi-step, trial-and-error nature of human design process in pursuit of a vague intent specification.
