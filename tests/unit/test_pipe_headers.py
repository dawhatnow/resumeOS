"""Resumes whose headings read 'Title | Org dates' and 'Title | tech, tech GitHub'."""

from app.importing.profile_builder import ProfileImporter
from app.warehouse import ProfileMerger

FIRST = """Jane Doe
Experience
Software Engineer | Acme Travel Sept 2025 – Present
• Built an inquiry flow that replaced
email intake.
Research Fellow, Assessment Stage | AI Safety Dec 2026
• Designed an experiment with 4 conditions.
Projects
Night Watch: Container Monitor | FastAPI, Redis, React Team project GitHub
• Built a live service map.
Seat Booking Backend | Python, PostgreSQL GitHub
• Added row locks | pooled transactions,
so exactly one booking succeeds.
Open Source Contributions
Tiny-C | C99, libFuzzer Merged Dec 2026 PR #19
• Wrote a fuzz harness.
Education
University of Somewhere
"""

SECOND = """Jane Doe
Projects
Seat Booking Backend | Python, PostgreSQL, Docker GitHub
• Added row locks | pooled transactions,
so exactly one booking succeeds.
• Wrote 20 fault tests.
Order Book Engine | C++20, CMake GitHub
• Built a limit order book.
Night Watch: Container Monitor | FastAPI, Redis, React Team project GitHub
• Streamed analysis over SSE.
"""


def _load(text):
    return ProfileImporter().import_text(text)


def test_pipe_jobs_are_split():
    jobs = _load(FIRST).experiences
    assert [(j.title, j.org, j.dates) for j in jobs] == [
        ("Software Engineer", "Acme Travel", "Sept 2025 – Present"),
        ("Research Fellow, Assessment Stage", "AI Safety", "Dec 2026"),
    ]
    assert [b.text for b in jobs[0].bullets] == ["Built an inquiry flow that replaced email intake."]


def test_pipe_projects_are_split_and_labels_are_not_tech():
    projects = _load(FIRST).projects
    assert [(p.title, p.tech, p.dates) for p in projects] == [
        ("Night Watch: Container Monitor", ["FastAPI", "Redis", "React"], None),
        ("Seat Booking Backend", ["Python", "PostgreSQL"], None),
        ("Tiny-C", ["C99", "libFuzzer"], "Dec 2026"),
    ]
    assert [len(p.bullets) for p in projects] == [1, 1, 1]


def test_wrapped_bullet_with_a_pipe_is_not_a_heading():
    text = "Projects\nApp | Python, Redis GitHub\n• Handles many formats such as\ncsv | json, xml, and yaml files.\n"
    [project] = _load(text).projects
    assert project.bullets[0].text.endswith("csv | json, xml, and yaml files.")


def test_same_projects_in_a_different_order_merge_by_name():
    merged, _ = ProfileMerger().merge(_load(FIRST), _load(SECOND))
    assert {p.title: len(p.bullets) for p in merged.projects} == {
        "Night Watch: Container Monitor": 2,
        "Seat Booking Backend": 2,  # the shared bullet is kept once
        "Tiny-C": 1,
        "Order Book Engine": 1,
    }
