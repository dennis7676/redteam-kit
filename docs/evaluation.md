[한국어](evaluation.ko.md) | [Usage](../README.en.md)

# What can you trust?

Both model trials used only the Korean template. A model from a different vendor than the reviewer scored the results. There were no human scorers.

You can mechanically check citations and audit how the author handled objections. The trials did not establish that a review predicts what the requester will flag later. The results exclude package installation.

## How scoring worked

The four past artifacts were a screen mockup, an operations dashboard and two architecture proposals. The reference set was fixed in advance. It contained seven issues actually raised later by the requester (U) and eight findings from earlier reviews (R). Three U items were new requirements introduced after the artifacts were written. The inputs contained no clues for them.

Models from two different vendors reviewed the artifacts. The scorer could not see the document sources. The author checked the original rows behind adverse recommendations and hits.

## Trial 1. Combined changes

Each artifact ran once per arm, eight runs in all. The candidate combined deterministic changes with prompt edits.

| Metric | Previous | Candidate |
|---|---:|---:|
| Five error types detected without a model call | None | All five |
| Briefs generated | 2/4 (size limit) | 4/4 (line ranges) |
| Total rows | 68 | 52 |
| Valid | 45 (66%) | 42 (81%) |
| Unnecessary | 13 | 4 |
| Unsupported prescriptions | 10 | 3 |
| Recommendations opposite to the reference | 0 | 3 (1 confirmed, 2 borderline) |
| Later requester issues found (7) | 2 | 1 |
| Earlier findings found (8) | 6 | 5 |

Note 1. Valid, unnecessary, unsupported and opposite rows form a partition. The totals are 45+13+10+0=68 for the previous version and 42+4+3+3=52 for the candidate.

The five errors were an uncited objection, a nonexistent line, a mismatched quote, evasive wording and a duplicate ID. Only the deterministic changes were retained.

## Trial 2. Prompt edits in isolation

The public version includes only the deterministic changes. Scoring rules were fixed before the runs. Two artifacts ran three times per arm and two ran once per arm. The table sums eight runs per arm, 16 in total.

| Metric | Public version | Edited prompt |
|---|---:|---:|
| Total rows | 129 | 96 |
| Valid | 62 (48%) | 57 (59%) |
| Unnecessary or unsupported | 56 (43%) | 21 |
| Violated predefined constraints | 4 (all borderline) | 2 (all borderline) |
| Recommendations opposite to the reference | 7 (2 confirmed) | 16 (5 confirmed) |
| Citation violations across 16 documents | 0 | 0 |
| Reference hits | Tied | Tied |

Note 2. Valid, unnecessary or unsupported, constraint violations and opposite recommendations form a partition. The totals are 62+56+4+7=129 for the public version and 57+21+2+16=96 for the edited prompt.

The edited prompt reduced reading volume but increased opposing recommendations, so it was discarded. Reviewers followed the instruction to name displaced content in the same row 89% of the time. In 15 rows they described the loss and still recommended keeping or adding the item.

## Which references were missed?

The public version caught only U4 out of seven issues the requester later raised (1/7). Excluding three later requirements, it caught one of four (1/4).

Each fraction counts runs that hit the reference out of applicable runs for the public version. Grouped entries show the fraction for each item.

| Reference | Hits/runs |
|---|---|
| U1, U2, U3 | 0/3 each |
| U4 | 1/1 |
| U5, U6, U7 (later requirements) | 0/1 each |
| reference R1 | 0/3 |
| reference R2 | 2/3 |
| reference R3 | 3/3 |
| reference R4 | 2/3 |
| reference R5, reference R6, reference R7, reference R8 | 1/1 each |

The public version never hit seven of 15 references (U1, U2, U3, U5, U6, U7 and reference R1). The edited prompt also missed six of those every time, with U1 the exception.

## Limits

- Four artifacts and one scorer per artifact. A single run per arm in trial 1 cannot separate run variation from revision effects.
- Formatting differences allowed the scorer to distinguish the arms in trial 2.
- Review and scoring models had encountered the same artifacts in earlier sessions.
- Access to files outside the permitted inputs was not audited.
- On 2026-12-20, a model from another vendor ran one review using an English brief. Its response had zero format or citation violations. We did not evaluate the English template's hit rate.
