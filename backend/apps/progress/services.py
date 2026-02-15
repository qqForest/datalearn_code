def normalize_output(text: str) -> str:
    if text is None:
        return ""
    s = str(text).replace("\r\n", "\n").replace("\r", "\n")
    return s.strip()


def output_matches(expected: str, actual: str) -> bool:
    return normalize_output(expected) == normalize_output(actual)
