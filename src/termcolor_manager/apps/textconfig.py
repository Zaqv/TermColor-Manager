import os

START_MARKER = "# >>> termcolor-manager start >>>"
END_MARKER = "# <<< termcolor-manager end <<<"


def replace_or_append_line(content, pattern, new_line, section_header=None):
    lines = content.splitlines()
    filtered = [line for line in lines if not pattern.match(line)]

    if section_header is None:
        filtered.append(new_line)
        return "\n".join(filtered) + "\n"

    result = []
    inserted = False
    for line in filtered:
        result.append(line)
        if not inserted and line.strip() == section_header:
            result.append(new_line)
            inserted = True

    if not inserted:
        result.append(section_header)
        result.append(new_line)

    return "\n".join(result) + "\n"


def inject_block(file_path, block_content, start_marker=START_MARKER, end_marker=END_MARKER):
    file_path = os.path.expanduser(file_path)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    existing = ""
    if os.path.isfile(file_path):
        with open(file_path, "r", encoding="utf-8") as handle:
            existing = handle.read()

    if start_marker in existing and end_marker in existing:
        before, _, remainder = existing.partition(start_marker)
        _, _, after = remainder.partition(end_marker)
        new_content = f"{before}{start_marker}\n{block_content}\n{end_marker}{after}"
    else:
        separator = "\n" if existing and not existing.endswith("\n") else ""
        new_content = f"{existing}{separator}{start_marker}\n{block_content}\n{end_marker}\n"

    with open(file_path, "w", encoding="utf-8") as handle:
        handle.write(new_content)

    return file_path


def remove_block(file_path, start_marker=START_MARKER, end_marker=END_MARKER):
    file_path = os.path.expanduser(file_path)
    if not os.path.isfile(file_path):
        return False
    with open(file_path, "r", encoding="utf-8") as handle:
        existing = handle.read()
    if start_marker not in existing:
        return False
    before, _, remainder = existing.partition(start_marker)
    _, _, after = remainder.partition(end_marker)
    with open(file_path, "w", encoding="utf-8") as handle:
        handle.write(before + after)
    return True


def remove_block_if_contains(file_path, required_text):
    file_path = os.path.expanduser(file_path)
    if not os.path.isfile(file_path):
        return False
    with open(file_path, "r", encoding="utf-8") as handle:
        existing = handle.read()
    if START_MARKER not in existing or END_MARKER not in existing:
        return False
    _, _, remainder = existing.partition(START_MARKER)
    block, separator, _ = remainder.partition(END_MARKER)
    if not separator or required_text not in block:
        return False
    return remove_block(file_path)
