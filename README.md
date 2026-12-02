# SAD: System Architecture & Dependencies

**A living map of how your system really runs, made from its repositories.**

Every part, who needs what from whom, when and how they talk, the order things come up, the ways into the admin side, and what is missing. One YAML file of facts per system, every fact pointing at the file that proves it, built into one self-contained HTML page you can click through.

## Why we like it

- **Facts, not memory.** Every part and every line has a `src`: the compose file, the playbook, the line of code. What a file can't prove goes on the page as a gap, marked *Unchecked*. No guessing.
- **One page you can click.** A map from the internet on the left to the data on the right. Click a part to see what it needs and who needs it. Pick a flow ("a pod starts", "mail comes in") and follow it step by step.
- **Updates are cheap.** The YAML remembers which commit it was read at. An update reads only `git diff` since then and touches only the entries whose files changed.
- **Ask for a flow in plain words.** *"I make a calendar entry, invite someone outside, they accept"*: Claude traces it through the code and adds it as a clickable flow.
- **Honest about what's missing.** No backups, a port nobody checked, a token that never expires: they show up under *Worth knowing*, not in someone's head.
- **No lock-in.** YAML in, one HTML file out. No server, no database, no account. Host it anywhere or just open it.

## Examples

| Example | What | Size |
|---|---|---|
| [`examples/mailcow/`](examples/mailcow/) | [mailcow](https://github.com/mailcow/mailcow-dockerized): a full mail server in Docker Compose | 31 parts, 56 links, 9 flows |
| [`examples/kubelet/`](examples/kubelet/) | The Kubernetes [kubelet](https://github.com/kubernetes/kubernetes) on one node: its API, managers, plugins, runtime | 28 parts, 36 links, 6 flows |

Open the `.sad.html` files in a browser.

## Use

```bash
pip install pyyaml
python3 tool/sad.py check examples/mailcow/mailcow.sad.yaml
python3 tool/sad.py build examples/mailcow/mailcow.sad.yaml   # -> examples/mailcow/mailcow.sad.html
```

Add `--repos <dir> ...` to warn about `src` files that no longer exist.

## With Claude Code

The skill in `.claude/skills/sad/` does the reading and writing. Open Claude Code in this folder (or link the skill into your project) and say:

- *"sad ~/src/myapp"*: reads the repo, writes `myapp/myapp.sad.yaml`, builds the page.
- *"sad update myapp"*: reads what changed since the last commit it read, edits only that.
- *"sad flow myapp: a user resets their password"*: traces it and adds the flow.

## How it works

| File | What |
|---|---|
| [`SPEC.md`](SPEC.md) | The YAML format: parts, links, flows, bring-up, status, admin |
| [`tool/sad.py`](tool/sad.py) | `check` (every rule in the spec) and `build` |
| [`tool/sad-render.html`](tool/sad-render.html) | The renderer: map, panels, flows, tables. Generic, no facts |
| [`tool/starter.sad.yaml`](tool/starter.sad.yaml) | Copy this to start a new system |
| [`.claude/skills/sad/SKILL.md`](.claude/skills/sad/SKILL.md) | How Claude creates, updates and adds flows |
| [`CLAUDE.md`](CLAUDE.md) | Rules for working in this repo |

The rules are few: facts only in the YAML, each with `src`; the page is always built, never edited; the build must say `ok:`.

## Feedback and contributions

Welcome, both. Found a map that lies, a spec rule that makes no sense, or a system SAD can't describe? Open an issue. A new example, a fix to the renderer or the skill: open a pull request. Keep the rules in [`CLAUDE.md`](CLAUDE.md): facts with `src`, the renderer stays generic, the build says `ok:`.

## Licence

[MIT](LICENSE). Every file's copyright and licence is in [`REUSE.toml`](REUSE.toml) ([REUSE 3.3](https://reuse.software/spec-3.3/)), checked on every push.

## Why "SAD"

**S**ystem **A**rchitecture & **D**ependencies. Most working systems are built on sand: nobody quite knows what holds up what. And that is, sadly, also just sad. SAD shows what everything stands on, so you know before it shifts.

Names we looked at:

| Name | Stands for | Why not |
|---|---|---|
| **SAD** ✓ | System Architecture & Dependencies | Chosen. Honest, short, says what it does. |
| SAND | System Architecture, Network & Dependencies | The feeling behind it: everything is built on sand. |
| NAVI | Network Analysis & Visualisation of Interactions | Good reason (the sat nav for your system), but it doesn't feel right. |
| INKA | Interaktion, Netzwerk, Komplexität, Analyse | German and friendly, but not the one. |
| ANVIL | Analysis, Network, Visualisation, Interaction, Layers | The over-motivated tech-bro version. |
