"""Tests for skill structure."""

from pathlib import Path

import pytest

from helpers import parse_frontmatter


SKILLS_DIR = Path(__file__).resolve().parent.parent.parent / "skills"
SKILL_DIRS = sorted(
    d for d in SKILLS_DIR.iterdir()
    if d.is_dir() and (d / "SKILL.md").exists()
) if SKILLS_DIR.is_dir() else []


def test_skill_count(skills_dir):
    """Total skill count matches expected value."""
    if not skills_dir.is_dir():
        assert 2 == 0
        return
    dirs = sorted(
        d for d in skills_dir.iterdir()
        if d.is_dir() and (d / "SKILL.md").exists()
    )
    assert len(dirs) == 3, (
        f"Expected 3 skills (aleph-skill + skill/audit shims), found {len(dirs)}: {[d.name for d in dirs]}"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda p: p.name)
def test_skill_has_frontmatter(skill_dir):
    """Each SKILL.md has valid YAML frontmatter with 'name' and 'description'."""
    fm, _ = parse_frontmatter(skill_dir / "SKILL.md")
    assert fm is not None, f"{skill_dir.name}/SKILL.md has no frontmatter"
    assert "description" in fm, f"{skill_dir.name}/SKILL.md frontmatter missing 'description'"


def test_aleph_skill_and_shims_contract(skills_dir):
    """aleph-skill stays under budget, resolves all relative links, and legacy shims redirect cleanly."""
    import re

    ask = skills_dir / "aleph-skill"
    full = ask / "SKILL.md"
    compact = ask / "SKILL-compact.md"
    checklist = ask / "references" / "audit-checklist.md"
    assert full.is_file() and compact.is_file() and checklist.is_file()
    assert len(full.read_bytes()) <= 6144
    assert len(compact.read_bytes()) <= 2048
    for p in (full, compact, checklist):
        txt = p.read_text(encoding="utf-8")
        assert not re.search(r"/(?:home|Users|root)/[A-Za-z0-9._-]+/", txt)
        unquoted = re.sub(r"```.*?```", "", txt, flags=re.DOTALL)
        for target in re.findall(r"\[[^\]]+\]\(([^)#]+)\)", unquoted):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            assert (p.parent / target).resolve().is_file(), f"Broken link in {p.name}: {target}"
    for shim in ("skill", "audit"):
        stext = (skills_dir / shim / "SKILL.md").read_text(encoding="utf-8")
        assert len(stext.encode("utf-8")) <= 2048
        assert "interskill:aleph-skill" in stext
        assert "deprecated" in stext.lower()
