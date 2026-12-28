# Setting up Syntopica for the person you are helping

You are an agent that has been given this repository's URL. Follow the steps
below in order. Each step names the command and the result that means it
worked; if the result does not appear, stop, show the person the exact output,
and do not continue.

## What Syntopica is

A personal wiki that an agent maintains and a person owns: synthesized,
cross-linked Markdown pages in a data directory the person controls. The
engines are public; the data stays in that directory and is never sent
anywhere by this setup.

## Components

| component | what the person gets                                                               | needs                                                                  |
| --------- | ---------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `brain`   | the wiki engine: index, link graph, lint, doctor                                   | git, uv, Python 3.12+                                                  |
| `clips`   | capture web pages and newsletters and turn them into cited wiki pages              | `brain`; Node 22+, pnpm; a model transport the person configures later |
| `atrium`  | retrieval over the person's own agent conversation history, served to you over MCP | Node 22.13+, pnpm (for the conversation export)                        |

If the person did not say which components they want, ask once. The default
is `brain` alone.

Two optional pieces live outside this menu because they are not engines:

- **clipper**, a Chrome extension that commits pages to a GitHub inbox
  repository the person owns. No fork needed: clone
  https://github.com/syntopica/clipper, `pnpm install && pnpm build`, load
  `dist/` unpacked, then fill its options page with the inbox repository, and
  the client id of a GitHub App the person registers and installs on that
  repository alone. Its capture-service fields stay empty unless they deploy
  the next one.
- **capture**, a phone URL inbox, a small Next.js service
  (https://github.com/syntopica/capture). This one is a deployment of their
  own; point the clipper at its origin afterwards.

Also optional, and unrelated to any wiki instance: **tadu**
(https://github.com/syntopica/tadu), a per-repository backlog that agents and
people share, one JSON file per task. `uv tool install tadu`; the skills come
with the `tadu` plugin from this marketplace. Offer it only when
the person asks about backlogs.

## Steps

### 1. Install the hub CLI

```bash
uv tool install git+https://github.com/syntopica/syntopica
syntopica --version
```

Result: `syntopica 0.x.y`. If `uv` is missing, install it first:
https://docs.astral.sh/uv/getting-started/installation/.

### 2. Create the data directory

Pick a directory the person will own, for example `~/wiki`. Do not put it
inside another Git repository.

```bash
mkdir -p ~/wiki/engines && cd ~/wiki
```

### 3. Clone and install the engines the components need

Always:

```bash
git clone https://github.com/syntopica/brain.git engines/brain
(cd engines/brain && uv sync)
```

With `clips`:

```bash
git clone https://github.com/syntopica/clips.git engines/clips
(cd engines/clips && pnpm install)
```

With `atrium`:

```bash
git clone https://github.com/syntopica/atrium.git engines/atrium
(cd engines/atrium && uv sync --extra mcp)
git clone https://github.com/syntopica/scribe.git engines/scribe
(cd engines/scribe && pnpm install)
uv tool install "git+https://github.com/syntopica/atrium#egg=atrium[mcp]"
```

Result: each command exits 0. brain and clips install nothing on the PATH and
run from their checkouts. atrium is the exception: its own doctor requires the
`atrium` command to be reachable from a plain login shell, because the agent
guidance and the Claude Code plugin both call it by name, and an instance whose
CLI existed only inside a checkout's virtualenv answered `command not found` to
every session that followed the guidance.

### 4. Write the configuration

```bash
syntopica init --with brain            # or: brain,clips  /  brain,atrium  /  brain,clips,atrium
```

Result: `wrote .../syntopica.config.json for ...` and `next: syntopica doctor`.
`init` validates the file against the engine's schema before writing, creates
the page and support directories - pages, sources, the ledger, `.config` and,
with clips, the archive - and makes the directory a Git repository if it was
not one. The Atrium and conversation directories are created later, by the
operations that own them.

### 5. First page

Read `engines/brain/SCHEMA.md`, write one page under `pages/`, then:

```bash
engines/brain/bin/brain index
engines/brain/bin/brain lint
```

Result: `index.md` lists the page and lint reports `0 issues`. The person now
has a working wiki. This comes before the service checks because it is the
part that has to work; everything below is optional wiring.

### 6. Fill the conversation index, with `atrium`

Atrium indexes a canonical archive that the `scribe` engine exports; it never
reads a provider's transcripts itself. Export, then index:

```bash
data="$PWD"
(cd engines/scribe && pnpm conversations:export --output "$data/conversations/archive.jsonl" --source claude-code)
uv run --project engines/atrium atrium ingest "$data/conversations/archive.jsonl"
```

Result: the export prints `"ok": true` with a record count, and the ingest
prints how many conversations became records. The ingest also records the
refresh the doctor asks about, so both of its staleness checks turn green.
`--source` takes any supported client (`claude-code`, `codex`, `cursor`, ...)
and may be repeated; `engines/scribe/scripts/lib/conversations/constants/CONVERSATION_SOURCES.ts`
lists them. Until this runs, atrium's doctor reports the archive and the refresh as absent, which is
honest: there is nothing to retrieve yet.

Then name this wiki as the machine default. Atrium uses it when a session runs
outside the wiki, and its doctor fails while no default exists. The command
keeps a default that is already there; if it names another wiki, ask the person
before changing it.

```bash
mkdir -p ~/.config/atrium
[ -e ~/.config/atrium/instance ] || printf '%s\n' "$data" > ~/.config/atrium/instance
cat ~/.config/atrium/instance
```

Result: the absolute path of the data directory.

### 7. Verify

```bash
syntopica doctor
```

Result: a `PASS` line for every selected engine under `== summary ==` and exit
code 0. A `FAIL` line means stop: quote it to the person verbatim.

One state is not a failure and must not be reported as one:

- **A new clips instance** reports `ingest: publication not configured yet`,
  because ingestion ends in a fast-forward push and the hub creates neither a
  commit nor a remote. Capture, `clips status` and `clips ingest --dry-run`
  work without one; configure the private destinations deliberately, later.

### 8. Connect the agent

This step is optional and writes **outside** the wiki, so say what it does
before running it:

- Claude receives `~/.claude/skills/syntopica` and a user-scoped atrium entry in
  `~/.claude.json`, available from every project.
- Codex receives `~/.codex/skills/syntopica` and an atrium entry in its own
  configuration, normally `~/.codex/config.toml`.
- Both entries store absolute paths to this wiki and its atrium checkout.
- An existing skill directory that the hub did not write is refused; one it did
  write is replaced in full, local edits included. Back those up first.

```bash
syntopica client claude     # or: syntopica client codex
```

Result: `installed skill at ...`, and with `atrium`, `registered mcp server
atrium`, printed only after the hub reads the registration back and finds this
wiki's path in it. An atrium server registered for another instance is refused
with a message rather than overwritten. Then tell the person to restart their
agent session: a running session does not see new skills or servers.

Claude Code alternative for the skill alone: `/plugin marketplace add
syntopica/syntopica` then `/plugin install syntopica@syntopica`. The plugin
ships the skill and no MCP server: a plugin server has no way to name the data
directory, so it would resolve the instance from the session's working
directory and answer from nothing in every project that is not the wiki
itself. Register the server with `syntopica client claude`, which writes this
wiki's absolute path into the entry.

With atrium and Claude Code, also register the session recorder: it makes the
session write its own memory record when enough work has accumulated, on the
account the person already pays for, so no batch synthesis lane is needed. Add
to `hooks.Stop` in `~/.claude/settings.json` (paths absolute; `SYNTOPICA_DATA`
is the data directory from step 2):

```json
{
  "matcher": "*",
  "hooks": [
    {
      "type": "command",
      "timeout": 30,
      "command": "SYNTOPICA_DATA=/abs/path/to/data sh /abs/path/to/engines/atrium/hooks/claude-code/stop-record-episode.sh"
    }
  ]
}
```

Result: after a long turn Claude Code refuses to stop once and asks the model
to run `atrium record-session --checkpoint <id>`; the record lands in
`<data>/atrium/synthesis/records/`. How it decides and what it refuses:
`engines/atrium/docs/designs/session-producer.md`.

### 9. Keep the index fresh, with `atrium` on macOS

Step 6 filled the index once. Nothing refreshes it afterwards, so it stops at
that day unless a job repeats the export. This step is optional and writes
**outside** the wiki, so say what it does before running it:

```bash
syntopica schedule
```

Result: `loaded dev.syntopica.atrium-refresh` and `loaded
dev.syntopica.atrium-context`, each with the property list it wrote under
`~/Library/LaunchAgents`. The first runs `engines/atrium/bin/atrium-refresh`
every hour: export, merge into the archive, ingest, embed, and a published
doctor report; it logs to `<data>/atrium/refresh.log`. The second keeps the
embedding model resident so `atrium context` answers in well under a second.
The hourly export has no `--source` filter: it reads every supported client on
the machine, not only the ones chosen in step 6. Tell the person that before
scheduling it, and leave the job off when they want only some of them.
Run the command again after moving the wiki or a checkout. launchd is the only
scheduler supported; on another system, run `atrium-refresh` from that
system's scheduler with `SYNTOPICA_DATA` set.

With Claude Code, two more pieces make the memory reach every session. The
per-prompt retrieval plugin, which `atrium doctor` reports as `prompt_hook`
until it is installed:

```bash
claude plugin marketplace add /abs/path/to/engines/atrium
claude plugin install atrium-context@atrium
```

And a refresh at the end of each session, so what was just discussed is
retrievable in the next one rather than an hour later. Add to
`hooks.SessionEnd` in `~/.claude/settings.json`:

```json
{
  "hooks": [
    {
      "type": "command",
      "timeout": 10,
      "command": "sh /abs/path/to/engines/atrium/hooks/claude-code/session-end-refresh.sh"
    }
  ]
}
```

Result: `atrium doctor` reports every check `ok`, and after a session ends
`refresh.log` gains either a `refresh start` line or a line saying the last
refresh was too recent. The hook only asks launchd to start the job from
`syntopica schedule`, so it does nothing until that command has run.

## Later

- Add a component to an existing wiki: run its step 3 block, then `syntopica add --with clips` (or `atrium`) in the data directory.
- Update: `git pull` in each `engines/*` checkout, then `uv tool upgrade syntopica`.
- Health: `syntopica doctor` at any time.
- The `syntopica` skill you installed tells a session how to query, write,
  ingest and maintain the wiki.

<!-- tadu:rule v7 -->

## Continuous TODO, Work Log, and History Coverage

Keep the active backlog and the searchable record of closed work with tadu. This
repository keeps one JSON file per task under `.tadu/` (format 2, `.tadu/tadu.json`).
Use `.tadu/history-index.jsonl`, when present, to avoid parsing unchanged
conversations more than once.

- For pending-work consultation, use the provided Tadu snapshot or `tadu prime .`
  once. A review does not authorize executing tasks. Query details only as needed;
  use `tadu list --open --json --compact --limit 20` for a bounded inventory.
- Never edit task files by hand. Use `tadu add` (with category, type and
  priority), `tadu set ID key=value`, `tadu claim ID --as agent:<name>` before
  working on a task, and `tadu close --id ID --evidence "<proof>"`
  (`--resolution`, or `--duplicate-of ID`). Close reports the tasks that no
  longer wait on it; decide for each whether it moves to pending. Every command
  is a dry run until `--write`.
- Do not read the backlog files whole: query them. `tadu list` filters with
  `--category`, `--type`, `--text`, `--due-within N`, `--overdue`,
  `--min-priority`, `--open` (pending work only) and `--history`; `tadu ready`
  lists what can start now; `tadu show KEY` prints one item. When more items
  follow, a list says so on stderr: page with `--offset` or narrow the filter.
- Before recording work or reopening an old task, run `tadu similar "<title>"`
  and update the existing item instead of creating a duplicate.
- Record actionable bugs, risks, blockers, deferred work, missing tests,
  validation, documentation, and product improvements as they are discovered.
  A task is pending, in_progress, blocked, done or cancelled. Keep blockers open
  and name the smallest action required to unblock them.
- Give a task a kind when it is clear what it is: `task` for work you can do,
  `decision` for a choice a person must make, `waiting` for something someone
  else owes, `later` for something not to do now. Leave it out when unclear.
  `due` is the deadline, `check_on` the day to look at the task again and
  `defer_until` the day before which it cannot start.
- Take work with `tadu next`; `tadu inbox` lists what waits on a person and
  `tadu urgent` what is urgent. When only a person can answer a question while
  you work alone, record it (`tadu add --kind decision`), add the decision to
  the `blocked_by` of the task it holds up with `tadu set`, and go on with the
  next task.
- In anything a person reads, such as a summary, a report or a question, name a
  task by its title, never by its ID; IDs stay in commands and tool calls.
- Before reviewing past conversations, consult the history index and skip
  unchanged records already marked `complete` or `irrelevant`. Update a record
  only after its findings are reconciled; interrupted work stays `partial`.
- Do not interrupt the active task for unrelated non-critical work, and do not
  implement unrelated TODO items unless requested. Immediately report critical
  security, destructive, or data-loss findings. Never put secrets in the
  backlog.
- Keep formatters and linters off the backlog (`.tadu/`): tadu writes its layout
  itself, so list it in `.prettierignore` and in the excludes of hooks and lint jobs. A commit that
  changes only the backlog needs `tadu doctor .` and no other check; let hooks
  and CI skip the rest of the gate for it.

Run `tadu doctor .` after changing the backlog and before committing. If `tadu`
is not on PATH, install it as https://github.com/syntopica/tadu#install
describes, or report that it is missing. Format: tadu spec v2,
https://github.com/syntopica/tadu/blob/main/spec/todo-format-v2.md. A connected
`tadu mcp` server offers the same tools. The tadu-create and tadu-work skills
automate these workflows and are optional.
<!-- /tadu:rule -->
