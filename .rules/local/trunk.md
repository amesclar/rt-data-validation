## Trunk

`develop` is the trunk and `master` is the release branch.

The default branch moved to `develop` on 2026-12-01: the API reports `default_branch` as `develop`,
at 6c90522, so a clone lands on the maintained tree instead of the four-month-old generation that
`master` (615cd2) still holds.

If the owner prefers a single branch, fast-forward `master` to `develop`'s tip and drop `develop`
instead. Do not leave both as they stand: that is the defect, not a choice, and nothing in the
repository presents `master` as the current tree.

Reason: the epic keeps one entry point on the trunk, and every gate, pin and doc in this onboarding
is written against the surviving module, which only `develop` has.
