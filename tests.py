import shutil
from pathlib import Path
from executor import run_python_file
from runner import main as run_system

TEST_DIR = Path("test_cases")
TARGET = Path("target.py")

TESTS = {
    "zerodivision": """\
def divide(a, b):
    return a / b

print(divide(10, 0))
""",
    "nameerror": """\
print(result)
""",
    "typeerror": """\
print(len(5))
"""
}

def setup():
    TEST_DIR.mkdir(exist_ok=True)

def run_test(name, code):
    print(f"\n=== TEST: {name} ===")
    TARGET.write_text(code)

    result = run_python_file(str(TARGET))
    if result["success"]:
        print("❌ Test invalid — did not fail")
        return

    print("Initial failure detected ✔")

    # simulate human approval by monkey-patching input
    import builtins
    builtins.input = lambda _: "y"

    run_system()

    final = run_python_file(str(TARGET))
    if final["success"]:
        print("✔ Test passed — fixed by execution")
    else:
        print("❌ Test failed — still broken")

def main():
    setup()
    for name, code in TESTS.items():
        run_test(name, code)

if __name__ == "__main__":
    main()
