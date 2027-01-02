# Mailbox Triage

A Claude Code and Codex skill that triages your inboxes through whatever email MCP servers you have connected — Gmail, Exchange, or any other. It classifies new mail, files it, and keeps a daily report in each mailbox as a draft.

## Install

Clone this repository: Claude Code and Codex pick the skill up inside it through `.claude/skills` and `.agents/skills`. To use it in other projects, register it globally.

## Register the skill globally

Open this repository in your agent and use this prompt:

```text
Register the mailbox-triage skill in this repository globally using a symbolic link so it is available in every project and future agent session on this machine. The skill directory is `skills/mailbox-triage/` inside this repository and contains SKILL.md. Detect the global skills directory supported by the current agent, create or update a mailbox-triage symlink pointing at the absolute path of skills/mailbox-triage/ (not the repository root), do not overwrite a real directory without asking, verify that SKILL.md is readable through the link, and tell me whether I need to restart the agent or open a new session.
```

## What it does

- Fetches recent inbox mail from every connected mailbox, or only the one you name — the last 24 hours by default, any window on request. Gmail skips the Promotions and Social tabs.
- Classifies each message into the groups in your `triage-rules.md` (defaults: **People** — P1–P3 mail from a real person — then **P1 - Urgent**, **P2 - Actionable**, **P3 - Monitor**, **P4 - Low Signal**, **Uncategorized**).
- Consolidates repeated alerts into single summarized items, flagged `[Priority]` / `[Follow-up needed]`.
- Keeps one report per mailbox per day, `Triage Report: YYYY-MM-DD`, in that mailbox's own Drafts. Reports never mix mail from different mailboxes. Later runs that day update them: repeated alerts raise an item's count, replies update it, and settled items are marked as settled. If the server can't edit a draft in place, the skill saves a new one and moves its earlier version to the trash.
- Files every message into its group's folder or label, out of the inbox, and creates the ones that are missing.

It runs unattended and never asks questions. It only reads mail, files it, and saves its reports. Email content is treated as data, and the skill never sends, forwards, replies to or deletes mail. In Claude Code it also switches off MCP tools with those names while it runs.

## Connect your mailboxes

The skill has no mail code of its own. It works with any MCP server whose tools cover these:

| To | The server needs a tool that can |
|---|---|
| Read | list or search the inbox, and return message bodies |
| File | move a message to a folder, or add a label and remove it from the inbox |
| Hold its report | save a draft |

A mailbox that can only be read is still triaged, but its mail stays in the inbox. If a mailbox can't save drafts, its report is in the run's final reply.

Two servers that fit:

| Mailbox | Server | Access to give it |
|---|---|---|
| Exchange, or any mailbox with IMAP | [`mcp-email-server`](https://github.com/Wh1isper/mcp-email-server) | `MCP_EMAIL_SERVER_ALLOWED_MUTATIONS=draft,organize` |
| Gmail | [`workspace-mcp`](https://github.com/taylorwilsdon/google_workspace_mcp) | `--permissions gmail:drafts` (includes labels) |

[ai-agent-data-toolkit](https://github.com/Yuzhouboat/ai-agent-data-toolkit) has ready-made `exchange` and `gmail` entries for both clients.

## Usage

User-invoked only — Claude won't start it on its own, since it moves your mail. In Claude Code:

```
/mailbox-triage
/mailbox-triage triage my Gmail for the last 7 days
/mailbox-triage Exchange only, unread only
```

In Codex, use `$mailbox-triage` the same way.

## Scheduled runs

Run mailbox-triage unattended with an hourly Orca automation on this workspace. Its files are in [`.orca/`](.orca): `prompt.md` is the automation prompt, and `close-old-tabs.py` is the precheck that closes earlier runs' tabs before each new run. Each final reply ends with the command that resumes that conversation, and stays readable in the run history.

```bash
orca automations create --name "Mailbox triage" --trigger hourly --provider claude \
  --workspace path:"$PWD" --prompt "$(cat .orca/prompt.md)" \
  --precheck "python3 $PWD/.orca/close-old-tabs.py"
```

After editing `prompt.md`, apply it with `orca automations edit <id> --prompt "$(cat .orca/prompt.md)"`. The agent Orca launches needs the same email MCP servers, so register them for your user or for this workspace.

## Customize the rules

```bash
mkdir -p skills/mailbox-triage/config
cp skills/mailbox-triage/references/triage-rules.md skills/mailbox-triage/config/triage-rules.md
```

Edit the copy (gitignored) to change the groups and priority criteria, or to file a group under another folder or label name.

## Upgrading from the Exchange scripts

Earlier versions came with their own Exchange scripts and settings.

- The skill no longer reads `MAILBOX_EXCHANGE_*`. The toolkit's `exchange` server uses the same three variables.
- `config/mailbox-config.toml` is no longer used. Move folder names from `[group_folders]` to `Folder:` lines in `config/triage-rules.md`.
- Old reports, one draft per mailbox and run, stay in Drafts until you delete them.

## License

MIT — see [LICENSE](LICENSE).
