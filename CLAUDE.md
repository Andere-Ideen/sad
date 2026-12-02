# CLAUDE.md

This is **SAD** (System Architecture & Dependencies): living architecture pages. One `<system>.sad.yaml` per system, one generic renderer.

## Always

- Use the `sad` skill (`.claude/skills/sad/SKILL.md`) for any create or update.
- Read `SPEC.md` before writing YAML. Follow it exactly.
- Facts only in `<system>/<system>.sad.yaml`, each with `src`. Never edit `<system>.sad.html` by hand.
- Run `python3 tool/sad.py build <system>/<system>.sad.yaml --repos <repo dirs>` after every change. Not done until it prints `ok:`.
- One line in `<system>/CHANGELOG.md` per update.
- Read tracked files only. Never touch production.

## Changing the tool

- `tool/sad-render.html` stays generic: no system names or facts.
- A new YAML key means: add it to `SPEC.md`, to the key lists in `tool/sad.py`, and to the renderer, in the same commit. Rebuild every system to check.
- Keep `tool/starter.sad.yaml` building.

## Layout

```
SPEC.md  CLAUDE.md  README.md
tool/        sad.py  sad-render.html  starter.sad.yaml
examples/    mailcow/mailcow.sad.yaml, kubelet/kubelet.sad.yaml
<system>/    <system>.sad.yaml  <system>.sad.html  CHANGELOG.md
```

## Style

Keep it short and simple. Plain words, present tense.
