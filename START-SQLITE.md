# CodexSync SQLite pilot for Windows

**Private build 0.2.0a2+sqlite.4 · 14 December 2026**

This release checks the two local project catalogues before transferring chats. It preserves each computer's project IDs. It does not create projects, assign chats, request indexing or repair desktop settings automatically. You must still confirm project visibility in Codex.

**The profile includes every chat and archive across projects.** It also exchanges chat names and project information. The project file inventory can expose paths, file names, sizes, hashes or Git metadata depending on configuration. Chat content, logs and operational backups can contain private information. Use only a trusted personal workspace. The generated profile excludes ordinary settings files, plugins, skills and project source files from transfer.

The supplied `project.local.json` contains private identifiers and paths. Keep this bundle private. The source tree has no copy of that file. Keep the helper and its private file together outside the source tree.

## Before installing

1. Use the same build on both computers. Suspend previous CodexSync tasks and watchers on both PCs. Generating a new profile does not remove existing scheduled tasks. Close Codex completely before backup or sync. Work on one computer at a time.
2. Keep the shared folder available offline and let OneDrive finish. The new profile reuses your existing workspace, mirror and manifest. Review the paths in the original configuration first. Keep a separate local copy of that configuration. Do not copy entire Codex profiles or databases between computers.
3. For the first trial use isolated test profiles and a separate workspace if available. The included private file targets the existing two PCs. A disposable trial requires its own IDs, six folders and five initial chat assignments. Creating one test chat in the normal profile still syncs all chats.
4. Unpack the ZIP to a new local directory on each PC. Open PowerShell in the directory containing this guide. Use Python 3.11 or later. These examples use 3.12. Stop on any unexpected output or nonzero exit code.

## Install and prepare

Check the archive against the SHA-256 supplied separately. To check the unpacked contents before installation, run the following in PowerShell.

~~~powershell
Get-Content .\SHA256SUMS.txt -Encoding UTF8 | ForEach-Object {
    $expected, $file = $_ -split '  ', 2
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $expected) {
        throw "Checksum mismatch in $file"
    }
}
~~~

Create a fresh environment. Pip needs access to the optional Qt and Zstandard packages or an existing package cache. Use `[zstd]` alone for CLI-only operation.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install ".\codexsync-0.2.0a2+sqlite.4-py3-none-any.whl[gui,zstd]"
.\.venv\Scripts\codexsync.exe --version
.\.venv\Scripts\python.exe .\prepare.py
~~~

Expect version `0.2.0a2+sqlite.4`. The helper reads `%USERPROFILE%\CodexSync\config.toml`. Use `--config "D:\path\config.toml"` for a different source. Default machine IDs are `Shumira` and `Caren`. If their case differs, supply the original spellings on **both** machines, for example `--shumira shumira --caren caren`. Never rename an existing machine just to match this example.

Preparation validates the shared key, the machine's own ID, all six ordered folders and the five original bindings. Additional chats are allowed. A mismatch requires investigation in Codex before proceeding. The helper creates `config-sqlite-v2.toml` beside the original. It refuses to overwrite a different file and starts no sync. The new profile uses explicit path mapping in both directions, manual conflicts, no propagated deletion, no scheduled sync and dry runs by default.

## Back up and inspect each PC

Set the first two variables again in each new PowerShell session. Adjust the configuration path if necessary. Run each command separately and check the result.

~~~powershell
$cs = ".\.venv\Scripts\codexsync.exe"
$cfg = "$env:USERPROFILE\CodexSync\config-sqlite-v2.toml"
& $cs -c $cfg state-backup create
& $cs -c $cfg state-backup list
& $cs -c $cfg doctor
& $cs -c $cfg projects sync
& $cs -c $cfg chats tree
& $cs -c $cfg sync --dry-run
~~~

The verified state archive is stored under `%LOCALAPPDATA%\CodexSync-backups\<machine>`. Keep the initial archive separately on that computer before subsequent backups rotate. It includes the local databases and required sidecars selected at backup time. Guardian's JSON snapshots alone cannot replace this archive. With pending SQLite writes, the registry reader uses extra local temporary space for a private copy of each affected database and its sidecars. Keep the Windows temporary directory local.

Expect the correct project, the six roots including the machine-specific third folder, and the original five main chats. A mapping inferred from a historical working directory does not prove a native assignment. Review every proposed overwrite and every conflict. Stop if a folder, machine, backup or project is unexpected. Never confirm a plan saved by another version.

For the optional interface, run `& ".\.venv\Scripts\codexsync-gui.exe" -c $cfg`. Use the CLI for the initial inspection. The GUI can publish project file inventory information when opened.

## First round trip

1. Create a uniquely named test chat in the intended project on Shumira. Record its ID and a short message. Close Codex. Repeat the dry run and review the **entire** plan.
2. Only after approving its contents, run `& $cs -c $cfg sync --apply` on Shumira. Wait for delivery on both computers. Do not bypass delivery checks.
3. With Codex closed on Caren, repeat the inspection, dry run and explicit apply there. Open Codex only after a successful transfer. Check the same chat ID, name, first message and project in the sidebar. Use the table below if anything is pending.
4. Continue that same chat on Caren with a second message. Close Codex. Repeat the transfer in reverse, including the wait and both previews. On Shumira check both messages exactly once, both local IDs on their respective machines, the original assignments and all six folders.
5. Check that the next unchanged run has no unexpected transfer. Test archiving and divergent continuations only with disposable data. Keep automatic operation disabled until the round trip, conflict handling and recovery have been verified on both PCs.

| Finding | Required action |
| --- | --- |
| `NOT_INDEXED_HERE` | Confirm delivery first. Let Codex index the chat and check again after closing. If it stays unlisted, review Recovery → Codex state in the new GUI while Codex is closed. Request a rebuild only deliberately, with a verified backup and time to let the next startup finish. |
| `ASSIGN_IN_CODEX` | Assign the chat in Codex. Close it and repeat `projects sync` without confirmation. |
| `LOCAL_BINDING_KEPT` | Review the different local assignment. Decide in Codex which project is correct. |
| `NOT_REGISTERED_LOCALLY` | Check the local project and identity. Matching names alone cannot establish identity. Do not repeat the old import. |
| `MISSING_FOLDER`, `LOCAL_ROOTS_DIFFER`, `AMBIGUOUS_MAPPING` | Verify each path, ordering and direction of mapping. Make folders available locally before continuing. |
| Partial sync, incomplete history or delivery error | Keep the other computer idle. Preserve both copies and the logs. Wait for missing files, review the cause and retry on the same PC. Follow recovery instructions if an unfinished operation is reported. |

Use `projects import-preview --source-machine Shumira` after receiving
histories to inspect proposed projects, root folders, and chat readiness.
The source build provides this read-only command. The experiment has
verified App Server import in scratch profiles. Production import awaits
verification in the Codex Desktop sidebar.

## Stopping and recovery

Stop both sync clients on unexpected changes. Preserve the affected machine's verified archives and current files. Reverting the configuration or uninstalling the wheel does not undo transfers. Avoid running older clients against the shared workspace. The new `projects-sqlite-v2` directory keeps immutable revisions beside the existing manifest. Retain the whole directory. A missing predecessor blocks further publication. Do not merge the preview's v1 directory into it.

`state-backup` verifies an isolated extraction of the database pair. It does not replace a live Codex profile. The ordinary `restore` command works with sync snapshots and is separate from state archives. Inspect a state archive in an empty folder on the originating PC. Never mix database generations or copy SQLite files to the other PC. Full recovery into a real profile remains a separate validation step.

See [Verification](VERIFICATION-SQLITE.md) for test evidence and the remaining limits.
