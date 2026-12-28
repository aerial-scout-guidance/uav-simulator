# Decision records

Short notes on what we decided, when and why, so that we still know it when we write the
thesis. There are no statuses and no approval process: a record in `main` is what we
currently do.

## When to write one

- We choose something that affects many parts of the code or the results.
- A paper leaves out a value or contradicts itself, and we have to pick one.
- The supervisors answer a question.

If you would not wonder about it in half a year, skip it.

## How

1. Copy `0000-template.md` to `NNNN-short-title.md` with the next free number.
2. Fill it in with a few plain sentences per section. Half a page is enough.
3. Add it in the same PR as the code it describes.

In code and issues, refer to a record as `ADR-NNNN`, so that `git grep ADR-NNNN` finds
every place that depends on it.

## Changing a decision

Edit the record so that it describes what we do now, and add a line under **Edits** with
the date, what changed and why. Git keeps the old version.

Before merging the change:

- find the code that depends on it with `git grep ADR-NNNN` and update it;
- run the tests;
- check whether earlier results, recordings or trained agents are still valid. If not, say
  so in the note.
