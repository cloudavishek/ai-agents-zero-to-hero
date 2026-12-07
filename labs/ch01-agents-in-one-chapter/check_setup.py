"""Chapter 1 setup check. Run from the repo root:  python labs/ch01-agents-in-one-chapter/check_setup.py"""
import platform
import shutil
import subprocess
import sys

OK, NO = "[ OK ]", "[FAIL]"
problems = 0


def report(passed: bool, label: str, tip: str = "") -> None:
    global problems
    print(f"{OK if passed else NO} {label}")
    if not passed:
        problems += 1
        if tip:
            print(f"       tip: {tip}")


def version_of(cmd: list[str]) -> str:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return (out.stdout or out.stderr).strip().splitlines()[0]
    except Exception:
        return ""


print(f"Checking your laptop ({platform.system()} {platform.machine()})\n")

py_ok = sys.version_info >= (3, 11)
report(py_ok, f"Python {sys.version.split()[0]} (need 3.11 or newer)",
       "install Python 3.12+ from python.org, then reopen VS Code")

in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
report(in_venv, "Running inside a virtual environment (.venv)",
       "run: python -m venv .venv  then activate it (see Laptop Setup)")

git = shutil.which("git")
report(bool(git), f"Git installed {version_of(['git', '--version']) if git else ''}".strip(),
       "install Git from git-scm.com")

code = shutil.which("code")
report(bool(code), "VS Code 'code' command on PATH",
       "in VS Code: Command Palette > 'Shell Command: Install code command in PATH' (macOS); "
       "on Windows, reinstall VS Code with 'Add to PATH' ticked")

print()
if problems == 0:
    print("All good. Yantra is ready for its first shift. Next: python labs/ch01-agents-in-one-chapter/starter/yantra_loop.py")
else:
    print(f"{problems} thing(s) to fix. See setup/Chapter-01-Laptop-Setup.docx in the repo.")
sys.exit(1 if problems else 0)
