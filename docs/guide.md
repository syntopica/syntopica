# After your first page

## Link two pages

Continue in the `wiki` directory from the [README](https://github.com/syntopica/syntopica#try-it-yourself). Run this example once. It creates `pages/timeouts.md` and adds a link to the end of the sample receipt page. If you already have a page with that name, choose a different name and update the link first.

```bash
cat > pages/timeouts.md <<'PAGE'
---
title: Timeouts
type: concept
updated: 2026-09-16
summary: 'Where to check before you retry a request.'
sources: []
---

For email, see [[pages/receipts]].
PAGE
cat >> pages/receipts.md <<'PAGE'

See also [[pages/timeouts]].
PAGE
engines/brain/bin/brain index
engines/brain/bin/brain graph
engines/brain/bin/brain lint
```

```text
index.md: 2 pages
pages 2  links 2  orphans 0  dangling 0  unindexed 0
wrote .../graph.html
lint: 2 pages, 0 issues
```

Open `graph.html` in a browser. The two pages link to each other. An orphan is a page that no other page links to. A dangling link points to a page that brain cannot find.

Use the path from the wiki root without the `.md` extension. For example, `[[pages/decisions]]` points to `pages/decisions.md`. Change summaries on the pages themselves. Rebuilding the index replaces its generated entries. See the [page format](https://github.com/syntopica/brain/blob/main/SCHEMA.md) for the other fields.

## Choose components

Pick the components for your new wiki before step 4 of [AGENTS.md](https://github.com/syntopica/syntopica/blob/main/AGENTS.md). Clone the engines you need under `engines/` first. Use the first column below for the `--with` option.

| Value | Checkouts | What you can do |
| --- | --- | --- |
| `brain` | brain | Read, edit and search linked Markdown locally. |
| `brain,clips` | brain, clips | Collect web pages and newsletters for review and import. |
| `brain,atrium` | brain, atrium, scribe | Look up earlier conversations and index wiki pages for semantic search. |
| `brain,clips,atrium` | All four | Use both workflows with the same wiki. |

The hub includes brain even if you only name clips or atrium. You need pnpm for either option. Clips documents Node.js 22 or newer. Scribe requires Node.js 22.13 or newer.

If you already have a wiki, keep its `syntopica.config.json`. Running `init` again stops with `already exists`. Cloning another engine alone does not enable it. Clone and install the engines the new components need beside your brain checkout, then run `syntopica add --with clips` (or `atrium`) in the wiki. It adds the missing sections and engine entries, creates the directories they need and keeps the values you already set. It rewrites the file with two-space indentation.

### What the hub writes and checks

The hub checks the new configuration against the [schema in the brain checkout](https://github.com/syntopica/brain/blob/main/schema/syntopica-config.schema.json). It initializes Git if needed and creates `pages/`, `sources/`, the `.ingest/` ledger, `.config/`, `index.md` and the configuration file. With clips it creates the archive directory too. It makes no commit and sets up no remote for the wiki.

The default `.gitignore` entries cover `engines/`, `atrium/`, `conversations/` and `syntopica.local.json`. They do not cover the wiki pages, captured sources or generated files. Check what Git would include before sharing anything.

The health check uses `--data` first, then `SYNTOPICA_DATA`. Otherwise it looks for the configuration from the current directory up to the Git root. It runs code from the configured engine paths, so use checkouts you trust. It exits with an error for a missing checkout or a failed engine check. Client information does not affect that result.

### Web pages and newsletters

[Clips](https://github.com/syntopica/clips) can capture material, show its status and preview an import before you configure publication. A new wiki can pass the setup check while clips reports `ingest: publication not configured yet`.

The hub leaves model choices empty. Review which material a model provider will receive before choosing one. A full import publishes by fast-forward push. The wiki and clip archive each need their own Git repository on `main`, up to date with `origin/main`. Choose private destinations for both.

[Clipper](https://github.com/syntopica/clipper) sends captures from Chrome to a GitHub inbox repository you choose. [Capture](https://github.com/syntopica/capture) is a URL inbox you deploy for your phone. The hub installs neither.

### Conversations and semantic search

[Scribe](https://github.com/syntopica/scribe) reads local client histories and writes a conversation archive. Choose the sources you want before export. Treat the archive as sensitive even after redaction. [Atrium](https://github.com/syntopica/atrium) builds a separate index and can return text from it to an agent.

Before step 7, review [Atrium's default instance setting](https://github.com/syntopica/atrium#where-state-lives). On a new machine, Atrium can fail its health check even when the hub points it to the right wiki. It also checks for a file named `.config/atrium/instance` in your home directory. That file holds the absolute path to the wiki you want to use by default. It affects commands you run outside the wiki too.

Brain stores no embeddings. Its health report tells you whether Atrium is configured. The first conversation import in step 6 covers the archive. For semantic search over pages, use [Atrium](https://github.com/syntopica/atrium) to index the page directories and build embeddings. Check Atrium's index status before relying on the results.

## Connect an agent

These optional commands change files outside the wiki. Pick one client. Back up any local changes to the skill first.

| Command | Skill directory under your home directory |
| --- | --- |
| `syntopica client claude` | `.claude/skills/syntopica/` |
| `syntopica client codex` | `.codex/skills/syntopica/` |

The hub refuses a directory without its `.syntopica-hub` marker. It replaces a marked directory in full, including your edits. It installs or updates the skill before it checks the server, so a registration error can leave the new skill in place.

With Atrium selected, the hub uses the client's own CLI to register an MCP server named `atrium` in your user settings. The entry includes absolute paths to this wiki and its Atrium checkout. Sessions in other projects can use that server too. If the hub detects a conflicting registration, it stops. After adding a server it checks the client's registration for both paths before reporting success. This check does not start the server. Restart your session to discover the changes.

### Claude Code plugin

The plugin installs the skill alone. Use the client command above for Atrium registration. On Claude Code 2.1.275 or later, you can install the skill from this repository's marketplace in one step.

```text
/plugin install syntopica --marketplace syntopica/syntopica
```

On older versions with plugin support, add the marketplace first.

```text
/plugin marketplace add syntopica/syntopica
/plugin install syntopica@syntopica
```

With Atrium, you can also set up the [Claude Code session recorder](https://github.com/syntopica/atrium/blob/main/docs/designs/session-producer.md). After enough work, the Stop hook asks the current session to write a memory record. It uses your existing session and subscription. You do not need a second account or a separate batch job to write those records. Step 8 of the agent guide covers the hook.

### Scheduled refresh on macOS

Review your conversation sources before enabling `syntopica schedule`. The [refresh script](https://github.com/syntopica/atrium/blob/main/bin/atrium-refresh) does not reuse the first export's `--source` filter: by default it exports every client Scribe supports. To limit it, list the clients in `.config/refresh-sources` under your data directory, for example `claude-code,codex`. The list limits new exports only; conversations already in the archive stay there.

The command writes two launchd jobs under `Library/LaunchAgents/` in your home directory and loads them. One refreshes the archive and index hourly. The other starts the resident context service. The job names are fixed, so scheduling another wiki replaces those jobs. See step 9 of the agent guide for the logs and optional Claude Code hooks.

## Other repositories

- [tadu](https://github.com/syntopica/tadu) checks a Git backlog. Install it from PyPI with `uv tool install tadu`. This marketplace also lists the tadu plugin for its agent skills.
- [codeality](https://github.com/syntopica/codeality) checks project rules. Like tadu, it runs independently of the wiki.
- [agents](https://github.com/syntopica/agents) provides agent rules, skills and hooks. Scribe handles conversation export for the hub.
- [test-data](https://github.com/syntopica/test-data) contains a synthetic wiki with stub checkouts for testing.
- [worker](https://github.com/syntopica/worker) runs background AI jobs on your own machines.
- [orbit](https://github.com/syntopica/orbit) is a control panel for the parts of an instance.
- [memory-bench](https://github.com/syntopica/memory-bench) measures how well a memory tool finds its sources.
