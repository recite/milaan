# How Milaan codes a discrepancy

Edit the [reason codebook](reason_codes.csv) to change an assignment rule or select a measured example. Edit the [judgment ledger](labels.csv) to change a case label. Each row identifies a pair of runs and the reported quantity, the evidence for its first divergence, and its measured consequence. The published ledger covers the 39 flagged primary survey pairs and two additional examples used in the README. The 765 primary comparisons, including agreements, can be inspected in the [pair table](../survey500/results/pairs.csv).

Assign the earliest demonstrated cause. Use a secondary stage only when a difference persists after aligning the first. Use `unresolved` when the available checks cannot locate the cause. Record intent separately as same, different or unclear. Record whether the analyst supplied the choice, the software selected a default, a mathematical property specifies the result, or the basis is ambiguous. A material consequence needs an observable implication on the stated task. A small numerical difference alone is insufficient.

The inference example comes from the published Newey–West benchmark. The output example comes from a recorded survey amendment. Both illustrate a code and sit outside the primary survey counts. These counts describe the tested inputs and settings.

From the repository root, run `python3 findings/readme.py` to refresh the README. Run `python3 findings/readme.py --check` to compare it against its sources. The check verifies that every flagged primary pair has exactly one label, each example has the stated stage and a source file, and the displayed table matches the data.
