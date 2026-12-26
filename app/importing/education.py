import re

from app.importing.text_utils import is_bullet, strip_bullet
from app.models import EducationEntry

# Month names only: "Computer Science 2020" is a degree and a year, not a date "Science 2020".
_DATE_TOKEN = (
    r"(?:\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|Spring|Summer|Fall|Autumn|Winter)[a-z]*\.?\s*)?\b\d{4}"
)
_DATE_RANGE = rf"{_DATE_TOKEN}\s*[–\-]\s*(?:Present|{_DATE_TOKEN})"
_TRAILING_DATE_RE = re.compile(rf"((?:Expected\s+)?{_DATE_RANGE}|(?:Expected\s+)?{_DATE_TOKEN})\s*$")


_DETAIL_LABEL_RE = re.compile(r"\s+(?=(?:Relevant\s+)?(?:Coursework|Courses|Awards|Honou?rs|Activities):)")


def _split_trailing_dates(line: str) -> tuple[str, str | None]:
    match = _TRAILING_DATE_RE.search(line)
    if not match:
        return line, None
    return line[: match.start()].strip(" ,;|"), match.group(1).strip()


def tidy_education(entry: EducationEntry) -> EducationEntry:
    """'School | Degree Expected Apr 2028' on one line → separate fields. What
    was read as the degree is then really the lines below it (GPA, coursework).
    Entries already in separate fields come back unchanged."""
    school, sep, rest = entry.school.partition(" | ")
    if not sep:
        return entry
    degree, dates = _split_trailing_dates(rest)
    below = _DETAIL_LABEL_RE.split(entry.degree) if entry.degree else []
    return EducationEntry(
        school=school.strip(), degree=degree or None, dates=dates or entry.dates, details=below + list(entry.details)
    )


class EducationParser:
    """Parses an Education section into entries: school line, then a degree
    line (with a trailing date/date-range split off), then detail bullets.
    Handles wrapped continuation lines the same way ItemParser does."""

    def parse(self, lines: list[str]) -> list[EducationEntry]:
        entries: list[EducationEntry] = []
        current: EducationEntry | None = None
        state = "school"  # school -> degree -> details

        for raw in lines:
            line = raw.strip()
            if not line:
                continue

            if is_bullet(line):
                if current is not None:
                    current.details.append(strip_bullet(line))
                    state = "details"
                continue

            if current is None:
                current = EducationEntry(school=line)
                entries.append(current)
                state = "school"
            elif state == "school":
                current.degree, current.dates = _split_trailing_dates(line)
                state = "degree"
            elif state == "degree":
                current.degree = f"{current.degree} {line}".strip()
            elif state == "details" and current.details:
                current.details[-1] = f"{current.details[-1]} {line}".strip()

        return [tidy_education(e) for e in entries]
