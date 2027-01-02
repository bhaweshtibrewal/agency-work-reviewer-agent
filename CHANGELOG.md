# Changelog

All notable changes to Agency Work Reviewer Agent are listed here. Versions follow semantic versioning.

## v0.5.4

- Fixed: `ad_check.py` read a column named "Site link 1" as a link. Every sitelink got a wrong must-fix flag and its length was never checked. It is read as a sitelink now.
- Fixed: `ad_check.py --out` into a folder that does not exist printed the report and then crashed with exit code 1, the code for "flags found". It now stops first with exit code 2 and writes nothing.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Agency Work Reviewer: catch your agency's mistakes before they go live". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

**If you ran `fix_list.py --recheck` in the folder of your record, the done and suggested rows are no longer in that file. Take them from a copy.**

- Fixed: `fix_list.py` wrote over `agency-feedback.md` and `review-record.csv` without a word, also when the record was its own input. It now stops when either file exists and asks for a new folder: `--out round-2`.
- Fixed: a cell of the agency's sheet that starts like a formula was live in the flags file and the record. Both now put an apostrophe in front, so a spreadsheet shows it as text. The document for the agency has the words without it.
- Fixed: hidden characters and screen control codes from the sheet went to your screen as they were. They are taken out of what is printed.
- Changed: `fix_list.py` ends with exit code 2 when it could not read its input. It was 1.

## v0.5.0

- New `scripts/ad_check.py`: reads a copy sheet cell by cell and flags text over the platform's length, prices and numbers nobody approved, placeholders, repeated lines and broken, half tagged or test links. It writes the file `fix_list.py` reads.
- New `references/ad-limits.csv`: text lengths for Google, Microsoft, LinkedIn and Meta ads, each with its source and the day it was read.
- New `references/worked-example.md`: one invented sheet from first run to recheck.
- `SKILL.md` is shorter and gives a first result from the sheet alone. Setup questions come after the work.
- `fix_list.py` names a missing column instead of stopping with an error trace.

## v0.4.0

- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `agency-work-reviewer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
