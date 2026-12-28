# eisman-stock-check

A Claude skill that checks whether a listed company is worth buying, using the method Steve
Eisman explains in [The Real Eisman Playbook](https://www.youtube.com/watch?v=XwupghZ8G2E).
It asks three questions and publishes the answer as a dashboard:

1. Is it cheap on the yardstick its sector uses, against peers, its own history and growth?
2. Does it have a real moat, shown by a high return on equity over many years?
3. Will the earnings hold up, or is it cheap for a reason?

## Install

```
git clone https://github.com/melish/eisman-stock-check ~/.claude/skills/eisman-stock-check
```

Then ask Claude Code something like "Is Union Pacific cheap compared with other railroads?",
or type `/eisman-stock-check MedLife`.

## Requirements

- Claude Code with the claude.ai artifact tools, for the dashboard. Without them the skill
  gives a written report.
- Python 3.9 or later. Node.js for the check of the calculations. No packages to install.

## Content

| Path | What it is |
| --- | --- |
| `SKILL.md` | The steps Claude follows |
| `references/method.md` | The three tests, and which parts are not Eisman's |
| `references/data.md` | Format of the data files, sources and known traps |
| `assets/dashboard.html` | The dashboard page |
| `scripts/` | Build the page and check the calculations |
| `evals/sample/` | A sample with invented companies |

To try the calculations: `python3 scripts/build.py evals/sample --check`

This is an independent project, not made or endorsed by Steve Eisman. Its output is
analysis, not investment advice.
