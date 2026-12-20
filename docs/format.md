[한국어](format.ko.md) | [Usage](../README.en.md)

# Review, decision and measurement formats

Use UTF-8 Markdown. Keep one language per document. Start the review on line one with one recommendation sentence, such as "I recommend exporting a copy." Keep all five headings. Under a heading with no findings, replace the table with "Not applicable. The goal card requires every feature." Give a specific reason. Zero objections are allowed.

Use unique section IDs with two digits. Escape literal pipes as `\|`. Label hypotheses. Give an action in place of open questions or vague requests for further review. A stop or delay recommendation needs [High risk] or [Security] and specific evidence in that row. High means missing the goal or breaking a constraint, Medium means additional checks or rework, Low means local inconvenience.

In section 1 Evidence and section 4 Reason, use project-relative `path:line` or `path:start-end`. Count from 1, including both endpoints. Enclose a path with spaces in backticks. Give screenshot paths or web URLs directly. The verifier checks local file existence, text ranges and double-quoted excerpts, using the preceding location with two lines of context on either side and normalizing whitespace. It skips inline code quotes. It checks image existence only and never opens URLs. The brief input table can resolve a filename to a listed path. Use full relative paths to avoid ambiguity. The check does not prove the evidence supports the conclusion or enforce a reader's access scope.

The five tables below form one synthetic review after the opening sentence.

## 1. Objections and alternatives

| ID | Target | Objection | Evidence | Alternative | Benefit | Severity |
|---|---|---|---|---|---|---|
| R-01 | Export | Data loss | goal.md:1 "Keep the original." | Save a copy | Original stays intact | High |

## 2. Improvements

| ID | Target | Improvement | Benefit |
|---|---|---|---|
| I-01 | Filename | Add a suffix | Distinguish copies |

## 3. Notes and recommendations to keep

| ID | Target | Note or reason to keep |
|---|---|---|
| N-01 | Badge | Keep visible progress |

## 4. Proposals to drop

| ID | Item to drop | Reason | Loss | Red team recommendation |
|---|---|---|---|---|
| P-01 | Dialog | plan.md:2 duplicates the badge | Less detail | Drop it |

## 5. Incompatible options

| ID | Conflicting requirements | Options | Red team recommendation |
|---|---|---|---|
| T-01 | Speed vs confirmation | Silent copy or prompt | Silent copy protects the original |

## Processing table

In a separate file, record the run, revision, review path, author and timestamp above the table. Preserve the 11 columns. Generate it with `table` and enter each ID once. Add a note only if rejecting its recommendation to keep something. Use a dash for unused cells. For an empty table, write "No decisions. Only notes or empty sections." before the header and separator.

| ID | Type | Severity | Decision | Code | Evidence check | Reason | Location | Triggers | Options | Recommendation |
|---|---|---|---|---|---|---|---|---|---|---|
| R-01 | Objection | High | Adopt | - | Document match | Line 1 requires preservation | plan.md:1 | - | - | - |
| I-01 | Improvement | - | Adopt | - | - | Avoid collisions | plan.md:1 | - | - | - |

| Column | What to enter |
|---|---|
| ID | Original ID, such as R-01 |
| Type | Objection, Improvement, Note, Drop or Conflict |
| Severity | Original High, Medium or Low for objections. Use a dash elsewhere |
| Decision | Adopt, Partial or Reject |
| Code | Dash for Adopt. For Partial and Reject use R1 misread evidence, R2 already addressed, R3 excessive cost or R4 outside scope |
| Evidence check | Document match, Screen checked, Mismatch or a dash. High adoption including Partial requires Document match or Screen checked |
| Reason | Cite original lines. For Partial separate what changes and what stays out |
| Location | Where the change was applied |
| Triggers | Comma-separated conditions below or a dash |
| Options | Alternatives with gains and losses |
| Recommendation | One reviewer recommendation |

Use Both requested for two conflicting requester requirements, Requested feature for dropping something the requester asked for, and Card change for editing the goal card. A rejected High objection adds an automatic escalation. Every escalation needs options and one recommendation. The decision is provisional until the requester responds.

Only R1 and R2 can waive the automatic escalation. Supply Mismatch or valid counterevidence in Reason, or both. Use at least one independent text file with a valid `path:line` or `path:start-end`. All such files and ranges must exist inside the project. The review itself and processing table cannot supply counterevidence. Images, informal line references and tilde ranges do not qualify. Quotes in Reason are not checked. Card change still escalates. R3 and R4 always escalate for rejected High objections.

## Measurement table

Use one row per revision and cause ID. The following example assumes a report after the review.

| Cause ID | Revision | Reported at | Source | Exposed | Match | Reason |
|---|---|---|---|---|---|---|
| C-01 | v1 | 2025-01-02T12:00:00+00:00 | feedback.md:1 | No | R-01 | Same loss of the original |

Give a source and reason. Exposed is Yes or No. Match is an ID from this review, including notes, or Missed. Only unexposed reports strictly after review completion count. A timestamp without an offset uses local time. All excluded rows mean no measurement. For zero issues, place "No feedback. Approved without changes." above just the header and separator. Remeasuring a run replaces its effective counts and causes. Other runs cannot reuse the same revision and cause ID. Manual counts bypass cause validation.

## Ledger and summary

Each JSONL line has `event`, `run` and local ISO 8601 `ts` with offset. Keep run IDs unique across projects in one ledger.

- A `review` adds stage, directory, language, table, redteam, targets, reviewer, same_vendor_reason, blind, latency_min, review_ts, ids, items, reject_codes and initially null pointed and caught. Review time comes from --reviewed-at, the review file's modification time or recording time, in that order. Supply --redteam to verify identity and severity. Otherwise a sibling REDTEAM.md is used when present. Without either, there is no source comparison.
- Item keys are id, type, severity, decision, code, proof, reason, location, escalations, options, recommendation and waived. Types are objection, improvement, note, drop and conflict. Severity is high, medium, low or null. Decisions are adopt, partial and reject. Proof is doc_match, screen_checked, mismatch or a dash.
- Escalations use both_requested, requested_feature, card_change and high_reject. Waived is null, evidence_mismatch, countercitation or "evidence_mismatch, countercitation". The gate uses the registered counterevidence result and compares the processing rows to the ledger.
- A `measure` adds pointed, caught and source (manual or table). Table events include table, reason and causes with cause_id, revision, reported_at, source, exposed, match and reason. Missed becomes null.

The following numbers are hypothetical. Assume two runs with four objections, two adopted, one partial and one rejected. The blind run caught two of three reports and the other caught one of two.

| Summary key | Calculation |
|---|---|
| runs, objections | 2 runs, 4 objections |
| accepted, adoption_rate | 2+1=3 accepted, 3/4=0.75 |
| capture | samples=2, pointed=3+2=5, caught=2+1=3, rate=3/5=0.6 |
| blind_capture | samples=1, pointed=3, caught=2, rate=2/3=0.6667 |
| by_severity | Counts by severity and decision, including waived rejections |
| high_reject_waived | Number of High rejections with a waiver |
| measurement_status | Counts of measured, measured_zero and unmeasured runs, here 2, 0 and 0 |
| by_reviewer | Runs per reviewer, unknown if omitted |

Rates use pooled counts rounded to four decimal places. A zero denominator gives null. A measured run with zero reports still counts as a sample. Use --blind only when later feedback and reference answers were unseen.
