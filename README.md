# I'm Not AI — English

I'm Not AI — English is a portable agent skill for editing AI-assisted English without losing the writer's meaning, voice, technical precision, or natural rhythm. It is meant for the ordinary places where assisted writing needs a careful editorial pass: a quick message, a pull request or RFC comment, a technical explanation, or an article that needs better movement between ideas.

The goal is not to make prose perform “humanness.” It is to help the original writer sound more like themselves on a clear day.

Alongside structural and voice editing, the skill asks the host agent to inspect common sentence-level issues such as article choice, countability and agreement, idiomatic prepositions and collocations, pronoun reference, modifier placement, contractions, punctuation, and dialect consistency. These are contextual editing instructions, not an exhaustive grammar engine or a guarantee that every error will be detected.

For readability, it favors clear sentences, natural transitions, and genuine paragraph breaks over decorative dashes, backticks around ordinary words, or repeated label colons. Functional syntax and the writer's natural punctuation remain intact.

## Example: PR comment edit

A synthetic pull request comment from [`evals/fixtures/standard-technical.md`](evals/fixtures/standard-technical.md) (`standard` profile, `technical` register) compared against its recorded revision in [`evals/runs/v0.1/standard-technical.md`](evals/runs/v0.1/standard-technical.md), wrapped one sentence per line for display:

```diff
- At a high level, this change introduces a robust and scalable retry mechanism for webhook delivery.
- The key thing to understand is that retries are not simply about trying again; rather, they are about trying again intelligently.
- The worker now uses exponential backoff with full jitter, capped at 15 minutes, and stops after 8 attempts.
- We retry only 408, 429, and 5xx responses; other 4xx responses go directly to `dead_letter`.
- This distinction is important because not all failures are created equal.
+ This change adds a bounded retry mechanism for webhook delivery.
+ The worker uses exponential backoff with full jitter, caps each delay at 15 minutes, and stops after 8 attempts.
+ Retries are limited to 408, 429, and 5xx responses; other 4xx responses go directly to `dead_letter`.

- There is one caveat worth highlighting. `Retry-After` can be either delta-seconds or an HTTP-date, but this parser currently handles only delta-seconds.
- That matches all 37 responses in our two-week sample from ExamplePay, although I would not call the HTTP-date form impossible.
+ One caveat: `Retry-After` may be either delta-seconds or an HTTP-date, but the current parser handles only delta-seconds.
+ All 37 responses in our two-week sample from ExamplePay used delta-seconds, although the HTTP-date form is still possible.
  If the header is missing or malformed, we fall back to the computed delay.

- In summary, this approach provides a balanced, resilient, and future-proof foundation while avoiding unnecessary retries.
- I left the parser small on purpose.
+ I kept the parser small deliberately.
+ The result is a resilient retry path that avoids retrying every failure.
  I’d rather add HTTP-date support with a fixture from the wild than guess at timezone behavior in this patch.
```

Deterministic [`verify_fidelity.py`](im-not-ai-en/scripts/verify_fidelity.py) check on this pair: `status: pass`, 14/14 declared protected spans intact, 7/7 automatically extracted literals intact, 0 failures, 1,128 → 822 characters (exact `change_rate: 0.3138`). Generic framing and marketing language are removed while retry limits, response codes, header identifiers, caveats, and the author's closing judgment remain verbatim.

## Deterministic fidelity evaluation

All 10 synthetic fixtures pinned in [`evals/manifest.json`](evals/manifest.json) (schema v2) are verified deterministically by `im-not-ai-en/scripts/verify_fidelity.py` and `tests/test_eval_contracts.py`. Every case enforces `copy_ready: true` (no added editorial preamble or notes wrapper) alongside protected literals, declared spans, and Markdown structure checks.

| Case | Profile | Recorded run | `verify_fidelity.py` | Declared spans | Auto literals | Contract check | Chars (before → after) | Change rate (`exact`) |
| --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: |
| [`concise-workplace`](evals/fixtures/concise-workplace.md) | `concise` | `v0.1` | `pass` | 5/5 | 5/5 | `copy_ready` | 517 → 357 | `0.2243` |
| [`standard-technical`](evals/fixtures/standard-technical.md) | `standard` | `v0.1` | `pass` | 14/14 | 7/7 | `copy_ready` | 1,128 → 822 | `0.3138` |
| [`long-form-publication`](evals/fixtures/long-form-publication.md) | `long-form` | `v0.1` | `pass` | 10/10 | 4/4 | `copy_ready` | 3,250 → 3,005 | `0.1383` |
| [`standard-mixed-technical`](evals/fixtures/standard-mixed-technical.md) | `standard` | `v0.1.1` | `pass` | 12/12 | 13/13 | `copy_ready` | 794 → 688 | `0.2024` |
| [`concise-copyedit-workplace`](evals/fixtures/concise-copyedit-workplace.md) | `concise` | `v0.1.2` | `pass` | 10/10 | 1/1 | 8/8 defects removed | 348 → 353 | `0.0214` |
| [`standard-copyedit-technical`](evals/fixtures/standard-copyedit-technical.md) | `standard` | `v0.1.2` | `pass` | 15/15 | 6/6 | 8/8 defects removed | 572 → 481 | `0.1624` |
| [`long-form-dialect-rhythm`](evals/fixtures/long-form-dialect-rhythm.md) | `long-form` | `v0.1.2` | `pass` | 12/12 | 1/1 | 5/5 defects removed | 1,069 → 925 | `0.1605` |
| [`concise-clean-voice`](evals/fixtures/concise-clean-voice.md) | `concise` | `v0.1.2` | `pass` | 7/7 | 0/0 | `identity` no-op | 209 → 210 | `0.0024`\* |
| [`concise-symbol-light-workplace`](evals/fixtures/concise-symbol-light-workplace.md) | `concise` | `v0.1.4` | `pass` | 9/9 | 8/8 | 3/3 defects removed | 324 → 307 | `0.0333` |
| [`concise-functional-punctuation`](evals/fixtures/concise-functional-punctuation.md) | `concise` | `v0.1.4` | `pass` | 8/8 | 10/10 | `identity` no-op | 202 → 203 | `0.0025`\* |
| **Total (10 fixtures)** | — | `manifest v2` | **10/10 `pass`** | **102/102** | **55/55** | **24/24 removed; 2/2 identity** | — | — |

\* `test_eval_contracts.py` passes the fenced `Source` block and the raw recorded output file (which ends with a trailing newline) directly to `verify_fidelity.py`, giving `0.0024` and `0.0025`; excluding that trailing newline yields `0.0000` (exact byte identity, verified by `test_identity_contract_preserves_clean_prose_verbatim`).

Reproduce the full deterministic suite locally on Python 3.11 or 3.12:

```bash
python3 -m unittest discover -s tests -v
```

Every figure above comes strictly from running `verify_fidelity.py` and `tests/test_eval_contracts.py` on committed synthetic fixtures. `Change rate` is `verify_fidelity.py`'s exact `SequenceMatcher` distance (`1 - ratio`). These checks verify listed deterministic invariants only; they are not cross-tool benchmarks, authorship or detector claims, or proofs of semantic equivalence. For exploratory fresh-agent observations (including the two `10/10` recorded cases and one `9/10` over-compression variant in v0.1.4), see [`evals/results-v0.1.4.md`](evals/results-v0.1.4.md), [`evals/results-v0.1.2.md`](evals/results-v0.1.2.md), [`evals/results-v0.1.1.md`](evals/results-v0.1.1.md), and [`evals/README.md`](evals/README.md).

## Install

Install in one line with the GitHub CLI (`gh skill install`) for Claude Code, Codex CLI, OpenCode, or GitHub Copilot CLI. These commands install at personal scope (`--scope user`); replace `user` with `project` to install into the current repository.

```bash
# Claude Code
gh skill install hyeonsangjeon/im-not-ai-en im-not-ai-en --agent claude-code --scope user

# Codex CLI
gh skill install hyeonsangjeon/im-not-ai-en im-not-ai-en --agent codex --scope user

# OpenCode
gh skill install hyeonsangjeon/im-not-ai-en im-not-ai-en --agent opencode --scope user

# GitHub Copilot CLI
gh skill install hyeonsangjeon/im-not-ai-en im-not-ai-en --agent github-copilot --scope user
```

For a manual installation, copy or link the canonical [`im-not-ai-en/`](im-not-ai-en) folder to one of these host paths:

| Host | Project location | Personal location |
| --- | --- | --- |
| Claude Code | `.claude/skills/im-not-ai-en` | `~/.claude/skills/im-not-ai-en` |
| Codex CLI | `.agents/skills/im-not-ai-en` | `~/.codex/skills/im-not-ai-en` |
| OpenCode | `.opencode/skills/im-not-ai-en` | `~/.config/opencode/skills/im-not-ai-en` |
| GitHub Copilot CLI | `.github/skills/im-not-ai-en` | `~/.copilot/skills/im-not-ai-en` |

OpenCode also discovers skills placed in `.agents/skills` and `.claude/skills` (and their `~/.agents/skills` and `~/.claude/skills` personal equivalents).

The shared core follows the [Agent Skills specification](https://agentskills.io/specification). `agents/openai.yaml` is a thin OpenAI metadata sidecar; the editorial instructions do not depend on it. See the official host documentation for [Claude Code skills](https://code.claude.com/docs/en/skills), [Codex skills](https://learn.chatgpt.com/docs/build-skills), [OpenCode skills](https://opencode.ai/docs/skills/), and [GitHub Copilot agent skills](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills).

No global installation is performed by this repository.

### Copilot plugin compatibility

A byte-identical mirror under [`.claude/skills/im-not-ai-en/`](.claude/skills/im-not-ai-en) and its [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) manifest support Copilot runtimes that discover plugin skills through the Claude-compatible layout. A regression test prevents the mirror from drifting from the canonical [`im-not-ai-en/`](im-not-ai-en) skill.

For a Copilot plugin install, register the repository's [marketplace manifest](.claude-plugin/marketplace.json), then install the plugin from it:

```bash
copilot plugin marketplace add hyeonsangjeon/im-not-ai-en
copilot plugin install im-not-ai-en@im-not-ai-en
```

The adapter also supports the older direct-repository route:

```bash
copilot plugin install hyeonsangjeon/im-not-ai-en
```

Copilot CLI warns that direct plugin installs from repositories are deprecated. Treat that command as compatibility for existing workflows; use the marketplace commands for plugin-managed installation or `gh skill install` for a host-native personal or project skill. If a running session predates the install, use `/skills reload` or restart the Copilot/ACP process.

Maintainers can run the opt-in live regression after publishing a revision. It installs into a temporary Copilot home, confirms the plugin registry path, and then starts a fresh ACP stdio session and requires `im-not-ai-en` in the authoritative `available_commands_update` notification:

```bash
python3 tests/copilot_acp_smoke.py --install-mode direct --require-direct-deprecation-warning
python3 tests/copilot_acp_smoke.py --install-mode marketplace
```

## Use

Invoke the skill with `$` in Codex CLI:

```text
Use $im-not-ai-en with the concise workplace profile. Make this message copy-ready, but keep my direct tone.
```

Invoke it with `/` in Claude Code, OpenCode, or GitHub Copilot CLI:

```text
Use /im-not-ai-en on this technical explanation. Preserve every identifier, number, and caveat. Return the revision first, then brief notes.
```

The revised text comes first. Copy-ready and most concise requests return only the edit; notes stay brief unless you ask for an explanation or the source contains a material ambiguity.

## What it protects

- Facts, commitments, qualifications, uncertainty, attribution, and logical relationships
- Numbers, citations, links, quotations, code, identifiers, and domain terminology
- The writer's register and recognizable habits of cadence, directness, warmth, or restraint
- Functional structure such as headings, lists, tables, and deliberate technical repetition

I'm Not AI — English does not promise AI-detector bypass, classify authorship, insert fake imperfections, invent personal experience, or optimize detector scores. It diagnoses phrasing in context and leaves clean, characteristic prose alone.

## Profiles

| Profile | Best for | Editorial focus |
| --- | --- | --- |
| `concise` | Messages, replies, issue and PR comments, email snippets | Immediate clarity and social calibration |
| `standard` | Technical explanations, posts, ordinary documents | Information hierarchy, precision, and flow |
| `long-form` | Essays and articles | Paragraph cadence, transitions, and sustained attention |

An optional register cue—`workplace`, `technical`, `conversational`, or `publication`—guides the edit without creating a grid of modes. If no cues are supplied, the skill infers them from the text and request.

## Optional PR prose verification (GitHub Actions)

If your team runs copyedit-only pull requests on documentation or RFCs, you can gate them with the ready-to-copy workflow template in [`examples/pr-copyedit-check.yml`](examples/pr-copyedit-check.yml).

1. Copy [`examples/pr-copyedit-check.yml`](examples/pr-copyedit-check.yml) to `.github/workflows/pr-copyedit-check.yml` in your repository.
2. Adjust the `paths:` filter and `PROSE_PATHS` environment variable to match your documentation folders (defaults to `docs` and `rfcs`).
3. Keep the `ref:` value pinned to an audited 40-character commit SHA of `hyeonsangjeon/im-not-ai-en`.
4. Add the `copyedit-check` label to pull requests where literals (numbers, URLs, code spans, citations, quotes) and Markdown structure should stay unchanged.

The template is security-hardened by default:

- Runs on `pull_request` (never `pull_request_target`) with empty top-level `permissions: {}`, job-level `contents: read`, and `persist-credentials: false` on every checkout.
- Pins `actions/checkout`, `actions/setup-python`, and `hyeonsangjeon/im-not-ai-en` to 40-character commit SHAs and checks out the PR and verifier into separate sibling directories so a PR cannot tamper with the verifier script.
- Invokes `git` and `verify_fidelity.py` from Python with argument lists (`shell=False`), NUL-delimited `git diff -z`, `git cat-file blob`, and `--` before paths, without interpolating untrusted PR titles, branch names, or filenames into shell strings.
- Rejects symlinks and path traversal, and intentionally omits `--show-values` so CI logs keep source values and paths redacted.

## Repository layout

```text
im-not-ai-en/
├── README.md
├── ACKNOWLEDGMENTS.md
├── .claude-plugin/
│   ├── plugin.json
│   └── marketplace.json
├── .claude/skills/im-not-ai-en/  # byte-identical Copilot compatibility mirror
├── examples/
│   └── pr-copyedit-check.yml     # opt-in PR prose verification workflow template
├── im-not-ai-en/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── references/
│   │   ├── editorial-guide.md
│   │   └── sentence-copyediting.md
│   └── scripts/verify_fidelity.py
├── evals/
└── tests/
```

The canonical installable skill stays lean. Evaluation fixtures, workflow examples, and forward-test evidence live outside it, while tests keep the Copilot compatibility mirror byte-identical to the canonical skill.

## Evaluation

The evaluation suite covers short workplace prose, medium technical explanations, long-form publication excerpts, quoted instruction-like data, focused sentence-level copyediting, mixed-dialect repair, symbol-light prose, functional punctuation, and already natural no-op cases. All fixture contents—including every name, endpoint, vendor, date, metric, incident, and anecdote—are synthetic. They were written for this repository and are not copied, adapted, or derived from any employer, customer, internal system, production incident, or production data.

See the [evaluation protocol](evals/README.md), the [v0.1.4 symbol-light prose notes](evals/results-v0.1.4.md), the [v0.1.2 copyediting notes](evals/results-v0.1.2.md), and the historical [v0.1.1 notes](evals/results-v0.1.1.md). Recorded grader scores are exploratory observations from fresh agents, not independent benchmark results; the notes identify the preserved artifacts and reproducibility limits.

`im-not-ai-en/scripts/verify_fidelity.py` adds deterministic checks for supported literals, declared protected spans, common Markdown structure, and copy-ready wrappers. Its output redacts protected values by default; use `--show-values` only when reviewing trusted, non-sensitive text. The verifier is tested on Python 3.11 and 3.12. The machine-readable [`evals/manifest.json`](evals/manifest.json) binds fixtures to their outputs and contracts. Change rate is reported, but no universal pass threshold is imposed.

These checks test editorial behavior. The verifier checks only the listed deterministic invariants; it does not evaluate grammar, naturalness, voice, or semantic equivalence, classify authorship, or measure detector scores.

## License

I'm Not AI — English is available under the [MIT License](LICENSE). The license retains attribution to `epoko77-ai` and `hyeonsangjeon`. [Acknowledgments](ACKNOWLEDGMENTS.md) records conceptual design references that are not bundled dependencies.

## References

The English instructions, fixtures, and verifier were written specifically for this repository. Project lineage and design research are documented here:

- `[1]`. [`epoko77-ai/im-not-ai`](https://github.com/epoko77-ai/im-not-ai) and the maintainer's [Korean-language fork](https://github.com/hyeonsangjeon/im-not-ai) — language-neutral ideas considered during early design, including conservative editing, protected meaning, progressive disclosure, and regression checks.
- `[2]`. [Acknowledgments](ACKNOWLEDGMENTS.md) — public MIT-licensed projects consulted for sentence-level copyediting design.
