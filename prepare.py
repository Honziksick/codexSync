"""One-off local configuration for the two Windows PCs. Does not launch a sync."""

import argparse
import json
import os
import tomllib
from pathlib import Path

from codexsync.config_edit import render_toml_value, set_value, validate_config_text
from codexsync.exceptions import CodexSyncError
from codexsync.native_registry import active, read
from codexsync.path_mapping import apply_path_mapping
from codexsync.project_sync import root_key
from codexsync.state_locator import locate_local_state_dir
from codexsync.version import __version__

PROFILE = Path(__file__).with_name("project.local.json")


def project_identity():
    """Load machine-specific identifiers and ordered paths from the private profile."""
    from uuid import UUID

    try:
        profile = json.loads(PROFILE.read_text(encoding="utf-8"))
        legacy = profile["LEGACY"]
        ids = profile["PROJECT_IDS"]
        chats = profile["THREADS"]
        if not isinstance(chats, list) or len(chats) != 5 or len(set(chats)) != 5:
            raise ValueError
        if not isinstance(ids, dict) or set(ids) != {"shumira", "caren"}:
            raise ValueError
        values = [legacy, *ids.values(), *chats]
        if len(set(values)) != len(values):
            raise ValueError
        for item in values:
            if not isinstance(item, str) or str(UUID(item)) != item:
                raise ValueError
        roots = profile["ROOTS"]
        if not isinstance(roots, list) or len(roots) != 6:
            raise ValueError
        paths = [*roots, profile["OTHER_BACKUP"]]
        if any(not isinstance(p, str) or not Path(p).is_absolute() for p in paths):
            raise ValueError
        if len(set(map(root_key, paths))) != len(paths):
            raise ValueError
        if not isinstance(profile["NAME"], str) or not profile["NAME"].strip():
            raise ValueError
        return profile
    except (OSError, KeyError, ValueError, TypeError) as exc:
        raise ValueError("Missing or invalid private project.local.json file.") from exc


def verify_project(view, machine, profile, *, review_unassigned=None):
    legacy = profile["LEGACY"]
    project = view.projects.get(legacy)
    local_id = profile["PROJECT_IDS"][machine.casefold()]
    if not project or project["name"] != profile["NAME"] or view.ids.get(local_id) != legacy:
        raise ValueError("Check the project name, local ID and shared project key.")
    roots = list(profile["ROOTS"])
    if machine.casefold() == "caren":
        roots[2] = profile["OTHER_BACKUP"]
    if list(map(root_key, project["rootPaths"])) != list(map(root_key, roots)):
        raise ValueError("Check all six project folders and their order.")
    for folder in roots:
        if not Path(folder).is_dir():
            raise ValueError(f"Folder unavailable: {folder}")
    # The strict reader accepts a desktop-only binding only for an indexed
    # chat explicitly listed in this host's pending migration record.
    issues = []
    pending_count = 0
    for tid in profile["THREADS"]:
        if tid in view.pending_unindexed:
            status = "PENDING_INDEX"
        elif tid not in view.seen:
            status = "NOT_INDEXED"
        elif tid not in view.bindings:
            if tid == review_unassigned:
                print("Review required. Indexed chat has no verified project assignment:", tid)
                continue
            status = "UNASSIGNED"
        elif view.bindings[tid] != legacy:
            status = "DIFFERENT_PROJECT"
        else:
            pending_count += int(tid in view.desktop_only)
            continue
        issues.append(f"{status} {tid}")
    if issues:
        raise ValueError("Check the original chat assignments in Codex.\n" + "\n".join(issues))
    if pending_count:
        print("Verified original desktop assignments awaiting migration:", pending_count)


def prepare(source, a, b, *, review_unassigned=None):
    if __version__ != "0.2.0a2+sqlite.4":
        raise ValueError("Run this script with Python from the new virtual environment.")
    if a.casefold() != "shumira" or b.casefold() != "caren":
        raise ValueError("Check both machine IDs.")
    target = source.with_name("config-sqlite-v2.toml")
    text = source.read_text(encoding="utf-8-sig")
    cfg = validate_config_text(text, path=source)
    machine = cfg.identity.machine_id
    if machine not in (a, b):
        raise ValueError(f"Unknown ID {machine!r}. Match the exact case of --shumira and --caren.")
    if cfg.paths.local_state_dir and not cfg.paths.local_state_dir.is_dir():
        raise ValueError("Missing Codex directory. Check paths.local_state_dir.")
    home = locate_local_state_dir(cfg)
    if not active(home):
        raise ValueError("Missing .codex-global-state.sqlite. Verify the Codex directory.")
    view = read(home, strict=True)
    profile = project_identity()
    verify_project(view, machine, profile, review_unassigned=review_unassigned)
    left_path, right_path = profile["ROOTS"][2], profile["OTHER_BACKUP"]
    if not os.environ.get("LOCALAPPDATA"):
        raise ValueError("This profile requires Windows with LOCALAPPDATA.")
    copies = Path(os.environ["LOCALAPPDATA"]) / "CodexSync-backups" / machine
    if cfg.paths.workspace_root_dir and copies.resolve().is_relative_to(cfg.paths.workspace_root_dir.resolve()):
        raise ValueError("Keep the local backup outside the shared workspace.")
    if target.resolve().is_relative_to(home.resolve()):
        raise ValueError("Keep the configuration outside .codex.")
    for section, key, value in [
        ("paths", "local_state_dir", str(home.resolve())),
        ("sync", "require_sqlite_registry", True),
        ("sync", "delete_policy", "never"),
        ("sync", "dry_run_default", True),
        ("sync", "direction", "bidirectional"),
        ("sync", "scope", "full"),
        ("sync", "close_codex", False),
        ("sync", "session_mode", "all"),
        ("conflict", "policy", "manual_abort"),
        ("handoff", "enabled", False),
        ("scheduler", "enabled", False),
        ("scheduler", "sync_at_login", False),
        ("state_backup", "root_dir", str(copies)),
        ("state_backup", "at_login", False),
        ("state_backup", "interval_hours", 0),
        ("semantic", "new_chats", "same_path"),
        ("targets", "include_roots", ["sessions"]),
    ]:
        text = set_value(text, section, key, value)
    for src, dst, left, right in [(a, b, left_path, right_path), (b, a, right_path, left_path)]:
        existing = [
            m
            for m in tomllib.loads(text).get("path_mappings", [])
            if m["source_machine"] == src
            and m["target_machine"] == dst
            and root_key(m["from"]) == root_key(left)
        ]
        if existing:
            if any(root_key(m["to"]) != root_key(right) for m in existing):
                raise ValueError("Conflicting mapping for " + left)
            continue
        row = dict(
            rule_id=f"backup-{src}-{dst}",
            source_machine=src,
            target_machine=dst,
            **{"from": left, "to": right, "case_sensitive": False},
        )
        text += "\n[[path_mappings]]\n" + "".join(f"{k} = {render_toml_value(v)}\n" for k, v in row.items())
    cfg = validate_config_text(text, path=target)
    for src, dst, left, right in [(a, b, left_path, right_path), (b, a, right_path, left_path)]:
        mapped = apply_path_mapping(left, source_machine=src, target_machine=dst, rules=cfg.path_mappings)
        if root_key(mapped.target_path) != root_key(right):
            raise ValueError("Incorrect mapping for " + left)
    if not target.exists():
        with target.open("x", encoding="utf-8") as out:
            out.write(text)
    elif target.read_text(encoding="utf-8") != text:
        raise ValueError("Refusing to overwrite an existing configuration with different contents: " + str(target))
    print(machine, "SQLite:", len(view.projects), "projects,", len(view.bindings), "bindings.")
    if view.pending_unindexed:
        print("Desktop assignments awaiting indexing:", len(view.pending_unindexed))
    print("Configuration:", target)
    print("Local backups:", copies)
    print("All chats and archives are included. Settings and project files are excluded.")
    print("No sync was started.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--shumira", default="Shumira")
    parser.add_argument("--caren", default="Caren")
    parser.add_argument("--config", type=Path, default=Path.home() / "CodexSync" / "config.toml")
    parser.add_argument("--review-unassigned", metavar="CHAT_ID",
                        help="Prepare the profile with one known unassigned chat left for review.")
    args = parser.parse_args()
    try:
        prepare(args.config, args.shumira, args.caren, review_unassigned=args.review_unassigned)
    except (OSError, ValueError, CodexSyncError) as exc:
        raise SystemExit("STOP: " + str(exc))
