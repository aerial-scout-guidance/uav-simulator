# Decision records

Short records of design decisions and resolutions of gaps or errata in the source papers. They feed directly into the thesis, so every non-obvious choice the implementation depends on gets one.

## When to write one

- A paper leaves a parameter unspecified or contains an inconsistency and the code needs a value.
- A design choice affects several modules or the comparison of methods (conventions, time step, observation representation).
- A supervisor question has been answered.

## How

1. Discuss in an issue created from the **Decision** template.
2. Copy `0000-template.md` to `NNNN-short-title.md` with the next free number.
3. Link the record from the issue, the PR and the code that implements it (see below).

Records are not edited after acceptance; a changed decision gets a new record that supersedes the old one.

## Referencing

A record is referred to as `ADR-NNNN`, where `NNNN` is its file number. Use exactly this form everywhere so that `git grep ADR-0003` finds every place that depends on a decision.

- **Issue:** the Decision issue links the record file once it exists.
- **PR:** the *Decisions* section of the PR template lists the records the PR adds, implements or supersedes.
- **Code:** one comment at the place that implements the decision, e.g. `# ADR-0003: fixed dt = 0.01 s` (or the docstring of the function). A `TODO(decision)` is replaced by this reference once the record is accepted.
- **Records:** a new record that replaces an old one names it in its *Supersedes* field, and the old record's status is changed to `superseded by ADR-NNNN`. This status change is the only edit allowed on an accepted record.
- **Commits:** optional, `ADR-NNNN` in the message body when a commit implements a decision.
