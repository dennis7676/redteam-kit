[한국어](README.md)

# Redteam Kit

Before shipping a plan, brief or result, ask another vendor's model for objections and alternatives. Create a review brief, compare citations with source files, record how you handled each objection and see which decisions need the requester.

## What you get

This synthetic example covers an export that could erase the original. The actual output shows 100% adoption because the example accepts its one objection.

```text
Synthetic review | Export a copy
BRIEF.md | plan | reviewer: openai (no model call)
REDTEAM.md | 5 findings | 0 format or citation violations
PROCESSING.md | 4 decisions | 0 escalations
Ledger | 1 run | 1/1 objections adopted
Adoption: 100% | Capture: unmeasured
Temporary project and ledger removed.
```

<details>
<summary>Example of all five review tables</summary>

I recommend exporting a copy.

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

</details>

The author records four decisions. The badge stays as recommended, so N-01 needs no row.

| ID | Type | Severity | Decision | Code | Evidence check | Reason | Location | Triggers | Options | Recommendation |
|---|---|---|---|---|---|---|---|---|---|---|
| R-01 | Objection | High | Adopt | - | Document match | Line 1 requires preservation | plan.md:1 | - | - | - |
| I-01 | Improvement | - | Adopt | - | - | Avoid collisions | plan.md:1 | - | - | - |
| P-01 | Drop | - | Reject | R4 | - | Outside export scope | - | - | - | - |
| T-01 | Conflict | - | Adopt | - | - | Keep both files | plan.md:1 | - | - | - |

There are no escalations because the author accepts the High objection, keeps the dialog, leaves the goal card intact and chooses between two design options the requester never required together.

## Try it in 30 seconds

The example creates English sample files and a temporary ledger, then cleans them up. It leaves your configuration and ledger untouched.

You need Git and Python 3.9 or later on macOS or Linux. Only the Python standard library is required.

```sh
git clone https://github.com/dennis7676/redteam-kit.git
cd redteam-kit
python3 plugins/redteam-kit/scripts/main.py example
```

## Install

**Standalone.** The [30-second example](#try-it-in-30-seconds) includes the clone command. You can go straight to [Run a review](#run-a-review).

**Claude Code plugin.** You need the Claude Code CLI. Register the marketplace by repository name and install the plugin. From a local checkout, replace the repository name in the first line with `./`.

```sh
claude plugin marketplace add dennis7676/redteam-kit
claude plugin install redteam-kit@redteam-kit-catalog
```

In a new session, enter `/redteam-kit:redteam-kit` and ask for a counter-review of your plan.

Local checks covered unit tests on two Python versions, the example and validation of both manifests. With Claude Code 2.1.353, we registered the marketplace from a local checkout, installed the plugin and invoked the skill in a session to reproduce the example output. After publication we also cloned the public repository, ran the example and tests from that clone, and registered the marketplace by repository name and installed the plugin. Automatic integration with a live reviewer model remains unverified.

## Run a review

Choose plan after drafting a plan, brief before handing off instructions, result to assess an interface or user experience, or fork to compare tradeoffs. Check for an existing decision record for this revision and stage first.

### Prepare and hand off

**1. Copy the plan and goal card into a temporary project.** Start at the root of the checkout and use the same terminal through step 9. Restarting from step 1 creates a fresh practice directory and ledger, so you can reuse the same run ID.

Each command uses a temporary configuration directory. The last step clears the three practice environment variables. If you already use these variables, practice in a separate terminal.

```sh
tool="$PWD/plugins/redteam-kit/scripts/main.py"
practice=$(mktemp -d)
export REDTEAM_KIT_DIRECTORY="$practice"
export REDTEAM_KIT_LEDGER="$practice/ledger.jsonl"
export REDTEAM_KIT_LANGUAGE=en
cp examples/en/plan.md examples/en/goal.md "$practice/"
```

**2. Generate a review brief.** The sample uses anthropic for both author and executor. The tool creates `v1/BRIEF.md` and prints the reviewer and result path.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" brief --stage plan --revision v1 --target plan.md --card goal.md --executor-vendor anthropic --out v1/BRIEF.md
```

Use project-relative paths for inputs, outputs and citations. Repeat `--target` and `--evidence` for multiple files. For large files, select a line range with `--section path:start-end`.

Include at least one goal card, transcript (`--log`), previous feedback (`--feedback`) or set of principles (`--principles`). The tool automatically checks for a transcript with the goal card's base name and the suffix `.log.md`. For `goal.md`, it looks for `goal.log.md`. It also checks the card's `cut_list`. Specify a separate list with `--cut-list`. For result, supply `--shots screen.png` or `--no-shots "No interface change"`.

**3. Save the review.** Share only the brief and permitted source material. Exclude self-assessments and preferred conclusions. If a command appears, inspect its arguments and sharing scope before running it yourself.

In a real review, save another vendor's model response in `v1/REDTEAM.md`. For practice, copy the sample response.

```sh
cp examples/en/REDTEAM.md "$practice/v1/REDTEAM.md"
```

### Check and record

**4. Check the format and citations.** The command at the bottom of the brief works as written only if the project contains this repository layout. When the tool lives elsewhere, as it does here, use the absolute path in `"$tool"`. Keep the directory and language you used for the brief.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" check --verify-cites --brief v1/BRIEF.md v1/REDTEAM.md --directory "$practice" --language en
```

Exit 1 means document violations. Exit 2 means a command error. Even after exit 0, read the evidence and assess the alternatives yourself.

**5. Generate an empty processing table.**

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" table --redteam v1/REDTEAM.md --out v1/PROCESSING.md
```

Fill in each decision and reason using the [processing table rules](docs/format.md#processing-table). For High objections, adoption or partial adoption requires Document match or Screen checked. For practice, replace the empty table with the four completed rows.

```sh
cp examples/en/PROCESSING.md "$practice/v1/PROCESSING.md"
```

**6. Record the decisions in the ledger.** Replace the sample reviewer and elapsed minutes with actual values for a real review. Use `--blind` only if later feedback and reference answers were unseen. Otherwise use `--no-blind`. Choose a run ID unique across the ledger.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" record --run export-v1-plan --stage plan --no-blind --latency-min 3 --table v1/PROCESSING.md --redteam v1/REDTEAM.md --target plan.md --reviewer openai
```

**7. Check what needs the requester's decision.** Escalate conflicting requester requirements, dropping a requested feature, changing the goal card and rejecting High objections. For a High rejection with reason code R1 (misread evidence) or R2 (already addressed), check the [exceptions](docs/format.md#processing-table). The sample returns an empty list, `[]`.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" escalations --run export-v1-plan
```

**8. Check the outgoing request.** Put `redteam: done v1/PROCESSING.md` between the opening pair of `---` lines in `request.md`. If you skipped review, use `redteam: skip reason`. Copy the prepared request for practice. The default gate warns only. With `--enforce`, omissions or errors return 2.

```sh
cp examples/en/request.md "$practice/request.md"
XDG_CONFIG_HOME="$practice/config" python3 "$tool" gate request.md --enforce
```

**9. Enter the counts manually.** Suppose the requester later flagged two issues and the review caught one. The summary shows 0.5 for `capture.rate`. To measure by cause, prepare a [measurement table](docs/format.md#measurement-table) and replace the manual counts with `--table v1/MEASURE.md`.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" measure --run export-v1-plan --pointed 2 --caught 1
XDG_CONFIG_HOME="$practice/config" python3 "$tool" summary
unset REDTEAM_KIT_DIRECTORY REDTEAM_KIT_LEDGER REDTEAM_KIT_LANGUAGE
```

For a follow-up brief in a real project, add `--feedback feedback.md --prev-run export-v1-plan`. Add `--no-measure "reason"` only if measurement is impossible.

## Apply it to your project

For a real project, omit the `XDG_CONFIG_HOME="$practice/config"` prefix from the practice commands. The `setup` command creates a user configuration file. It preserves an existing file. Run it from the checkout root. To review a different project, replace the dot with that directory's path.

```sh
tool="$PWD/plugins/redteam-kit/scripts/main.py"
python3 "$tool" setup --directory .
python3 "$tool" config
```

Your file is `redteam-kit/config.json` under XDG_CONFIG_HOME, normally `~/.config/redteam-kit/config.json`. The [sample configuration](config.example.json) uses a placeholder command. Keep credentials out of this file. The config command prints the settings.

For Korean, change `language` to `"ko"` in that file or run `export REDTEAM_KIT_LANGUAGE=ko`. For one round, pass `--language ko` to brief, check, table, record, measure and gate. Setup has no language flag.

| Key | Purpose | Default | Environment |
|---|---|---|---|
| version | Configuration schema | 1 | None |
| directory | Project root | . relative to home | REDTEAM_KIT_DIRECTORY |
| language | Brief and table language | en | REDTEAM_KIT_LANGUAGE |
| author_vendor | Author's vendor | anthropic | None |
| reviewers | Ordered entries with name and vendor. The tool only prints `command` and never runs it. | openai then google, each with matching vendor and empty command | None |
| ledger | Ledger file | Empty selects the default | REDTEAM_KIT_LEDGER |
| max_brief_kb | Limit for text without ranges | 40 units of 1,024 bytes | None |

Command arguments take precedence over environment variables, then your file, then defaults. If `--directory`, REDTEAM_KIT_DIRECTORY and the settings file are all absent, review and ledger commands use the working directory. In that case config and setup use your home directory. Config preserves an empty `ledger` and shows the effective path separately as `resolved_ledger`. Use `--ledger` to select a file for ledger operations.

## How the reviewer is chosen

The first configured entry outside both the author vendor (`--author-vendor`) and executor vendor (`--executor-vendor`) wins. With anthropic for both, the default choice is openai. With openai and anthropic, it is google. An eligible candidate rules out an exception.

Only when no candidate remains, provide both a name and a reason, for example `--reviewer separate --same-vendor-reason "No other candidate"`. Use a fresh session and pass both arguments to record as well. An empty command prints manual instructions. In the placeholder `your-reviewer-cli --input {brief} --output {out}`, both paths are shell-quoted.

## What worked and what failed

Both model trials used only the Korean template. A model from a different vendor than the reviewer scored the results. There were no human scorers.

Across eight runs in trial 2, the public version produced 129 review rows. Of those, 62 (48%) were valid and 56 (43%) were unnecessary or unsupported prescriptions.

The public version caught only U4 out of seven issues the requester later raised (1/7). Excluding three later requirements, it caught one of four (1/4).

See the [methods and full results](docs/evaluation.md). The tool supports mechanical citation checks and an auditable decision record. The trials did not establish that it predicts later requester feedback.

| Comparison | Result | Decision |
|---|---|---|
| Trial 1, previous vs candidate, 8 runs | Error types detected went from none to all five. Brief generation rose from 2/4 to 4/4. Requester hits fell from 2 to 1 and earlier findings from 6 to 5 | Keep only deterministic changes |
| Trial 2, public vs edited prompt, 16 runs | Rows fell from 129 to 96. Hits tied. Opposing recommendations rose from 7 to 16. Both arms had zero citation violations | Discard edited prompt |
| Public version misses | Never hit 7 of 15 references, including 3 later requirements with no clues in the inputs | Requester review remains necessary |

Note. Each row belongs to one class. Trial 1 counts valid, unnecessary, unsupported and opposite rows (45+13+10+0=68 and 42+4+3+3=52). Trial 2 counts valid, unnecessary or unsupported, constraint violations and opposite rows (62+56+4+7=129 and 57+21+2+16=96). All constraint violations were borderline.

- Four artifacts with one scorer each. One run per arm per artifact in trial 1 cannot separate variation from changes.
- Formatting revealed the arms in trial 2. Models had encountered the same artifacts in earlier sessions.
- Access outside permitted files was not audited.
- On 2026-12-20, a model from another vendor ran one review using an English brief. Its response had zero format or citation violations. We did not evaluate the English template's hit rate.

## Update and roll back

Use `git pull --ff-only` in your clone. If you installed the plugin, update it with both commands below.

```sh
claude plugin marketplace update redteam-kit-catalog
claude plugin update redteam-kit@redteam-kit-catalog
```

New keys are filled in memory. Your file stays unchanged. To roll back, use an earlier release in a separate folder.

The default ledger is `redteam-kit/ledger.jsonl` under XDG_STATE_HOME, normally `~/.local/state/redteam-kit/ledger.jsonl`. Check resolved_ledger for overrides. To reset, back up and remove the configuration and ledger files and clear environment overrides. Project documents remain.

## Questions and troubleshooting

| Message | What to do |
|---|---|
| Text without ranges exceeds the byte limit | Keep the source intact. Use a range such as `--section plan.md:1-2`. Ranged targets and evidence, and all screenshots, are excluded from the limit. |
| No eligible reviewer | Add another vendor or, only if no candidate remains, provide a name and reason. |
| Line range out of bounds or Quote mismatch | Compare hashes and modification times in the brief and check the path, lines and quote against the same revision. |
| High objections require Document match or Screen checked for adoption. | Check the document or screen and complete Evidence check. |
| Escalation requires options and a recommendation. | Give the gains and losses of each option and one recommendation. |

## What is excluded

No automatic reviewer execution or hooks. The tool makes no network calls. The author controls what goes to an external reviewer.

[Contributing](CONTRIBUTING.md) | [Private reporting](SECURITY.md) | [MIT](LICENSE)