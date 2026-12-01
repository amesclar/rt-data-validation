## Trunk

`develop` is the trunk and `master` is the release branch.

master is the repository's default branch today, four months behind and holding the first generation
of the tool, so a clone gets a tree that does not run. develop carries every commit since 2025-12-24 and
the surviving module. The default branch must be moved to develop in the repository settings; no command
in this repository can change it, so it is an owner action, and until it lands a clone still gets master.

If the owner prefers a single branch, fast-forward master to develop's tip and drop develop instead. Do
not leave both as they stand: that is the defect, not a choice.

Reason: the epic keeps one entry point on the trunk, and every gate, pin and doc in this onboarding is
written against the surviving module, which only develop has.
