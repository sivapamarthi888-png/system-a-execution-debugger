def suggest_fix(stderr: str, original_code: str) -> str | None:
    """
    Rule-based, minimal fixes only.
    Returns NEW full content or None if no safe fix exists.
    """

    lines = original_code.splitlines()

    # -------------------------------------------------
    # ZeroDivisionError
    # -------------------------------------------------
    if "ZeroDivisionError" in stderr:
        new_lines = []
        for line in lines:
            new_lines.append(line)
            if line.strip().startswith("def ") and "(" in line and ")" in line:
                indent = " " * (len(line) - len(line.lstrip()) + 4)
                new_lines.append(f"{indent}if b == 0:")
                new_lines.append(f"{indent}    return None")
        return "\n".join(new_lines)

    # -------------------------------------------------
    # NameError
    # Example: NameError: name 'x' is not defined
    # -------------------------------------------------
    if "NameError" in stderr and "is not defined" in stderr:
        try:
            missing = stderr.split("name '", 1)[1].split("'", 1)[0]
        except Exception:
            return None

        # Define missing name at top (minimal, safe)
        return "\n".join([f"{missing} = None"] + lines)

    # -------------------------------------------------
    # TypeError
    # Safe case: len() on non-iterable
    # -------------------------------------------------
    if "TypeError" in stderr:
        if "has no len()" in stderr:
            new_lines = []
            for line in lines:
                if "len(" in line:
                    indent = " " * (len(line) - len(line.lstrip()))
                    new_lines.append(f"{indent}# guarded to avoid TypeError")
                    new_lines.append(f"{indent}try:")
                    new_lines.append(f"{indent}    {line.strip()}")
                    new_lines.append(f"{indent}except TypeError:")
                    new_lines.append(f"{indent}    print(None)")
                else:
                    new_lines.append(line)
            return "\n".join(new_lines)

        # Other TypeError cases are unsafe to auto-fix
        return None

    # -------------------------------------------------
    # AttributeError
    # ONLY safe for simple pattern: x.attr(...)
    # -------------------------------------------------
    if "AttributeError" in stderr and "has no attribute" in stderr:
        try:
            attr = stderr.split("has no attribute '", 1)[1].split("'", 1)[0]
        except Exception:
            return None

        new_lines = []
        guarded = False

        for line in lines:
            stripped = line.strip()

            # accept ONLY: variable.method(...)
            if (
                not guarded
                and stripped.count("(") == 1
                and stripped.endswith(")")
                and f".{attr}(" in stripped
                and stripped[0].isidentifier()
                and "." in stripped
            ):
                obj = stripped.split(f".{attr}(", 1)[0]
                indent = " " * (len(line) - len(line.lstrip()))

                new_lines.append(f"{indent}# guarded to avoid AttributeError")
                new_lines.append(f"{indent}if hasattr({obj}, '{attr}'):")
                new_lines.append(f"{indent}    {stripped}")
                guarded = True
            else:
                new_lines.append(line)

        return "\n".join(new_lines) if guarded else None

    # -------------------------------------------------
    # IndexError
    # ONLY safe for: x[INTEGER_LITERAL]
    # -------------------------------------------------
    if "IndexError" in stderr and "list index out of range" in stderr:
        new_lines = []
        guarded = False

        for line in lines:
            stripped = line.strip()

            if (
                not guarded
                and "[" in stripped
                and "]" in stripped
                and stripped.count("[") == 1
                and stripped.count("]") == 1
            ):
                before, after = stripped.split("[", 1)
                idx = after.split("]", 1)[0]

                # index must be a literal integer
                if not idx.isdigit():
                    new_lines.append(line)
                    continue

                var = before.strip()
                indent = " " * (len(line) - len(line.lstrip()))

                new_lines.append(f"{indent}# guarded to avoid IndexError")
                new_lines.append(f"{indent}if 0 <= {idx} < len({var}):")
                new_lines.append(f"{indent}    {stripped}")
                guarded = True
            else:
                new_lines.append(line)

        return "\n".join(new_lines) if guarded else None
    # -------------------------------------------------
    # KeyError
    # ONLY safe for: dict_var["literal_key"]
    # -------------------------------------------------
    if "KeyError" in stderr:
        try:
            key = stderr.split("KeyError:")[1].strip().strip("'\"")
        except Exception:
            return None

        new_lines = []
        guarded = False

        for line in lines:
            stripped = line.strip()

            # match exactly: d["key"]
            if (
                not guarded
                and "[" in stripped
                and "]" in stripped
                and stripped.count("[") == 1
                and stripped.count("]") == 1
                and stripped.endswith("]")
            ):
                before, after = stripped.split("[", 1)
                lookup = after.split("]", 1)[0]

                # only allow string literal keys
                if lookup not in (f'"{key}"', f"'{key}'"):
                    new_lines.append(line)
                    continue

                var = before.strip()
                indent = " " * (len(line) - len(line.lstrip()))

                new_lines.append(f"{indent}# guarded to avoid KeyError")
                new_lines.append(f"{indent}if {lookup} in {var}:")
                new_lines.append(f"{indent}    {stripped}")
                guarded = True
            else:
                new_lines.append(line)

        return "\n".join(new_lines) if guarded else None
    # -------------------------------------------------
    # No safe fix available
    # -------------------------------------------------
    return None
