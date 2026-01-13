import argparse
from pathlib import Path
from difflib import unified_diff

from executor import run_python_file, display_result
from editor import apply_edit, restore_backup
from fixer import suggest_fix
from logger import log_event
from config import load_config
from traceback_utils import detect_error_file


def parse_args():
    parser = argparse.ArgumentParser(
        description="System A – Execution-first debugging system"
    )
    parser.add_argument(
        "--target",
        default="target.py",
        help="Entry point Python file",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview fixes without applying",
    )
    parser.add_argument(
        "--no-log",
        action="store_true",
        help="Disable logging",
    )
    return parser.parse_args()


def is_syntax_error(stderr: str) -> bool:
    return "SyntaxError" in stderr or "IndentationError" in stderr


def read_file(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def diff_stats(diff_lines):
    added = sum(1 for l in diff_lines if l.startswith("+") and not l.startswith("+++"))
    removed = sum(1 for l in diff_lines if l.startswith("-") and not l.startswith("---"))
    return added, removed


def ask_approval() -> bool:
    while True:
        ans = input("Apply this fix? [y/n]: ").strip().lower()
        if ans in ("y", "n"):
            return ans == "y"


def extract_error(stderr: str) -> str:
    return stderr.splitlines()[-1] if stderr else ""


def main():
    args = parse_args()
    cfg = load_config()

    ENTRY_POINT = args.target
    DRY_RUN = args.dry_run

    MAX_ATTEMPTS = cfg["max_attempts"]
    MAX_DIFF_LINES = cfg["max_diff_lines"]
    LOGGING_ENABLED = cfg.get("logging", True) and not args.no_log

    attempts = 0

    print("\n--- INITIAL RUN ---")
    result = run_python_file(ENTRY_POINT)
    display_result(result)

    PROJECT_ROOT = Path(".").resolve()

    # ------------------------------
    # SyntaxError → read-only
    # ------------------------------
    if not result["success"] and is_syntax_error(result["stderr"]):
        if LOGGING_ENABLED:
            log_event({
                "entry_point": ENTRY_POINT,
                "error_file": ENTRY_POINT,
                "attempt": 0,
                "error": extract_error(result["stderr"]),
                "outcome": "syntax_error_read_only",
            })
        print("Syntax error detected. Read-only mode. No fixes will be attempted.")
        return

    # ------------------------------
    # Already successful
    # ------------------------------
    if result["success"]:
        if LOGGING_ENABLED:
            log_event({
                "entry_point": ENTRY_POINT,
                "attempt": 0,
                "outcome": "already_successful",
            })
        print("Already successful. No fix needed.")
        return

    # ------------------------------
    # Detect error file
    # ------------------------------
    ERROR_FILE = detect_error_file(result["stderr"], PROJECT_ROOT)
    EDIT_TARGET = ERROR_FILE if ERROR_FILE else ENTRY_POINT

    # ------------------------------
    # Fix loop
    # ------------------------------
    while attempts < MAX_ATTEMPTS:
        attempts += 1
        print(f"\n--- ATTEMPT {attempts}/{MAX_ATTEMPTS} ---")

        original = read_file(EDIT_TARGET)
        error_line = extract_error(result["stderr"])

        proposal = suggest_fix(result["stderr"], original)

        if proposal is None:
            if LOGGING_ENABLED:
                log_event({
                    "entry_point": ENTRY_POINT,
                    "error_file": EDIT_TARGET,
                    "attempt": attempts,
                    "error": error_line,
                    "outcome": "no_safe_fix",
                })
            print("No safe fix available. Stopping.")
            return

        diff_lines = list(
            unified_diff(
                original.splitlines(),
                proposal.splitlines(),
                lineterm="",
            )
        )

        added, removed = diff_stats(diff_lines)

        print("\n--- PROPOSED DIFF (PREVIEW ONLY) ---")
        print("\n".join(diff_lines))
        print(f"\nDiff stats → added: {added}, removed: {removed}")

        if added + removed > MAX_DIFF_LINES:
            print("✘ Diff exceeds safety limits.")
            return

        if DRY_RUN:
            print("Dry-run mode: no changes will be applied.")
            return

        if not ask_approval():
            print("Human rejected fix.")
            return

        print("\n--- APPLYING FIX ---")
        print(apply_edit(EDIT_TARGET, proposal))

        print("\n--- RE-RUNNING ---")
        result = run_python_file(ENTRY_POINT)
        display_result(result)

        if result["success"]:
            if LOGGING_ENABLED:
                log_event({
                    "entry_point": ENTRY_POINT,
                    "error_file": EDIT_TARGET,
                    "attempt": attempts,
                    "outcome": "kept_after_success",
                })
            print("✔ Fix verified by execution. Keeping changes.")
            return
        else:
            restore_backup(EDIT_TARGET)
            print("✘ Fix failed. Rolling back.")

    print("\n✘ Max attempts reached. Stopping.")


if __name__ == "__main__":
    main()
