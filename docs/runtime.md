# Running the scripts

Scripts run from a copy of the plugin's runtime inside the workspace, `<workspace>/.jobsearch/`. The plugin stays the source of truth; the copy travels with the data, so it works wherever the data is.

```
sh .jobsearch/run <script> [args]          # for example: sh .jobsearch/run tracker_query summary
```

Run it from the workspace root. The wrapper sets the workspace, so `--workspace` is not needed. `<script>` is the file name without `.py` (`lib/cvbuild` for the section map).

| Environment | Plugin | Data and the copy | Run scripts |
|---|---|---|---|
| Desktop app or CLI on your machine | `${CLAUDE_PLUGIN_ROOT}` | local folder | in the local shell |
| Cloud session linked to your computer | synced copy in the cloud container | your computer | on your computer (`device_bash`), never by staging the tracker to the container |

## Before the first script call

1. **Find the plugin:** `${CLAUDE_PLUGIN_ROOT}` if it contains `.claude-plugin/plugin.json`. Else the highest version among `~/.claude/plugins/cache/*/jobsearch-harness/*/` and `~/.claude/plugins/synced/*/jobsearch-harness/`. Not there yet: wait 20 seconds and look again, up to three times (a synced copy can arrive late). Still missing: use the workspace copy and say it may be out of date. No plugin and no copy: stop and tell the user. Never write replacement scripts.
2. **Local session:** `python3 <plugin>/scripts/vendor.py --dest <workspace>/.jobsearch`. It does nothing when the copy is the same version or newer.
3. **Linked cloud session** (the container cannot see the workspace):
   1. On the computer: `sh .jobsearch/run vendor --verify`. Exit 4 means files were edited: report them and ask before replacing anything. Exit 3 means there is no copy yet.
   2. Compare the first word of `.jobsearch/VERSION` with `python3 <plugin>/scripts/vendor.py --version`. Continue only if there is no copy or the plugin is **newer**.
   3. In the container: `python3 <plugin>/scripts/vendor.py --dest <outputs>/jobsearch-runtime`, then write every file to `<workspace>/.jobsearch/` with one `device_commit_files` call (it takes 50 files).

## Limits in a linked cloud session

- **Nothing can be deleted** in the workspace. Updates and PDF builds only create and overwrite. `cleanup.py --execute` reports what it could not delete; run it again on your computer.
- Files from an older runtime version stay in `.jobsearch/`; `--verify` lists them as harmless.
- PDF builds need LibreOffice in that environment; without it `build_application.py` produces DOCX only and exits 2.
