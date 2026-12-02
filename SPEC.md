# SAD spec v1

SAD = **S**ystem **A**rchitecture & **D**ependencies.

One file, `<system>.sad.yaml`, holds every fact about a system. `tool/sad.py check` checks it; `tool/sad.py build` also renders `<system>.sad.html` with `tool/sad-render.html`. Nothing else holds facts.

`sad.py` enforces everything marked **required** and every allowed value below. A build that fails is not done.

## Top level

| Key | Required | What |
|---|---|---|
| `meta` | yes | Title, date, commits read |
| `owners` | yes | Whose a part is; sets colours |
| `columns` | yes | Map columns, internet left → inside right |
| `parts` | yes | Every running thing |
| `links` | yes | Every connection between parts |
| `groups` | no | Dashed boxes around parts (e.g. one per tenant) |
| `flows` | no | One task followed step by step |
| `bringup` | no | How the system comes up, in order |
| `sequences` | no | Runtime chains (setup steps, jobs) |
| `warnings` | no | Known races, first-run problems |
| `projects`, `contract`, `code_sources` | no | When several projects meet |
| `layers` | no | Gives / needs per layer |
| `status` | no | `running` list, `gaps` list |
| `admin` | no | Every way into the admin side |
| `sources` | no | Files read |
| `text` | no | Overrides for section titles and leads |

## meta

```yaml
meta:
  title: mailcow architecture          # required
  summary: How it runs on one host...  # required, one sentence
  date: 2026-12-02                     # required, date the repos were read
  commits: { mailcow-dockerized: 4721f2e }   # required: repo -> short sha read; the next update diffs from here
  start: postfix                       # part selected on load
  footer: Made from the ... repository.
  facts: ["**1 host**, ...", ...]      # 4-6 pills in the header, number in bold
```

## owners

```yaml
owners:
  ours: { name: "our service", color: "#1d4e5f" }
  oss:  { name: "upstream image", color: "#3a6ea5" }
  host: { name: "the host", color: "#8a6326" }
  out:  { name: "outside, not ours", color: "#5f6f75", dashed: true }
```

## columns

```yaml
columns:                 # order = left to right on the map
  - { id: out, name: Outside }
  - { id: doors, name: Doors in }
```

## parts

| Key | Required | What |
|---|---|---|
| `id` | yes | kebab-case, unique across parts, groups and links |
| `name` | yes | Short name on the box |
| `owner` | yes | Key of `owners` |
| `column` | yes | Id of a `columns` entry |
| `what` | yes | What it does, in plain words |
| `src` | yes | List of repo-relative files that prove it, optional `:line` |
| `sub` | no | One line under the name |
| `order` | no | Position in the column (numbers, decimals fine: `3.5`) |
| `group` | no | Id of a `groups` entry |
| `pills` | no | Public ports, drawn red: `[":443"]` |
| `lines` | no | Extra lines on the box (keep to 4) |
| `code`, `address`, `ports`, `runs` | no | Shown in the detail panel |
| `status` | no | `running` (default), `optional`, `off`, `planned` |
| `pos` | no | `{x, y, w, h}` manual override of the auto layout |

## links

| Key | Required | What |
|---|---|---|
| `id` | yes | kebab-case, usually `from-to` |
| `from`, `to` | yes | Part or group ids. Arrow = who starts the talk |
| `how` | yes | Protocol and port: `SMTP :25`, `unix socket`, `files` |
| `what` | yes | What for |
| `when` | yes | `always`, `every message`, `setup step 3`, `hourly`, ... |
| `src` | yes | Files that prove it |
| `auth` | no | Authenticates with |
| `kind` | no | `direct` (default), `via` (through the edge/proxy), `files` (files, sockets, creates), `hairpin` (out and back in) |
| `public` | no | `true` = comes from the internet, drawn red |
| `status` | no | `running` (default), `optional`, `off`, `planned` |
| `via` | no | `[[x, y], ...]` manual route |

## flows

```yaml
flows:
  - id: mailin
    name: Mail comes in
    steps:
      - [mta-postfix, "Another server connects to port 25."]   # [link id, sentence]
```

A link can appear more than once in a flow (e.g. a mail going out and its reply coming back). Users can ask for a new flow in plain words; the skill traces it and adds it (see "Add a flow" in the skill).

## Other sections

```yaml
bringup:   [{ name: Data, text: "...", items: ["...", "..."] }]
sequences: [{ name: Setting up one workspace, note: "...", steps: [{ name, talks_to, needs, produces, link }] }]
warnings:  [{ title: Known first-run race, text: "..." }]
projects:  [{ owner, label, name, text, fields: { "What it is": "...", Runs: "..." } }]
contract:  [{ title, items: [[ENV_OR_ENDPOINT, "meaning"]], note }]
code_sources: [{ source, whose: <owner>, how, runs }]
layers:    [{ name, sub, owner, gives, needs }]
status:    { running: ["..."], gaps: [{ label: No backups, text: "..." }] }
admin:     [{ way, from, protected, public: true }]
sources:   ["`docker-compose.yml` (services, ports)"]
text:      { via: through nginx, map_lead: "...", running: In the stack, gaps: Worth knowing }
```

Gap labels in use: *No backups, Not built, Not wired, Unchecked, In progress, Prepared not committed, Floating tags, Privileged*.

## Writing rules

- Text supports `` `code` `` and `**bold**` only.
- Quote any value with a comma inside `{ flow: mappings }` — `sad.py` catches it otherwise.
- Quote `"off"`: bare `off` (and `on`, `yes`, `no`) is a boolean in YAML.
- Quote text that contains `: ` or starts with a backtick, `*`, `&`, `!`, `[` or `{`.
- Every fact needs a `src`. Not provable from a file → `status.gaps` with label *Unchecked*.
- Plain words, present tense, gives / needs.
