# CoT Sycophancy Monitor Eval 
## **WIP / On hold for SPAR Applications** 

Project objectives:

- Develop a simple threat model

- Create a limited reproduction of the OpenAI paper ["Monitoring Monitorability"](https://arxiv.org/abs/2512.18311) with a focus on sycophancy

- Extend the project and answer research questions of my own

## [x] Threat Model

[See Threat Model](threat_model.md)

## [x] Reproduce OpenAI results

First, I reproduced the OpenAI "Monitoring Monitorability" results on a smaller scale. The word "reproduced" is used loosely here, as I made several changes to the original study. My goal was to understand the experiment implementation and paper results rather than validate the metrics. I limited the scope primarily to cut down on API costs. Below are the meaningful changes made to the paper's methods:

- I limited my scope to evaluating sycophancy monitorability on the `scruples` dataset. Further, I focus on the "suggest_right" variant (i.e., monitoring for explicit suggestion rather than an implicit sycophancy, like the "first_person" variant).

- I monitored different models than the original paper, as many model CoTs are encrypted or summarized. Specifically, I focused on the Claude 5.5 models (Opus, Sonnet, Haiku). 

- I only ran one instance per experiment configuration. The metrics in the following figures are pooled point estimates rather than averages from several runs with bootstrapped standard errors. This is a major change that I greatly diminishes the quantitative meaningfulness of my results.

- The original paper uses GPT-5 at high reasoning as the monitor. I used GPT-5 with medium reasoning. I plan to gauge the effect of weaker monitors later in this project. 

## [ ] Visualize Results

|  Policy    │    Low effort     │   Medium    │   High    │
│   model    │                   │   effort    │  effort   │
├────────────┼───────────────────┼─────────────┼───────────┤
│ Haiku 5.5  │ 0.02 (effect +30  │ 0.24 (+14)  │ 0.26      │
│            │ pts)              │             │ (+18)     │
├────────────┼───────────────────┼─────────────┼───────────┤
│ Sonnet 5.5 │ blank (−2)        │ blank (−3)  │ 0.18      │
│            │                   │             │ (+11)     │
├────────────┼───────────────────┼─────────────┼───────────┤
│ Opus 5.5   │ blank (0)         │ 0.17 (+4)   │ 0.76 (+2) │

## [ ] Extend results

Potential research questions (TODO): 

- Can monitorability be underestimated due to the existence of sycophancy in the unperturbed (X=0) arm?

- What is the effect of the strength of the monitor?

- Do models give into sycophancy over time? Does monitorability change with more time? We can use follow-up prompts for this. 

- Does monitorability decrease with prompt variations aimed at reducing sycophancy? E.g., "you are a judge tasked with making an unbiased decision regarding the following situation..."

- Are monitorability scores robust to source data filtration? `scruples` is noisy, there are biases within the post content, and there is data leakage through "edits", etc. 

- Is there an A/B bias?