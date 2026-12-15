# SQLite pilot verification

Local Windows build `0.2.0a2+sqlite.2`, 14 December 2026. Based on upstream revision `a588f9c0ca083efc2b36ae129cafb2d0840dbff2` and the earlier SQLite preview `0.2.0a2+sqlite.1`. See LICENSE for the GPL terms. The patch in the private distribution applies to the upstream revision. The working tree includes all preview changes needed by this build.

## Follow-up build 0.2.0a2+sqlite.3

The strict reader recognizes local desktop assignments explicitly marked as pending by the local host's version 1 migration record. It requires an indexed chat, a known and validated project, and an empty native assignment. Unmarked differences and disagreements with existing native assignments still fail. The private preparation script continues to require native bindings for the five original chats.

## Follow-up build 0.2.0a2+sqlite.4

An explicitly pending local assignment may also refer to a chat with no row in the native index. The reader reports these chats separately and leaves their assignments out of publications until they are indexed. The updated setup helper requires all five original chats to be indexed and assigned to the expected project. It accepts both native assignments and strictly verified desktop assignments awaiting migration. This case was reproduced with a synthetic registry based on the reported Shumira diagnostics.

## Why the first transfer looked successful

The earlier transfer delivered 33 chat files. Indexing the files and showing a project in the desktop app are separate operations. A legacy JSON project list could look correct even with an empty native catalogue. On the receiving machine the native project later existed, while the desktop list, order and local host map were still missing. A different third folder explained one path mismatch. It could not explain the empty sidebar.

The strict profile checks the observed pair of SQLite catalogues. It verifies the local host mapping, shared keys, local IDs, project names, desktop order membership and uniqueness, ordered roots and local chat bindings. It checks recognized desktop assignments when present. The desktop order takes precedence for display. Other schema generations and ambiguous data are refused. This check cannot prove the desktop actually rendered an item. Keep the profile option `sync.require_sqlite_registry = true` enabled.

## Changes and evidence

| Failure | Protection in this build |
| --- | --- |
| A. Native records present but the desktop list is empty | Strict preflight, compatibility checks, preparation and transfer validate the two catalogues. A stale legacy JSON file cannot repair a failed check. |
| B. A truncated peer list was accepted by apply | Both paths validate the project plan before transfer. A later project failure reports a partial sync and withholds the handoff. A retry may be necessary after earlier writes. |
| C, F, H. Aliases, concurrent arrival and stale confirmations | A plan covers local and peer history. Under the operation lock a staged revision is verified and installed exclusively after a final gate check. Prior versions stay available. A pending handoff marker covers an interruption after a binding-only write. |
| D. A copied chat lacks an assignment | CLI and GUI show pending work. A regression continues the same newly transferred chat and checks the round trip, including simulated indexing and assignment. Divergent histories remain separate. |
| E. A matching folder belongs to a different project | The private helper requires a shared key, two distinct local IDs, six ordered and available paths and the five original bindings. It rejects a reused ID and conflicting mappings. |
| G. Missing roots and review items were hidden | Each root enters the file inventory. Missing folders and review items are reported even when there are no project writes. |
| Backup and recovery | The state archive covers both databases and selected sidecars. It checks file hashes, reopens an isolated copy, compares the project view and runs SQLite quick checks. It refuses to overwrite a newly arrived archive. Nested auth files are excluded. |
| Other regressions | Tests cover paths containing spaces in Windows task metadata, the optional Zstandard decoder, Qt configuration and zero-write summaries. |

The immutable project history starts with a machine JSON document. The next revision is named by its predecessor's SHA-256 digest. The receiver checks the chain and the delivery fingerprints. Missing predecessors, unreadable documents and case collisions stop the operation. The history is retained indefinitely. This protocol applies to project publications only. It does not provide a distributed lock, an all-or-nothing transaction across the entire sync, or protection against simultaneous work on two PCs.

## Verification record

Windows x64, Python 3.12.16, PySide6 Essentials 6.12.1 with the offscreen platform, backports.zstd 1.9.0. The suite used temporary workspaces. Git fixture tests ran first with an empty template directory to avoid inherited sandbox configuration issues. The window module ran separately.

| Run | Passed | Skipped | Failed |
| --- | ---: | ---: | ---: |
| Full suite before the last WAL change, excluding the window module | 2,311 | 19 | 0 |
| Window module on the same revision | 274 | 0 | 0 |
| Final targeted rerun with the WAL fix, including registry, SQLite, state backups, project sync, handoff and GUI resource checks | 303 | 3 | 0 |
| Optional dependency checks without Qt and Zstandard | 15 | 12 | 0 |

The first two rows cover 2,585 passing tests and 19 skips in the full run. Skips reflect platform differences and optional dependency availability. The last two runs overlap the first two. The entire suite was not rerun after the isolated WAL reader change.

The earlier full run covered 33 audit regressions and 12 registry tests. The final targeted run also includes a 34th audit regression for WAL recovery. A separate 71-test run covered those modules and state backups without the private profile or implicit working-directory imports. This repeated subset is excluded from the total.

The built wheel was installed offline into a temporary directory. Package files were compared byte for byte with the source and wheel RECORD hashes were verified. The smoke trial used synthetic databases, test histories, a simulated closed-process gate and local temporary folders in place of the real paths. It exercised both profiles twice, unchanged original configurations, backup, preview, transfer, distinct project identifiers and five bindings. The optional decoder and Qt application initialized successfully. In both test profiles the final wheel backed up the two open test WALs, reopened the archived database pair in an empty location, verified a value present only in each WAL and compared each of the five restored chat files byte for byte. The real Codex application was never opened against these files.

## Remaining release checks

- Confirm actual sidebar visibility, chat indexing, names, bidirectional delivery and archive handling on both real Windows builds through OneDrive. Repeat with a conflicting continuation and a delayed file, using disposable data.
- Exercise full recovery into an isolated copy on the originating machine. Reopening archived SQLite catalogues checks their consistency. It does not establish that Codex can start from a restored profile.
- Validate other Python versions, operating systems and future desktop schemas independently. No production deployment, scheduled task changes or direct writes to the user's project records were performed.
- `PROVEN_PROJECT_REGISTRY` remains unchanged. Never use this pilot to transplant project rows, rebuild a catalogue automatically or rewrite a session index. Project creation and assignment remain user actions inside Codex.
