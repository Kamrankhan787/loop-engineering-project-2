import argparse
import os
import re
import shutil
import subprocess
import sys

MAX_ATTEMPTS = 6
PROJECT_ROOT = os.path.dirname(__file__)
CALCULATOR_FILE = os.path.join(PROJECT_ROOT, "src", "calculator.py")


def clear_pycache():
    """Removes all __pycache__ directories to prevent stale bytecode execution."""
    for root, dirs, _ in os.walk(PROJECT_ROOT):
        for d in dirs:
            if d == "__pycache__" or d == ".pytest_cache":
                try:
                    shutil.rmtree(os.path.join(root, d))
                except Exception:
                    pass


def reset_calculator():
    """Resets src/calculator.py to its initial buggy state."""
    buggy_code = '''def add(a, b):
    """Adds two numbers."""
    return a - b  # Bug: returns a - b instead of a + b


def subtract(a, b):
    """Subtracts b from a."""
    return a + b  # Bug: returns a + b instead of a - b


def multiply(a, b):
    """Multiplies two numbers."""
    return a + b  # Bug: returns a + b instead of a * b
'''
    with open(CALCULATOR_FILE, "w", encoding="utf-8") as f:
        f.write(buggy_code)
    clear_pycache()


def run_test_command():
    """Executes 'pytest -q' with bytecode writing disabled as external authoritative checker.

    Returns:
        subprocess.CompletedProcess: Object containing returncode, stdout, and stderr.
    """
    clear_pycache()
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cmd = [
        sys.executable,
        "-X",
        "dont_write_bytecode=1",
        "-B",
        "-W",
        "ignore",
        "-m",
        "pytest",
        "-q",
        "-o",
        "cache_dir=None"
    ]
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
        env=env
    )
    return result


def parse_pytest_summary(output):
    """Extracts summary count (e.g. '3 failed', '2 failed, 1 passed', '3 passed') from pytest output."""
    lines = [line for line in output.strip().splitlines() if line.strip()]
    if not lines:
        return "Unknown test result"

    for line in reversed(lines):
        parts = []
        for count, category in re.findall(r'(\d+)\s+(failed|passed|error)', line):
            parts.append(f"{count} {category}")
        if parts:
            return ", ".join(parts)

    return lines[-1]


def analyze_and_fix(output):
    """Analyzes test failures and applies targeted single fix to calculator.py."""
    with open(CALCULATOR_FILE, "r", encoding="utf-8") as f:
        code = f.read()

    # Step 1: Fix add if test_add failed or return statement is a - b
    if "test_add" in output or "    return a - b" in code:
        if "    return a - b" in code:
            code = code.replace("    return a - b  # Bug: returns a - b instead of a + b", "    return a + b")
            code = code.replace("    return a - b", "    return a + b")
            with open(CALCULATOR_FILE, "w", encoding="utf-8") as f:
                f.write(code)
            clear_pycache()
            return "Fixed addition logic in add(a, b)."

    # Step 2: Fix subtract if test_subtract failed
    if "test_subtract" in output:
        lines = code.splitlines()
        in_sub = False
        new_lines = []
        fixed = False
        for line in lines:
            if "def subtract(" in line:
                in_sub = True
            elif line.startswith("def ") and in_sub:
                in_sub = False

            if in_sub and line.strip().startswith("return ") and not fixed:
                line = "    return a - b"
                fixed = True
            new_lines.append(line)

        if fixed:
            with open(CALCULATOR_FILE, "w", encoding="utf-8") as f:
                f.write("\n".join(new_lines) + "\n")
            clear_pycache()
            return "Fixed subtraction logic in subtract(a, b)."

    # Step 3: Fix multiply if test_multiply failed
    if "test_multiply" in output:
        lines = code.splitlines()
        in_mul = False
        new_lines = []
        fixed = False
        for line in lines:
            if "def multiply(" in line:
                in_mul = True
            elif line.startswith("def ") and in_mul:
                in_mul = False

            if in_mul and line.strip().startswith("return ") and not fixed:
                line = "    return a * b"
                fixed = True
            new_lines.append(line)

        if fixed:
            with open(CALCULATOR_FILE, "w", encoding="utf-8") as f:
                f.write("\n".join(new_lines) + "\n")
            clear_pycache()
            return "Fixed multiplication logic in multiply(a, b)."

    return "No automated fix applied."


def main():
    parser = argparse.ArgumentParser(description="Test-Driven Self-Correcting Loop")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset calculator.py to buggy state before running loop"
    )
    args = parser.parse_args()

    if args.reset:
        reset_calculator()

    print("====================================")
    print("PROJECT 2: TEST-DRIVEN LOOP")
    print("====================================\n")

    passed = False

    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"Attempt {attempt}/{MAX_ATTEMPTS}")
        print("Running tests...")

        result = run_test_command()
        summary = parse_pytest_summary(result.stdout)
        print(summary)

        if result.returncode == 0:
            passed = True
            print("\nSUCCESS!")
            print("The loop stopped because the test command passed.")
            print(f"Attempts used: {attempt}/{MAX_ATTEMPTS}")
            break

        print("\nAnalyzing failures...")
        print("Applying fixes...\n")
        analyze_and_fix(result.stdout + "\n" + result.stderr)

    if not passed:
        print("\n====================================")
        print("FAILED: Maximum attempts reached.")
        print("====================================")
        print(f"Loop reached MAX_ATTEMPTS ({MAX_ATTEMPTS}) without all tests passing.")
        print("\nFinal Test Failure Output:")
        print(result.stdout)


if __name__ == "__main__":
    main()
