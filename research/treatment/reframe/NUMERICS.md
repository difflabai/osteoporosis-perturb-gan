# Training failure before testing any listed effects

17 December 2026. In the original seed 22 run, step **7** of 1,200 failed in the released Unified v17 prior's Cholesky computation. The matrix was not positive definite (batch element 4, leading minor 16). There is no list for that attempt. Reproduce with `python -B fit.py 22 --original` on this CPU stack.

As in [the plan](PLAN.md), reverse the input order of the 24 examples for this seed only and rerun once. Keep every feature, step, seed, comparison rule and budget. This changes the order of examples in the training minibatches. Even a complete retry cannot satisfy our two-run reliability requirement. The reversed-order run remains a separate sensitivity analysis. No library changes.
