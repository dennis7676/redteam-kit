# Redteam Kit plugin

Ask for a counter-review before handing off a plan, instructions or a result, or when comparing options. Start with `/redteam-kit:redteam-kit` and specify the project, target, goal and executor vendor.

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/main.py" example` where the plugin variable is available. The tool needs Python 3.9 or later on macOS or Linux. It only prints reviewer instructions. Confirm the sharing scope before handing off any files.

From a full checkout, see the [English guide](../../README.en.md), [한국어 안내](../../README.md) and [decision rules](../../docs/format.md).

## Install

The plugin requires the Claude Code CLI. Register the marketplace by repository name and install the plugin. From a local checkout, replace the repository name in the first line with `./`.

```sh
claude plugin marketplace add dennis7676/redteam-kit
claude plugin install redteam-kit@redteam-kit-catalog
```

Open a new session and enter `/redteam-kit:redteam-kit`.

Local checks covered unit tests on two Python versions, the example and validation of both manifests. With Claude Code 2.1.353, we registered the marketplace from a local checkout, installed the plugin and invoked the skill in a session to reproduce the example output. After publication we also cloned the public repository, ran the example and tests from that clone, and registered the marketplace by repository name and installed the plugin. Automatic integration with a live reviewer model remains unverified.

## Update

Run `git pull --ff-only` in the checkout, then update the marketplace and plugin.

```sh
claude plugin marketplace update redteam-kit-catalog
claude plugin update redteam-kit@redteam-kit-catalog
```