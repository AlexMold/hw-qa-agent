"""Deterministic PII sanitizer (R5.S4, task 4).

Regex (email/phone/card/account/tax-id) + a name dictionary -> tokenized text
(``[CLIENT_NAME]``, ``[ACCOUNT_ID]``, ...). Applied BEFORE any LLM call, before
logging and before the retrieval query is built; the same function sanitizes
feedback comments.

A7 named limit: redaction = regex + dictionary, NOT full NER. Novel name forms
(lowercase, uncommon names, single tokens without context) may pass.
"""

from __future__ import annotations

import logging
import re

FIRST_NAMES = frozenset(
    """John James Robert Michael William David Richard Joseph Thomas Charles Daniel Matthew
Anthony Mark Donald Steven Paul Andrew Joshua Kenneth Kevin Brian George Edward Ronald Timothy
Jason Jeffrey Ryan Jacob Gary Nicholas Eric Jonathan Stephen Larry Justin Scott Brandon Benjamin
Samuel Gregory Frank Alexander Raymond Patrick Jack Dennis Jerry Tyler Aaron Jose Adam Henry
Nathan Douglas Zachary Peter Kyle Walter Ethan Jeremy Harold Keith Christian Roger Noah Gerald
Carl Terry Sean Austin Arthur Lawrence Jesse Dylan Bryan Joe Jordan Billy Bruce Albert Willie
Gabriel Logan Alan Juan Wayne Roy Ralph Randy Eugene Vincent Russell Louis Philip Bobby Johnny
Bradley Mary Patricia Jennifer Linda Elizabeth Barbara Susan Jessica Sarah Karen Nancy Lisa
Margaret Betty Sandra Ashley Kimberly Emily Donna Michelle Carol Amanda Melissa Deborah Stephanie
Rebecca Laura Sharon Cynthia Kathleen Amy Shirley Angela Helen Anna Brenda Pamela Nicole Emma
Samantha Katherine Christine Debra Rachel Carolyn Janet Maria Heather Diane Julie Joyce Victoria
Kelly Christina Lauren Joan Evelyn Judith Andrea Hannah Megan Alicia""".split()
)

LAST_NAMES = frozenset(
    """Smith Johnson Williams Brown Jones Garcia Miller Davis Rodriguez Martinez Hernandez Lopez
Gonzalez Wilson Anderson Thomas Taylor Moore Jackson Martin Lee Perez Thompson White Harris
Sanchez Clark Ramirez Lewis Robinson Walker Young Allen King Wright Scott Torres Nguyen Hill
Flores Green Adams Nelson Baker Hall Rivera Campbell Mitchell Carter Roberts Gomez Phillips Evans
Turner Diaz Parker Cruz Edwards Collins Reyes Stewart Morris Morales Murphy Cook Rogers Gutierrez
Ortiz Morgan Cooper Peterson Bailey Reed Kelly Howard Ramos Kim Cox Ward Richardson Watson Brooks
Chavez Wood James Bennett Gray Mendoza Ruiz Hughes Price Alvarez Castillo Sanders Patel Myers Long
Ross Foster Jimenez Powell Jenkins Perry Russell Sullivan Bell Coleman Butler Henderson Barnes
Gonzales Fisher Vasquez Simmons Romero Jordan Patterson Alexander Hamilton Graham Reynolds Griffin
Wallace Moreno West Cole Hayes Bryant Herrera Gibson Ellis Tran Medina Aguilar Stevens Murray Ford
Castillo Marshall Owens Harrison Fernandez McDonald""".split()
)

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# 13-19 digits, optionally space/dash grouped (card numbers).
_CARD = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")
_PHONE = re.compile(r"\+\d[\d ().-]{6,}\d")
_ACCOUNT = re.compile(
    r"\b(?:account|acct|customer|client)\s*(?:id|no|number|#)?\s*[:#]?\s*\d{6,}\b",
    re.IGNORECASE,
)
_TAX = re.compile(r"\b(?:tax\s*id|ein|ssn|itin)\s*[:#]?\s*[\d-]{6,}\b", re.IGNORECASE)
_FIRST_ALT = "|".join(sorted(FIRST_NAMES))
_NAME = re.compile(rf"\b({_FIRST_ALT})\s+([A-Z][a-z]+)(?:\s+([A-Z][a-z]+))?\b")
_HONORIFIC = re.compile(r"\b(Mr|Mrs|Ms|Dr)\.?\s+([A-Z][a-z]+)\b")


def _is_name(word: str) -> bool:
    return word in FIRST_NAMES or word in LAST_NAMES


def _name_sub(m: re.Match[str]) -> str:
    if not _is_name(m.group(2)):
        return m.group(0)
    third = m.group(3)
    if third and not _is_name(third):
        return f"[CLIENT_NAME] {third}"
    return "[CLIENT_NAME]"


def _honorific_sub(m: re.Match[str]) -> str:
    if _is_name(m.group(2)):
        return f"{m.group(1)} [CLIENT_NAME]"
    return m.group(0)


def sanitize(text: str) -> str:
    """Replace PII with tokens. Order matters: card before phone before account."""
    text = _EMAIL.sub("[EMAIL]", text)
    text = _CARD.sub("[CARD_NUMBER]", text)
    text = _PHONE.sub("[PHONE]", text)
    text = _ACCOUNT.sub("[ACCOUNT_ID]", text)
    text = _TAX.sub("[TAX_ID]", text)
    text = _HONORIFIC.sub(_honorific_sub, text)
    text = _NAME.sub(_name_sub, text)
    return text


class PIIFilter(logging.Filter):
    """Defense in depth: redact PII from any log record that reaches a handler.

    The pipeline never logs question text at all; this catches accidental leaks.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:  # noqa: BLE001 - a broken record must not break logging
            return True
        cleaned = sanitize(message)
        if cleaned != message:
            record.msg = cleaned
            record.args = None
        return True
