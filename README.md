# System A — Execution-First Debugging System

## What this is
A deterministic, human-in-the-loop debugging system that:
- Runs Python code
- Captures real execution results
- Applies minimal fixes
- Verifies fixes by re-execution
- Never guesses
- Never edits without approval

## Core Principles
- Execution is truth
- Intelligence is secondary
- Safety over coverage
- Human remains in control

## Supported Errors
- ZeroDivisionError
- NameError
- TypeError (safe subset)
- AttributeError (safe subset)
- IndexError (safe subset)
- KeyError (safe subset)
- SyntaxError (read-only)

## How to Run
```bash
python runner.py