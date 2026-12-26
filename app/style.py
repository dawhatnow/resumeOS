"""Resume look: theme, accent colour, section order. Layout only — never content.

Saved in ~/.resume/style.yaml so the next resume starts from your last choice.
"""

import os
from dataclasses import asdict, dataclass
from pathlib import Path

import yaml

THEMES = {
    # font; base sizes, largest that fits wins; margins (x, y in inches); heading
    # style; space: (tightest, normal, roomiest) multiplier on every vertical gap
    "classic": {"font": "Libertinus Serif", "sizes": (11.0, 10.5, 10.0, 9.5), "margin": (0.65, 0.55), "heading": "smallcaps", "space": (0.3, 1.0, 1.5)},
    "modern": {"font": "Lato", "sizes": (10.5, 10.0, 9.5, 9.0), "margin": (0.65, 0.55), "heading": "caps", "space": (0.3, 1.0, 1.5)},
    "compact": {"font": "Libertinus Serif", "sizes": (10.0, 9.5), "margin": (0.5, 0.4), "heading": "bold", "space": (0.3, 0.8, 1.0)},
    "academic": {"font": "New Computer Modern", "sizes": (10.5, 10.0, 9.5), "margin": (0.6, 0.5), "heading": "smallcaps", "space": (0.3, 1.0, 1.4)},
}
ACCENTS = {"navy": "#1f3a5f", "teal": "#0f6b6b", "burgundy": "#7a1f33", "forest": "#2d5a3d", "black": "#222222"}
ORDERS = {
    "education-first": ["education", "experience", "projects", "awards", "skills"],
    "experience-first": ["experience", "projects", "awards", "skills", "education"],
}
THEME_BLURBS = {
    "classic": "book-style serif, small-caps headings",
    "modern": "Lato sans-serif, spaced uppercase headings",
    "compact": "tighter spacing and margins — fits more",
    "academic": "the LaTeX look (Computer Modern)",
}


@dataclass
class ResumeStyle:
    theme: str = "classic"
    accent: str = "navy"
    order: str = "education-first"

    def valid(self) -> "ResumeStyle":
        return ResumeStyle(
            theme=self.theme if self.theme in THEMES else "classic",
            accent=self.accent if self.accent in ACCENTS else "navy",
            order=self.order if self.order in ORDERS else "education-first",
        )

    @property
    def spec(self) -> dict:
        return THEMES[self.valid().theme]

    def describe(self) -> str:
        s = self.valid()
        return f"{s.theme} · {s.accent} · {s.order}"


def style_path() -> Path:
    root = os.environ.get("RESUME_HOME")
    return (Path(root).expanduser() if root else Path.home() / ".resume") / "style.yaml"


def load_style() -> ResumeStyle:
    try:
        data = yaml.safe_load(style_path().read_text()) or {}
        return ResumeStyle(**{k: str(v) for k, v in data.items() if k in {"theme", "accent", "order"}}).valid()
    except (OSError, yaml.YAMLError, TypeError):
        return ResumeStyle()


def save_style(style: ResumeStyle) -> None:
    path = style_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(asdict(style.valid()), sort_keys=False))
