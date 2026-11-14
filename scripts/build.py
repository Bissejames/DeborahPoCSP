"""Render the About content into the original single-page website."""
import json
import re
import shutil
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DIST = ROOT / "dist"
IMAGE_FOLDER = PurePosixPath("images/about-cms")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}


def escaped_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must contain text.")
    return escape(value.strip())


def image_url(value, label):
    if not isinstance(value, str):
        raise ValueError(f"{label} must be an image path.")
    path = PurePosixPath(unquote(value).removeprefix("/"))
    if (
        not path.is_relative_to(IMAGE_FOLDER)
        or ".." in path.parts
        or path.suffix.lower() not in IMAGE_EXTENSIONS
        or not (SITE / path).is_file()
    ):
        raise ValueError(f"{label} must refer to an existing About image: {value!r}")
    # Relative URLs work at both the site root and a GitHub Pages project path.
    return quote(path.as_posix(), safe="/")


def build():
    content = json.loads((ROOT / "content/about.json").read_text(encoding="utf-8"))
    paragraphs = content["paragraphs"]
    if not isinstance(paragraphs, list) or not paragraphs:
        raise ValueError("About paragraphs must contain at least one paragraph.")

    replacements = {
        "EYEBROW": escaped_text(content["eyebrow"], "Small heading"),
        "HEADING": escaped_text(content["heading"], "About heading"),
        "PARAGRAPHS": "\n".join(
            f"        <p>{escaped_text(paragraph, f'Paragraph {number}')}</p>"
            for number, paragraph in enumerate(paragraphs, 1)
        ),
    }
    for key in ("main", "secondary"):
        replacements[f"{key.upper()}_IMAGE"] = image_url(content[f"{key}_image"], key)
        replacements[f"{key.upper()}_ALT"] = escaped_text(content[f"{key}_alt"], f"{key} description")
    for number, key in enumerate(("mentorship", "empowerment", "maternal_support"), 1):
        replacements[f"PILLAR_{number}_HEADING"] = escaped_text(content[f"{key}_heading"], key)
        replacements[f"PILLAR_{number}_BODY"] = escaped_text(content[f"{key}_body"], key)

    template = (SITE / "index.template.html").read_text(encoding="utf-8")
    rendered = re.sub(r"\{\{ABOUT_([A-Z_0-9]+)\}\}", lambda match: replacements[match[1]], template)

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(SITE / "images", DIST / "images")
    (DIST / "index.html").write_text(rendered, encoding="utf-8")
    print(f"Built {DIST / 'index.html'}")


if __name__ == "__main__":
    build()
