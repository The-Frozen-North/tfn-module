"""Checks that every description we change is translated, and that the translations agree with the English."""
import re

import pytest

import tfn

LANGUAGES = {"de": "cp1252", "es": "cp1252", "fr": "cp1252", "it": "cp1252", "pl": "cp1250"}
LITERAL = re.compile(r'"((?:[^"\\]|\\.)*)"')


def unescape(source, encoding):
    """What the game shows for a run of joined string literals."""
    text = "".join(LITERAL.findall(source))
    assert text.isascii(), "write accented letters as \\x escapes"
    text = text.replace("\\n", "\n").replace('\\"', '"')
    return re.sub(r"\\x([0-9a-f]{2})", lambda m: bytes([int(m[1], 16)]).decode(encoding), text)


def read(name):
    return (tfn.NSS / f"{name}.nss").read_text(encoding="utf-8")


def english():
    calls = re.findall(r"SetTlkOverride\((\d+),(.*?)\);", read("tlk_overrides"), re.S)
    return {int(ref): unescape(text, "cp1252") for ref, text in calls}


def translation(language):
    cases = re.findall(r"case (\d+):[^\n]*\n\s*return (.*?);\n", read(f"inc_tlk_{language}"), re.S)
    return {int(ref): unescape(text, LANGUAGES[language]) for ref, text in cases}


def numbers(text):
    return sorted(re.findall(r"\d+", text))


def test_every_description_is_sent():
    sent = re.findall(r"TranslateTlkOverride\(oPC, (\d+), nLanguage\)", read("inc_tlk"))
    assert sorted(map(int, sent)) == sorted(english())


@pytest.mark.parametrize("language", LANGUAGES)
def test_translation_matches_english(language):
    ours, theirs = english(), translation(language)
    assert sorted(theirs) == sorted(ours), "translate every description in tlk_overrides.nss, and no others"
    for ref, text in theirs.items():
        assert numbers(text) == numbers(ours[ref]), f"{language} {ref}: the numbers differ from the English"
        assert text.count("\n") == ours[ref].count("\n"), f"{language} {ref}: a line is missing or extra"
