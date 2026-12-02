# Contributing

Hello. I am the elf currently holding the on-call phone. It is also the pager, the inventory scanner, and, since the budget review, the office thermostat. Thank you for helping.

1. Reproduce the behavior with `python3 -m unittest discover -s tests -v`. Four tests currently fail; this is known and visible to CI.
2. Read the relevant module's contract, its tests, and the fictional production log. Please investigate before proposing a fix. The previous team called this step "velocity reduction" and then spent three weeks finding a missing crate.
3. Make a focused change and run the relevant tests and full suite. Keep existing assertions honest. A green build obtained by deleting the sleigh is not a delivery optimization.
4. For incident work, copy `incidents/REPORT_TEMPLATE.md` to a new report and record evidence, impact, and verification. Use invented data only.
5. Describe what changed and how you verified it in your pull request. Mrs. Claus reviews for correctness; Santa reviews for adjectives.

No dependencies, services, keys, or elaborate frameworks, please. We have enough moving parts and most of them have antlers.
