import difflib

def unified_diff(old: str, new: str) -> list[str]:
    return list(difflib.ndiff(old.splitlines(), new.splitlines()))

