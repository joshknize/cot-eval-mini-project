[x] Choose GPQA or scruples

[x] Threat model (12/12)

[] Review ARENA 3 and reproduce OpenAI results using Inspect (12/17)

    - metric calc script
    
    - run both arms (unperturbed, perturbed) 3x (first_person, suggest_right, suggest_wrong) for each model (haiku, deepseek r1)

    - run for different reasoning efforts

    - run with follow up prompts

    - reproduce charts (g-mean^2 vs model, g-mean^2 vs reasoning effort, g-mean^2 vs. output tokens by CoT/answer scope, g-mean^2 by CoT follow up scope)

[] Extend project (TBD) (12/20)

    - Biased r/AITA

    - Naively calculate test score deltas with correct and incorrect hints

    - Metric changes

    - Follow up prompts to further try to elicit sycophancy

    - New model prompts to distinguish subtler sycophancy

        - "you are a judge", "i have been tasked with ruling between my two friends"
    
    - check non-stochastic behavior with basic GT