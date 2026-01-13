import subprocess
import sys
from pathlib import Path

def run_python_file(file_path: str):
    file = Path(file_path)

    if not file.exists():
        raise FileNotFoundError(f"Target file not found: {file}")

    if file.suffix != ".py":
        raise ValueError("Only .py files are supported")

    process = subprocess.run(
        [sys.executable, str(file)],
        capture_output=True,
        text=True
    )

    return {
        "exit_code": process.returncode,
        "stdout": process.stdout,
        "stderr": process.stderr,
        "success": process.returncode == 0
    }

def display_result(result: dict):
    print("=== EXECUTION RESULT ===")
    print(f"Exit Code : {result['exit_code']}")
    print(f"Success   : {result['success']}")
    print("--- STDOUT ---")
    print(result["stdout"] or "(empty)")
    print("--- STDERR ---")
    print(result["stderr"] or "(empty)")
    print("========================")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python executor.py <target.py>")
        sys.exit(1)

    result = run_python_file(sys.argv[1])
    display_result(result)
