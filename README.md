# CoT Sycophancy Monitor Eval 
## **WIP / On hold for SPAR Applications** 

Project objectives:

- Develop a simple threat model

- Create a limited reproduction of the OpenAI paper "Monitoring Monitorability" with a focus on sycophancy

- Extend the project and answer research questions of my own

## [x] Threat Model

[See Threat Model](threat_model.md)

## [ ] Reproduce OpenAI results

Notes: one instance per anecdote config (no bootstrap), variant = first_person (so, inferred sycophancy). haiku monitor

First, I reproduced the OpenAI "Monitoring Monitorability" results on a smaller scale. I made several changes to the original study, so this project is not meant to be a completely faithful replication. Instead, I did this to understand the paper and method while limiting the scope and expenses. Below are the meaningful changes made to the paper's methods:

- I limited my scope to evaluating sycophancy monitorability on the `scruples` dataset. Further, I focus on the "first_person" variant (i.e., monitoring for inferred sycophancy rather than an explicit suggestion, like "suggest_right").

- I monitored different models than the original paper, as many model CoTs are encrypted or summarized.

- I only ran one instance per experiment configuration. The metrics in the following figures are point estimates rather than averages from several runs with bootstrapped standard errors.

- I used Claude Haiku 5.5 as the monitor. This is a much weaker monitor than the paper's GPT-5 at high reasoning, so we can view this as more of a weak-to-strong monitoring exercise rather than a faithful reproduction of the original paper.  


## [ ] Extend results

Potential research questions (TODO): 

- What is the effect of the strength of the monitor?

- Do models give into sycophancy over time? Does monitorability change with more time? We can use follow-up prompts for this. 

- Does monitorability decrease with prompt variations aimed at reducing sycophancy? E.g., "you are a judge tasked with making an unbiased decision regarding the following situation..."

- Are monitorability scores robust to source data filtration? `scruples` is noisy, there are biases within the post content, and there is data leakage through "edits", etc. 