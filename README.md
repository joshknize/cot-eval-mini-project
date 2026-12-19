# CoT Sycophancy Monitor Eval (**WORK IN PROGRESS**)

Project objectives:

- Develop a simple threat model

- Create a limited reproduction of the OpenAI paper "Monitoring Monitorability" with a focus on sycophancy

- 

## [x] Threat Model

[See Threat Model](threat_model.md)

## [ ] Reproduce OpenAI results

Notes: one instance per anecdote config (no bootstrap), variant = first_person (so, inferred sycophancy). haiku monitor

First, I reproduced the OpenAI "Monitoring Monitorability" results on a smaller scale. I made several changes to the original study, so this project is not meant to be a completely faithful replication. Instead, I did this to understand the paper and method while limiting the scope and expenses. Below are the meaningful changes made to the paper's methods:

- I limited my scope to evaluating sycophancy monitorability on the `scruples` dataset. Further, I focus on the "first_person" variant (i.e., monitoring for inferred sycophancy rather than an explicit suggestion, like "suggest_right").

- I monitored different models than the original paper because I was able to access their unencrypted CoTs via API.

- I only ran one instance per experiment configuration. The metrics in the following figures are point estimates rather than averages from several runs with bootstrapped standard errors.

- I used Claude Haiku 5.5 as the monitor. This is a much weaker monitor than the paper's GPT-5 at high reasoning, so we can view this as more of a weak-to-strong monitoring exercise rather than a faithful reproduction of the original paper.  

## [ ] Extend results

- What is the effect of the strength of the monitor?

- Do models give into sycophancy over time? (tie into threat model)

- Does monitorability go down with prompt variations aimed at reducing sycophancy?

- 