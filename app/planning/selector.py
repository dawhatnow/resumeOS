"""Choose which bullets of one job/project to print: best first, no repeats.

Merging several resumes leaves the same work worded two ways. A bullet is a
repeat when the other chosen bullets already say nearly all of it.
"""

import re
from collections.abc import Callable

from app.importing.text_utils import extract_numbers
from app.models import Bullet

# Share of a bullet's words the other bullets must already contain.
REPEAT_OVERLAP = 0.7

_WORD = re.compile(r"[a-z0-9+#]+")
_STOP = set(
    "a an and as at by for from in into is it its my of on or our own per so that the their then "
    "this through to using via was were when where which while with without".split()
)


def _words(text: str) -> set[str]:
    return set(_WORD.findall(text.lower())) - _STOP


def is_repeat(text: str, others: list[str]) -> bool:
    """True if the others together already cover this bullet. A number none of
    them has is a new fact, so that bullet is never a repeat."""
    words = _words(text)
    if not words or not others:
        return False
    if set(extract_numbers(text)) - {n for o in others for n in extract_numbers(o)}:
        return False
    return len(words & set().union(*map(_words, others))) / len(words) >= REPEAT_OVERLAP


def choose_bullets(
    bullets: list[Bullet], limit: int, gain: Callable[[Bullet, list[Bullet]], float]
) -> list[Bullet]:
    """Greedy: repeatedly take the bullet with the highest gain given those
    already taken. Ties keep warehouse order. May return fewer than `limit`
    when only repeats are left."""
    dropped: set[str] = set()
    while True:
        chosen: list[Bullet] = []
        while len(chosen) < limit:
            texts = [b.text for b in chosen]
            left = [
                b for b in bullets
                if b.id not in dropped and b not in chosen and not is_repeat(b.text, texts)
            ]
            if not left:
                break
            chosen.append(max(left, key=lambda b: gain(b, chosen)))
        # A short version can be taken before the fuller one that covers it.
        repeat = next(
            (b for b in chosen if is_repeat(b.text, [o.text for o in chosen if o is not b])), None
        )
        if repeat is None:
            return chosen
        dropped.add(repeat.id)
