"""Parse a bounded transcript grammar and compare normalized clearance fields."""

from dataclasses import dataclass
import re
from typing import Literal

Status = Literal["verified", "discrepancy", "incomplete", "unsupported"]

_DIGITS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "tree": "3",
    "four": "4", "fower": "4", "five": "5", "fife": "5", "six": "6",
    "seven": "7", "eight": "8", "nine": "9", "niner": "9",
}
_DIGIT_WORD = re.compile(r"\b(?:" + "|".join(_DIGITS) + r")\b")
_THREE_DIGITS = r"(?:[0-9]{3}|[0-9] [0-9] [0-9])"
_FLIGHT_LEVEL = re.compile(
    rf"(?:(?P<action>(?:climb(?:ing)?|descend(?:ing)?)(?: and maintain| to)?"
    rf"|maintain(?:ing)?) )?(?:flight level |fl ?)(?P<value>{_THREE_DIGITS})"
)
_HEADING = re.compile(
    rf"(?:(?:turn )?(?P<turn>left|right) |fly )?heading (?P<value>{_THREE_DIGITS})"
)
_RUNWAY = re.compile(
    r"runway (?P<value>[0-9]{1,2}|[0-9] [0-9])"
    r"(?: ?(?P<side>left|right|cent(?:er|re)|[lrc]))?"
    r"(?:,? (?P<action>cleared to land|cleared for takeoff|line up and wait))?"
)
_VERTICAL_ACTIONS = {
    "climb": "climb", "climbing": "climb",
    "descend": "descend", "descending": "descend",
    "maintain": "maintain", "maintaining": "maintain",
}
_RUNWAY_ACTIONS = {
    "cleared to land": "land",
    "cleared for takeoff": "takeoff",
    "line up and wait": "line_up_and_wait",
}


@dataclass(frozen=True)
class FieldCheck:
    field: str
    expected: str | None
    received: str | None
    outcome: Literal["match", "mismatch", "missing", "unexpected"]


@dataclass(frozen=True)
class ParseIssue:
    side: Literal["controller", "pilot"]
    clause: str
    reason: Literal["unrecognized_clause", "repeated_field"]


@dataclass(frozen=True)
class Verification:
    status: Status
    checks: tuple[FieldCheck, ...] = ()
    issues: tuple[ParseIssue, ...] = ()


def _normalize(text: str) -> str:
    text = " ".join(text.casefold().split()).removesuffix(".")
    text = text.replace("take-off", "takeoff").replace("line-up", "line up")
    return _DIGIT_WORD.sub(lambda match: _DIGITS[match[0]], text)


def _parse_clause(text: str) -> dict[str, str]:
    if match := _FLIGHT_LEVEL.fullmatch(text):
        fields = {"flight_level": match["value"].replace(" ", "")}
        if action := match["action"]:
            fields["vertical_instruction"] = _VERTICAL_ACTIONS[action.split()[0]]
        return fields

    if match := _HEADING.fullmatch(text):
        value = match["value"].replace(" ", "")
        if 1 <= int(value) <= 360:
            fields = {"heading": value}
            if turn := match["turn"]:
                fields["turn"] = turn
            return fields

    if match := _RUNWAY.fullmatch(text):
        value = match["value"].replace(" ", "")
        if 1 <= int(value) <= 36:
            fields = {"runway": f"{int(value):02d}"}
            if side := match["side"]:
                fields["runway_side"] = side[0]
            if action := match["action"]:
                fields["runway_instruction"] = _RUNWAY_ACTIONS[action]
            return fields

    return {}


def _parse(
    text: str, side: Literal["controller", "pilot"]
) -> tuple[dict[str, str], list[ParseIssue]]:
    fields: dict[str, str] = {}
    issues: list[ParseIssue] = []
    for clause in text.split(";"):
        stripped = clause.strip()
        parsed = _parse_clause(_normalize(stripped))
        if not parsed:
            issues.append(ParseIssue(side, stripped, "unrecognized_clause"))
        elif fields.keys() & parsed.keys():
            issues.append(ParseIssue(side, stripped, "repeated_field"))
        else:
            fields.update(parsed)
    return fields, issues


def verify_readback(controller: str, pilot: str) -> Verification:
    """Compare one already paired controller and pilot exchange.

    Raises ValueError if either transcript is blank. An unsupported clause
    or repeated field prevents comparison of the pair.
    """
    if not controller.strip() or not pilot.strip():
        raise ValueError("Both transcripts must contain text.")

    expected, issues = _parse(controller, "controller")
    received, pilot_issues = {}, []
    if _normalize(pilot) not in {"roger", "wilco"}:
        received, pilot_issues = _parse(pilot, "pilot")
    if issues or pilot_issues:
        return Verification("unsupported", issues=tuple(issues + pilot_issues))

    checks: list[FieldCheck] = []
    for field, value in expected.items():
        actual = received.get(field)
        if actual is None:
            checks.append(FieldCheck(field, value, None, "missing"))
        else:
            outcome = "match" if value == actual else "mismatch"
            checks.append(FieldCheck(field, value, actual, outcome))
    for field in sorted(received.keys() - expected.keys()):
        checks.append(FieldCheck(field, None, received[field], "unexpected"))

    outcomes = {check.outcome for check in checks}
    if "mismatch" in outcomes:
        return Verification("discrepancy", tuple(checks))
    if "unexpected" in outcomes:
        return Verification("unsupported", tuple(checks))
    if "missing" in outcomes:
        return Verification("incomplete", tuple(checks))
    return Verification("verified", tuple(checks))
