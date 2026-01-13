from pathlib import Path

def detect_error_file(stderr: str, project_root: Path) -> str | None:
    """
    Returns the deepest project file from a Python traceback.
    """
    if not stderr:
        return None

    files = []

    for line in stderr.splitlines():
        line = line.strip()
        if line.startswith('File "'):
            try:
                path = line.split('File "', 1)[1].split('"', 1)[0]
                p = Path(path).resolve()
                if project_root in p.parents or p == project_root:
                    files.append(p)
            except Exception:
                continue

    if not files:
        return None

    # deepest file = last in traceback
    return str(files[-1])
