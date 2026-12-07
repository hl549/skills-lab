---
name: test-driven-development
description: Use when developing behavior with regression tests.
version: 2.0.0
---


# Test-driven development

Triggers: TDD, red-green-refactor, regression test, behavior-first development.

1. State one observable acceptance behavior, including relevant error/boundary cases. Choose a test at the level that owns the contract; avoid duplicating implementation details or requiring one test per function.
2. For new behavior, write a focused failing test and run it. Confirm it fails for the intended missing behavior, not a syntax/import/setup error. For existing code, preserve it and add characterization/regression coverage. If it already passes, demonstrate sensitivity with a temporary mutation or reproduce the pre-fix revision in an isolated worktree; revert only the temporary mutation.
3. Implement the smallest maintainable change that meets the contract. Run the focused test and related checks; inspect assertions and outputs rather than trusting a green indicator alone.
4. Refactor with coverage intact. Run required repository checks and broaden to integration/full-suite tests according to impact, shared interfaces and repository policy. Repeat after meaningful changes or failures, not as an unconditional ritual.
5. Report commands, versions, results, failure identities and untested risks. Tests increase confidence; they do not prove every execution correct. Reversible cosmetic changes may be verified by inspection/rendering instead of low-value tests.

Never delete useful code or user edits because tests were written afterward. Preserve the baseline and use regression evidence. Mocks should isolate true boundaries; avoid tests that merely assert the same implementation steps. See [behavioral examples](references/behavioral-examples.md) for red/green/refactor teaching.
