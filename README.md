<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Agency Work Reviewer Agent: Catch the wrong price, the test link and the line too long before an agency's ads go live. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Agency Work Reviewer: catch your agency's mistakes before they go live

AI reviewer for agency deliverables: an AI agent skill for Claude, ChatGPT and Gemini. Works in Claude Code, Codex, Cursor and GitHub Copilot too.

<h3>Catch the wrong price, the test link and the line too long before an agency's ads go live.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.2" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/agency-work-reviewer-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of ad_check.py on an invented ad sheet: each flag names the cell, quotes the text and says what to do." width="100%"></picture></p>

</div>

**Agency Work Reviewer Agent** is a free, open-source AI agent skill. It reads an agency's ad sheet cell by cell and names the unapproved price, the line too long and the test link. It also reviews an outside agency's copy, creatives and campaign sheets and returns one clear fix list. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>One list the agency can act on</h3>

<img align="right" src="assets/row-1.svg" alt="One list the agency can act on: a captured run" width="470">

The flags become a numbered document in the agency's words, with a record for you.

<br clear="all">

<h3>A recheck lists only what is open</h3>

<img align="right" src="assets/row-2.svg" alt="A recheck lists only what is open: a captured run" width="470">

Run it again after the agency replies and only must-fix items still open come back.

<br clear="all">

<h3>Never flags what you approved</h3>

<img align="right" src="assets/row-3.svg" alt="Never flags what you approved: quoted from the worked example" width="470">

It says what is right too and leaves taste out.

<br clear="all">

**What it won't do:** set-up changes in the ad account (use the [Paid Media Manager Agent](https://github.com/bhaweshtibrewal/paid-media-manager-agent)) or visual defects in creatives (use the [Design QA Reviewer Agent](https://github.com/bhaweshtibrewal/design-qa-reviewer-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

### Finds the $9 that should say $12, with its cell

`ad_check.py` reads a copy sheet cell by cell. A captured run on the invented sheet in `examples/`, first lines:

```text
Read 4 ads, 20 cells: 10 must fix, 1 suggested

MUST  Ads!D3  Number is not in the approved claims: "Plans From $9 a Month"
      "$9" is not in the claims list. Use the approved figure or ask the client to approve this one.
MUST  Ads!F3  Description is too long: "Send receipts by phone. We sort, match and file them, so you can get back to the counter and"
      It has 92 characters and google search takes 90. Cut 2 or more.
```

It also finds links to a test site, half tagged links, placeholders and repeated lines. Then it says what it did not check.

- Reads a copy sheet cell by cell with `scripts/ad_check.py`: length per platform, unapproved prices and numbers, placeholders, repeated lines, broken or half tagged links.
- Keeps the text lengths for Google, Microsoft, LinkedIn and Meta ads in one file, each with its source and date.
- Judges agency work only against written facts, rules and policies.
- Splits issues into must fix (factual, compliance, technical) and suggested (unclear writing). Taste stays out.
- Writes a separate numbered entry for each error, in three parts: what is wrong (exact quote), why and the fix.
- Links each sheet flag to its tab and cell.
- Builds a simple agency document plus a row-wise record with `scripts/fix_list.py`. Clean pieces say "Nothing else to change."
- Runs lean rechecks that keep only open must-fix items.
- Writes a one-page brand guide and campaign brief for a new agency.
- Runs a configurable generic-look never-list on creatives and a stock-phrasing check on copy.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/agency-work-reviewer-agent
cd agency-work-reviewer-agent/examples
python3 ../skills/agency-work-reviewer-agent/scripts/ad_check.py copy-sheet.csv --claims approved-claims.txt --sheet Ads | head -8
python3 ../skills/agency-work-reviewer-agent/scripts/fix_list.py flags.csv --pieces "Spring ad 1,Spring ad 2" --out out && sed -n 5,8p out/agency-feedback.md
python3 ../skills/agency-work-reviewer-agent/scripts/fix_list.py flags.csv --recheck --out again
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/agency-work-reviewer-agent
```

It works as a Claude skill and a Claude Code plugin. The routes for ChatGPT, Gemini, Codex, Cursor, GitHub Copilot
and local agents are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add agency-work-reviewer -- npx -y bhaweshtibrewal-crew --only agency-work-reviewer-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

The skill works first and sets up later. Give it the copy sheet and it returns flags at once. It then asks one question:
which prices and claims are true. It can save your answers in `.crew/agency-work-reviewer-agent.md`, next to `.crew/profile.md` (shared by every crew
member), after you agree. Say "reconfigure" later to change them. No secrets are stored, only environment variable names.

## How it works

1. The skill is one folder: `skills/agency-work-reviewer-agent/SKILL.md`.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is plain Markdown: no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Work in short, plain sentences.
- Ask only what you need. If the user gave enough, go ahead and say what you assumed.
- Never invent facts, numbers or quotes.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- Reviewing an agency's copy sheet, creatives or campaign set-up.
- Rechecking what is still open after an agency's fixes.
- Turning rough notes into feedback you can forward as is.
- Onboarding a new agency with a short brand guide and brief.

## Example prompts

```text
Here are the agency's twelve display creatives, their copy sheet and our approved claims. Review them, keep taste out
and give me one document I can forward to the agency plus a record for us.
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Agency Work Reviewer Agent is one folder in the open Agent Skills format (`skills/agency-work-reviewer-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install agency-work-reviewer-agent@bhaweshtibrewal` or copy `skills/agency-work-reviewer-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/agency-work-reviewer-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/agency-work-reviewer-agent
mkdir -p ~/.agents/skills && cp -R agency-work-reviewer-agent/skills/agency-work-reviewer-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. The Gemini app and the Claude API give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Agency Work Reviewer Agent?

Agency Work Reviewer Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It reads an agency's ad sheet cell by cell and names the unapproved price, the line too long and the test link. It also reviews an outside agency's copy, creatives and campaign sheets and returns one clear fix list.

### Is Agency Work Reviewer Agent a Claude skill?

Yes. Agency Work Reviewer Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Agency Work Reviewer Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Agency Work Reviewer Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/agency-work-reviewer-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Agency Work Reviewer Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### How is Agency Work Reviewer Agent installed?

Run `npx skills add bhaweshtibrewal/agency-work-reviewer-agent`. The other routes are under [Install](#install): the Claude Code plugin marketplace, a manual copy or `AGENTS.md`.

### Is Agency Work Reviewer Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install agency-work-reviewer-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/agency-work-reviewer-agent
/plugin install agency-work-reviewer-agent@agency-work-reviewer-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/agency-work-reviewer-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/agency-work-reviewer-agent
cp -R agency-work-reviewer-agent/skills/agency-work-reviewer-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/agency-work-reviewer-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/agency-work-reviewer-agent/SKILL.md  the workflow (Agent Skills format)
AGENTS.md                         the same workflow for other agents
skills/agency-work-reviewer-agent/references/   ad lengths, review tiers, new agency pack, voice, house look, stock phrasing, worked example
skills/agency-work-reviewer-agent/scripts/fix_list.py   agency document and review record from a flags CSV
tests/                            plain-assert tests (python3 tests/run_all.py)
skills/agency-work-reviewer-agent/scripts/ad_check.py   the cell by cell check
examples/                         an invented copy sheet, claims list and flags
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only, no network
pip install skills-ref && agentskills validate skills/agency-work-reviewer-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/agency-work-reviewer-agent/issues/new?template=agent-got-it-wrong.yml&agent=Agency%20Work%20Reviewer%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/agency-work-reviewer-agent/edit/main/skills/agency-work-reviewer-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Agency Work Reviewer Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
