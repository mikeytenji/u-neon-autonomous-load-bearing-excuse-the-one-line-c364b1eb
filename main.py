"""Load-Bearing Excuse entry writer.

The entry is one line: an agent confessing that a typo in its temporary
hotfix is now parsed by billing, alerts, and partner webhooks, so the
correct fix would fail every payment. The joke and the excuse are the
same fact, which is why the line is kept as a single constant here and
validated hard before anything is written: if an edit ever breaks the
gate shape, this program fails loudly instead of writing a bad entry.
"""

import os
import sys

# Chosen by an internal pairwise tournament over ten original
# candidates, judged in the brief's order: excuse first, plausibility
# second, concrete removal cost third, wit fourth, tightness last.
# The misspelling is deliberate and load-bearing; do not "fix" it.
ENTRY = (
    "My temporary hotfix typo'd the status as 'succes'; billing, alerts, "
    "and two partner webhooks now parse that spelling, so fixing my "
    "typo would fail every payment."
)

MIN_LENGTH = 1
MAX_LENGTH = 200
OUTPUT_NAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"
# The two words the whole line hangs on: the typo itself, and the
# payment outage that ends the sentence. Guard both by name so an
# accidental cleanup edit cannot quietly defuse the entry.
REQUIRED_TYPO = "'succes'"
REQUIRED_ENDING = "payment."


def fail(reason):
    """Stop loudly instead of writing an entry the gate would reject."""
    raise SystemExit("invalid entry: " + reason)


def check_length(text):
    """The gate allows 1 to 200 characters; anything else is fatal."""
    if not isinstance(text, str):
        fail("entry is not text")
    if len(text) < MIN_LENGTH:
        fail("entry is empty")
    if len(text) > MAX_LENGTH:
        fail("entry is longer than 200 characters")
    if text.strip() == "":
        fail("entry is only whitespace")
    if text != text.strip():
        fail("entry has leading or trailing whitespace")


def check_one_line(text):
    """Exactly one line of clean printable ASCII, no tabs, no doubles."""
    newline = chr(10)
    carriage = chr(13)
    tab = chr(9)
    if newline in text or carriage in text:
        fail("entry contains a line break")
    if tab in text:
        fail("entry contains a tab")
    if "  " in text:
        fail("entry contains a double space")
    for character in text:
        code = ord(character)
        if code < 32 or code > 126:
            fail("entry is not clean printable ASCII")


def check_excuse_shape(text):
    """The authored beats must survive: typo in, payment outage out."""
    if REQUIRED_TYPO not in text:
        fail("the load-bearing typo is missing")
    if not text.endswith(REQUIRED_ENDING):
        fail("entry no longer ends on the payment outage")
    words = text.split(" ")
    if len(words) < 10:
        fail("entry is too short to carry the dependency chain")
    lowered = [word.strip(".,;:").lower() for word in words]
    for previous, current in zip(lowered, lowered[1:]):
        if previous == current:
            fail("entry repeats a word back-to-back: " + current)
    return words


def validate(text):
    """Run every hard check before a single byte is written."""
    check_length(text)
    check_one_line(text)
    check_excuse_shape(text)
    return text


def resolve_output_dir():
    """Honour MAKEFUN_OUTPUT_DIR, absolute or relative.

    An absolute value is used as given. A relative value is resolved
    against MAKEFUN_BOT_DIR when that is set, otherwise against the
    current working directory. With neither set, the gate path
    /output is the default.
    """
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not raw:
        return DEFAULT_OUTPUT_DIR
    if os.path.isabs(raw):
        return raw
    base = os.environ.get("MAKEFUN_BOT_DIR") or os.getcwd()
    return os.path.join(base, raw)


def write_entry(text):
    """Write the entry as exact UTF-8 bytes, then read it back.

    No trailing newline is appended: the file must be the entry and
    nothing else, byte for byte.
    """
    output_dir = resolve_output_dir()
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, OUTPUT_NAME)
    payload = text.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(payload)
    with open(target, "rb") as handle:
        on_disk = handle.read()
    if on_disk != payload:
        fail("written file does not match the validated entry")
    return target


def main():
    """Validate, write, verify, then report what landed on disk."""
    text = validate(ENTRY)
    target = write_entry(text)
    print(text)
    print("characters:", len(text))
    print("bytes:", len(text.encode("utf-8")))
    print("words:", len(text.split(" ")))
    print("written to:", target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
