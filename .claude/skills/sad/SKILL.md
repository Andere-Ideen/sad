---
name: sad
description: SAD (System Architecture & Dependencies). Create, update or check a living architecture page from a system's repositories, or add a flow described in plain words. Use for "sad a repo", "sad update a system", "sad flow", "document or update the architecture".
---

# SAD: System Architecture & Dependencies

A living page that shows how a system runs **today**: every part, who needs what from whom, when, where and how, the order things come up, and what is missing. Facts come from the repositories only.

## Hard rules (never break)

1. **All facts live in `<system>.sad.yaml`.** It follows `SPEC.md` exactly. No other file holds facts.
2. **Never hand-edit `<system>.sad.html` or put facts into `sad-render.html`.** The page is always built.
3. **Every part and link has `src`**: repo-relative files that prove it. Not provable → `status.gaps` as *Unchecked*. No guessing.
4. **Build must pass**: `python3 tool/sad.py build <system>/<system>.sad.yaml --repos <repo dirs>`. Fix every error; read every warning. Not done until it prints `ok:`.
5. **Look at the result**: open the page (screenshot if possible); check the map, one click panel, one flow.
6. **Read only tracked files.** Never run anything against production.
7. **When the user says the doc is wrong, check the repo first.** Fix what the code proves; when the code says otherwise, show the file and line and say so. Their setup outside the repo (a proxy in front, ssh rules) goes in as a part with `src` naming where it is configured, or as a gap.

## Where things are

```
SPEC.md                       # SAD spec (read before writing YAML)
tool/sad.py                   # check / build
tool/sad-render.html          # generic renderer, no facts
tool/starter.sad.yaml         # copy this to start
examples/mailcow/             # a full example
<system>/<system>.sad.yaml    # one folder per documented system
<system>/<system>.sad.html    # built output
<system>/CHANGELOG.md         # one line per update
```

## Create

1. **Scope.** One deployment. Huge repos (Kubernetes): one component or one real deployment; a sparse, shallow clone of just its folders is enough (`git clone --depth 1 --filter=blob:none --sparse`, then `git sparse-checkout set <dirs>`).
2. **Copy** `tool/starter.sad.yaml` to `<system>/<system>.sad.yaml`.
3. **Read** compose / Helm / k8s manifests, Ansible / Terraform, Dockerfiles, proxy configs, app config loaders, client/adapter code, README and docs.
4. **Parts first**: every container, job, volume that matters, outside service, door (published ports, ssh). Owner, column, `src`.
5. **Links**: for every part look for published ports, URLs and hosts in config and env vars, `depends_on`, health checks, mounted sockets and volumes, cron/job labels, DNS records it needs, who monitors it. One link per real connection, arrow from the caller.
6. **Flows**: 4–8 real tasks (a request, a mail, a sign-in, a deploy, monitoring, DNS setup).
7. **Order, status, admin**: bring-up from `depends_on` and playbooks; gaps and risks; every way into the admin side.
8. `meta.commits` = `git rev-parse --short HEAD` per repo. Build. Look. Add a `CHANGELOG.md` line.

Documenting an older commit: read with `git show <sha>:<path>`, never switch branches. `--repos` checks `src` against the working tree, not that commit.

## Update (after code changes, minimal effort)

1. Per repo: `git diff --name-only <meta.commits.repo>..HEAD` (or `..<branch>`). Commit messages (`git log --format=%s`) and the docs' diffs often say what changed faster than the code.
2. Affected entries = parts and links whose `src` matches a changed file. Also scan the changed files for new services, ports, routes, env vars with hosts, auth, jobs.
3. Read only those files. Edit only those YAML entries; update flows that use changed links.
4. Bump `meta.commits` and `meta.date`. Build. Look. One line in `CHANGELOG.md`.
5. Tell the user in a few lines what changed on the map.

Nothing relevant changed → say so and stop.

## Add a flow (on request)

The user describes a workflow in their words ("make a calendar entry, invite someone external, they accept, I see it in SOGo").

1. Trace it through the code: which part starts, which config makes each hop happen (a setting, a route, a port). Read only what the trace needs.
2. Reuse existing links. Add a part or link only where the trace needs one, each with `src`.
3. A hop the repo doesn't prove (upstream behaviour, the user's own setup) stays in the flow but gets a `status.gaps` entry labelled *Unchecked*.
4. Write the flow: one plain sentence per step, from the user's point of view, naming the setting that makes it happen. A link may appear more than once (a mail out and its reply back).
5. Build. Look at the flow. One line in `CHANGELOG.md`: "flow added on request: <name>".

## Writing

Plain words, short sentences, present tense, gives / needs. Real names in backticks. Say why an order matters. State gaps and risks plainly.
