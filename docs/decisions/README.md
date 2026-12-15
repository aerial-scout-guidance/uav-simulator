# Decision records

Short records of design decisions and resolutions of gaps or errata in the source papers. They feed directly into the thesis, so every non-obvious choice the implementation depends on gets one.

## When to write one

- A paper leaves a parameter unspecified or contains an inconsistency and the code needs a value.
- A design choice affects several modules or the comparison of methods (conventions, time step, observation representation).
- A supervisor question has been answered.

## How

1. Discuss in an issue created from the **Decision** template.
2. Copy `0000-template.md` to `NNNN-short-title.md` with the next free number.
3. Link the record from the issue and from the code that implements it.

Records are not edited after acceptance; a changed decision gets a new record that supersedes the old one.
