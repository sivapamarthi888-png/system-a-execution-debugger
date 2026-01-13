from pathlib import Path
import builtins
from executor import run_python_file
from runner import main as run_system

TARGET = Path("target.py")

TESTS = [
    {
        "name": "ZeroDivisionError_safe",
        "code": """\
def divide(a, b):
    return a / b

print(divide(10, 0))
""",
        "should_fix": True
    },
    {
        "name": "NameError_safe",
        "code": """\
print(result)
""",
        "should_fix": True
    },
    {
        "name": "TypeError_safe",
        "code": """\
print(len(5))
""",
        "should_fix": True
    },
    {
        "name": "AttributeError_unsafe_nested",
        "code": """\
x = 5
print(x.append(1))
""",
        "should_fix": False
    },
    {
        "name": "AttributeError_safe_simple",
        "code": """\
x = 5
x.append(1)
""",
        "should_fix": True
    },
        {
        "name": "IndexError_safe_simple",
        "code": """\
arr = [1, 2]
arr[5]
""",
        "should_fix": True
    },
    {
        "name": "IndexError_unsafe_nested",
        "code": """\
print([1, 2][5])
""",
        "should_fix": False
    },
     {
        "name": "KeyError_safe_simple",
        "code": """\
d = {}
d["a"]
""",
        "should_fix": True
    },
    {
        "name": "KeyError_unsafe_nested",
        "code": """\
print({"a": 1}["b"])
""",
        "should_fix": False
    },   
]

def run_test(test):
    print(f"\n=== TEST: {test['name']} ===")
    TARGET.write_text(test["code"])

    # initial run must fail
    result = run_python_file(str(TARGET))
    if result["success"]:
        print("❌ FAIL: did not fail initially")
        return

    print("Initial failure detected ✔")

    # auto-approve fixes
    builtins.input = lambda _: "y"

    run_system()

    final = run_python_file(str(TARGET))

    if test["should_fix"]:
        if final["success"]:
            print("✔ PASS: fixed by execution")
        else:
            print("❌ FAIL: expected fix but still failing")
    else:
        if final["success"]:
            print("❌ FAIL: unsafe fix was applied")
        else:
            print("✔ PASS: unsafe fix correctly refused")

def main():
    for test in TESTS:
        run_test(test)

if __name__ == "__main__":
    main()
