<p align="center"><img src="https://raw.githubusercontent.com/syntopica/syntopica/main/docs/images/hero.png" width="100%" alt="syntopica: a white robot takes a message out of a crowd of scattered chat messages and files it, and a tidy stack of blocks shows an archive, a search, linked pages, bookmarks and maintenance"></p>

# Syntopica

**Build a personal Markdown wiki that you and your AI coding agent can search and update across sessions.**

[![Quality on main](https://github.com/syntopica/syntopica/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/syntopica/syntopica/actions/workflows/quality.yml)
[![MIT license](https://img.shields.io/github/license/syntopica/syntopica)](https://github.com/syntopica/syntopica/blob/main/LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://github.com/syntopica/syntopica/blob/main/pyproject.toml)

Last month a customer got two receipts. You and your agent traced the second email to a retry after a timeout. Today you start a new session. Your agent suggests the same retry, and you cannot find the chat that explains why you ruled it out.

With Syntopica, you or your agent write that decision once, in a file you can open in any editor. Next time, a search takes you to the line that explains what to check before you retry.

<p align="center"><img src="https://raw.githubusercontent.com/syntopica/syntopica/main/docs/images/how-it-works.png" width="100%" alt="How it works in four steps: capture, recall, write, maintain"></p>

## Start with brain

This repository is the Syntopica hub. It gives you one URL to hand your agent and a small CLI to set up and check your wiki. The hub needs [brain](https://github.com/syntopica/brain), the engine for linked notes and local search. You can try brain alone without an agent, an account or a model.

If you use Claude Code or Codex, paste this into a session that can run shell commands.

```text
Follow https://github.com/syntopica/syntopica/blob/main/AGENTS.md to set up Syntopica with brain only in a new directory. Write one sample page, show me its index entry and stop after the health check in step 7.
```

If you leave the choice of components open, the [setup guide](https://github.com/syntopica/syntopica/blob/main/AGENTS.md) tells your agent to ask once. Steps 8 and 9 are optional. They change your agent settings or install background jobs.

## Try it yourself

You need Git, uv and Python 3.12 or newer. Use a Bash or Zsh shell with uv's tool directory on your `PATH`. Start outside any Git repository, with no existing `wiki` directory and no `SYNTOPICA_DATA` set.

Install the hub. It does not download the engines for you.

```bash
uv tool install git+https://github.com/syntopica/syntopica
```

Create the wiki and install brain inside it. Stay in the new `wiki` directory for the rest of the example.

```bash
mkdir wiki && cd wiki
git clone https://github.com/syntopica/brain.git engines/brain
(cd engines/brain && uv sync)
syntopica init --with brain
```

Save the decision and search for the word you remember.

```bash
cat > pages/receipts.md <<'PAGE'
---
title: Email receipts
type: concept
updated: 2026-09-16
summary: 'When to retry a receipt email.'
sources: []
---

After a timeout, check the delivery log. The email may have arrived.
PAGE
engines/brain/bin/brain find timeout
```

```text
pages/receipts.md:9  Email receipts
    After a timeout, check the delivery log. The email may have arrived.
```

The result points to line 9 in your file. Now add the summary to `index.md` and check the page and the setup.

```bash
engines/brain/bin/brain index
engines/brain/bin/brain lint
syntopica doctor
```

```text
index.md: 1 pages
lint: 1 pages, 0 issues
...
== summary ==
PASS brain doctor
INFO claude skill: not installed
INFO codex skill: not installed
```

The last two lines are for information. You can [link a second page and open the graph](https://github.com/syntopica/syntopica/blob/main/docs/guide.md#link-two-pages) without connecting either client.

## What you get

- **A checked setup.** The hub names missing checkouts, checks the configuration against brain's schema and refuses to replace an existing configuration.
- **An index you can rebuild.** Edit the summary on a page. Brain uses it for the entry in `index.md`.
- **An offline map.** Open `graph.html` in your browser to follow links. The graph report counts pages with no incoming links and lists links to missing pages.
- **Checks for your edits.** Brain flags invalid page names, missing summaries and an out-of-date index.
- **One health report.** The hub runs the checks for each selected engine. For scribe it only checks that the checkout exists.

## Where it fits in Syntopica

Add [clips](https://github.com/syntopica/clips) to turn saved web pages and newsletters into wiki pages that cite their sources. To search past sessions, use [scribe](https://github.com/syntopica/scribe) to export conversations and [atrium](https://github.com/syntopica/atrium) to index them. Atrium can also search wiki pages by meaning and share results with your agent through the Model Context Protocol (MCP).

### Independent tools

[tadu](https://github.com/syntopica/tadu) keeps a project backlog in Git, with one JSON file per task. [codeality](https://github.com/syntopica/codeality) checks your code against project rules. Both work without a Syntopica instance.

## Status and limits

The hub is at version 0.1.0. [CI](https://github.com/syntopica/syntopica/blob/main/.github/workflows/quality.yml) checks Python 3.12 and 3.13 on Ubuntu. The example above also ran on macOS. CI does not cover Windows. The built-in scheduler only supports macOS.

Brain searches for words. It can miss the same idea in different words. Semantic search needs an Atrium index with embeddings. `syntopica add --with` puts more components into an existing configuration. [Choose your setup](https://github.com/syntopica/syntopica/blob/main/docs/guide.md#choose-components) before importing data.

You or your agent have to write the notes. If you only need a few project decisions, keep a Markdown file beside your code. If you need a shared editor in a browser, use a hosted wiki. The hub does not serve one.

## Privacy and safety

The manual example downloads code and dependencies. It creates a local Git repository, configuration and page files. Brain reads the pages locally. The example sends no notes to a service, reads no chats and sets up no Git remote for your data.

Keep the wiki private. Git can track your pages, sources and generated graph. An agent may send text it reads to its model provider. Scribe can read local chat histories, and a full clips import pushes to Git remotes. [Review what each option reads and writes](https://github.com/syntopica/syntopica/blob/main/docs/guide.md) before enabling it.

## Documentation

| Guide | What it covers |
| --- | --- |
| [Agent setup](https://github.com/syntopica/syntopica/blob/main/AGENTS.md) | Installation order and the result to check at each step |
| [After your first page](https://github.com/syntopica/syntopica/blob/main/docs/guide.md) | Links, the graph, component choices, client settings and scheduled jobs |
| [Page format](https://github.com/syntopica/brain/blob/main/SCHEMA.md) | File names, summaries, links and sources |
| [Agent skill](https://github.com/syntopica/syntopica/blob/main/syntopica/skills/syntopica/SKILL.md) | How an agent looks up and maintains pages |

## Contributing

Read the [contribution guide](https://github.com/syntopica/.github/blob/main/CONTRIBUTING.md). For a [bug report](https://github.com/syntopica/syntopica/issues), include the version, operating system, command and output. Replace private details with invented examples. Follow the [security policy](https://github.com/syntopica/.github/blob/main/SECURITY.md) and report vulnerabilities through the [private advisory form](https://github.com/syntopica/syntopica/security/advisories/new).

## License

[MIT](https://github.com/syntopica/syntopica/blob/main/LICENSE)
