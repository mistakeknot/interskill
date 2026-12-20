"""Tests for skill structure."""

from pathlib import Path
import re

import pytest

from helpers import parse_frontmatter


SKILLS_DIR = Path(__file__).resolve().parent.parent.parent / "skills"
SKILL_DIRS = sorted(
    d for d in SKILLS_DIR.iterdir()
    if d.is_dir() and (d / "SKILL.md").exists()
) if SKILLS_DIR.is_dir() else []

_FENCED_CODE_RE = re.compile(r"```.*?```|~~~.*?~~~", flags=re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$", flags=re.MULTILINE)
_MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def _strip_fenced_code(text: str) -> str:
    return _FENCED_CODE_RE.sub("", text)


def _strip_code(text: str) -> str:
    return _INLINE_CODE_RE.sub(
        lambda m: "" if "](" in m.group(0) else "code",
        _strip_fenced_code(text),
    )


def _github_heading_slugs(text: str) -> set[str]:
    """Return GitHub-style markdown heading anchor slugs for a document."""
    slugs: set[str] = set()
    seen: dict[str, int] = {}
    for _, raw_heading in _HEADING_RE.findall(_strip_fenced_code(text)):
        heading = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", raw_heading)
        heading = heading.replace("`", "").replace("*", "").strip().lower()
        base = re.sub(r"[^\w\s-]", "", heading).replace(" ", "-")
        count = seen.get(base, 0)
        seen[base] = count + 1
        slugs.add(base if count == 0 else f"{base}-{count}")
    return slugs


def _extract_relative_markdown_links(text: str) -> list[str]:
    """Extract relative markdown link targets, preserving any #anchor fragment."""
    links: list[str] = []
    for target in _MD_LINK_RE.findall(_strip_code(text)):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        links.append(target)
    return links


def _assert_markdown_links_resolve(
    source_path: Path, text: str | None = None
) -> list[str]:
    """Assert every relative markdown link and #anchor in source_path resolves."""
    content = source_path.read_text(encoding="utf-8") if text is None else text
    targets = _extract_relative_markdown_links(content)
    for raw_target in targets:
        file_part, has_anchor, anchor = raw_target.partition("#")
        target_path = (
            source_path
            if file_part == ""
            else (source_path.parent / file_part).resolve()
        )
        assert target_path.is_file(), (
            f"Broken link in {source_path.name}: {raw_target}"
        )
        if has_anchor:
            assert anchor, f"Empty anchor in {source_path.name}: {raw_target}"
            target_text = (
                content
                if target_path == source_path and text is not None
                else target_path.read_text(encoding="utf-8")
            )
            slugs = _github_heading_slugs(target_text)
            assert anchor in slugs, (
                f"Broken anchor in {source_path.name}: {raw_target} "
                f"(expected one of {sorted(slugs)} in {target_path.name})"
            )
    return targets


def _extract_planted_inversion_rule_block(text: str, *, label: str) -> str:
    """Isolate the Planted-Inversion Test Rule section or item from a skill doc."""
    section = re.search(
        r"^##\s+Planted-Inversion Test Rule\b.*?(?=^##\s+|\Z)",
        text,
        flags=re.MULTILINE | re.DOTALL,
    )
    if section:
        return section.group(0)
    bullet = re.search(
        r"^-\s+(?:\[\s*\]\s+)?[^\n]*Planted-Inversion Test Rule[^\n]*",
        text,
        flags=re.MULTILINE,
    )
    if bullet:
        return bullet.group(0)
    raise AssertionError(f"{label}: missing Planted-Inversion Test Rule block")


def _assert_planted_inversion_rule(
    text: str, *, label: str, require_examples: bool = True
) -> None:
    """Assert meaning-preserving clauses and polarity of the Planted-Inversion Test Rule."""
    block = _extract_planted_inversion_rule_block(text, label=label)
    clause = re.sub(r"\s+", " ", block).strip()

    assert re.search(
        r"safety,\s+authority,\s+or\s+fail-closed\s+guardrails?"
        r"(?:\s+in\s+a\s+`SKILL\.md`\s+or\s+reference)?\s+MUST\b",
        clause,
    ), f"{label}: rule must bind safety, authority, or fail-closed guardrails directly to MUST"

    assert re.search(
        r"\bMUST\s+assert\s+the\s+(?:\*\*)?meaning-preserving\s+clause(?:\*\*)?"
        r"\s*\([^)]*polarity[^)]*forbidden\s+inverse[^)]*\),?\s+"
        r"(?:\*\*)?NEVER(?:\*\*)?\s+isolated\s+keyword\s+presence\b",
        clause,
    ), (
        f"{label}: rule must require asserting the meaning-preserving clause "
        "(polarity / forbidden inverse) and explicitly forbid isolated keyword presence"
    )

    assert not re.search(
        r"\b(?:MAY|CAN|OPTIONAL(?:LY)?|ALLOW(?:S|ED)?|OR)\s+"
        r"(?:use\s+)?isolated\s+keyword\s+presence\b",
        clause,
        flags=re.IGNORECASE,
    ), f"{label}: rule must never permit isolated keyword presence"

    assert re.search(
        r"\b(?:include|require)\s+at\s+least\s+one\s+"
        r"(?:\*\*)?planted-inversion\s+control(?:\*\*)?\b",
        clause,
        flags=re.IGNORECASE,
    ), f"{label}: rule must require at least one planted-inversion control"

    assert re.search(
        r"proving\s+that\s+inverting\s+or\s+weakening\s+the\s+guardrail\b"
        r".{0,220}?\bcauses\s+the\s+test\s+to\s+(?:\*\*)?FAIL(?:\*\*)?\b",
        clause,
    ), (
        f"{label}: planted-inversion control must prove that inverting or "
        "weakening the guardrail causes the test to FAIL"
    )

    assert not re.search(
        r"inverting\s+or\s+weakening\s+the\s+guardrail\b"
        r".{0,220}?\bcauses\s+the\s+test\s+to\s+(?:\*\*)?PASS(?:\*\*)?\b",
        clause,
        flags=re.IGNORECASE,
    ), f"{label}: inverted polarity detected (guardrail inversion must FAIL, not PASS)"

    if require_examples:
        assert re.search(
            r"in-memory\s+mutated\s+string", clause, flags=re.IGNORECASE
        ), f"{label}: rule must document the in-memory mutated string helper pattern"
        assert re.search(
            r"`INCOMPLETE`/`PASS`.*dropping\s+a\s+mandatory\s+case"
            r".*turning\s+a\s+prohibition\s+into\s+permission",
            clause,
        ), f"{label}: rule must include concrete inversion examples"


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
    """aleph-skill stays under budget, maintains public hygiene, resolves links, and shims redirect cleanly."""
    ask = skills_dir / "aleph-skill"
    full = ask / "SKILL.md"
    compact = ask / "SKILL-compact.md"
    checklist = ask / "references" / "audit-checklist.md"
    assert full.is_file() and compact.is_file() and checklist.is_file()
    assert len(full.read_bytes()) <= 6144
    assert len(compact.read_bytes()) <= 2048
    for p in sorted(ask.rglob("*.md")):
        txt = p.read_text(encoding="utf-8")
        assert not re.search(r"/(?:home|Users|root)/[A-Za-z0-9._-]+/", txt), (
            f"Hardcoded machine path in {p.name}"
        )
        _assert_markdown_links_resolve(p, txt)
    for shim in ("skill", "audit"):
        stext = (skills_dir / shim / "SKILL.md").read_text(encoding="utf-8")
        assert len(stext.encode("utf-8")) <= 2048
        assert "interskill:aleph-skill" in stext
        assert "deprecated" in stext.lower()


def test_aleph_skill_markdown_links_and_anchors(skills_dir):
    """Every relative markdown link and #anchor under skills/aleph-skill resolves, with negative controls."""
    ask = skills_dir / "aleph-skill"
    discovered_anchored: set[str] = set()
    for p in sorted(ask.rglob("*.md")):
        for target in _assert_markdown_links_resolve(p):
            if "#" in target:
                discovered_anchored.add(target)

    expected_anchored = {
        "#planted-inversion-test-rule",
        "references/audit-checklist.md#instruction-writing",
        "../SKILL.md#planted-inversion-test-rule",
        "../../skill/references/testing-skills-with-subagents.md#1-replacement-action-in-rules",
    }
    assert expected_anchored <= discovered_anchored, (
        f"Anchored links were not all exercised: missing {expected_anchored - discovered_anchored}"
    )

    # Planted negative controls: broken path with #anchor and broken #anchor must FAIL.
    checklist = ask / "references" / "audit-checklist.md"
    checklist_txt = checklist.read_text(encoding="utf-8")
    broken_depth = checklist_txt.replace(
        "../../skill/references/testing-skills-with-subagents.md#1-replacement-action-in-rules",
        "../skill/references/testing-skills-with-subagents.md#1-replacement-action-in-rules",
    )
    assert broken_depth != checklist_txt
    with pytest.raises(AssertionError, match="Broken link"):
        _assert_markdown_links_resolve(checklist, broken_depth)

    broken_anchor = checklist_txt.replace(
        "#1-replacement-action-in-rules",
        "#nonexistent-heading-anchor",
    )
    assert broken_anchor != checklist_txt
    with pytest.raises(AssertionError, match="Broken anchor"):
        _assert_markdown_links_resolve(checklist, broken_anchor)

    full = ask / "SKILL.md"
    full_txt = full.read_text(encoding="utf-8")
    broken_local_anchor = full_txt.replace(
        "(#planted-inversion-test-rule)",
        "(#missing-local-heading)",
    )
    assert broken_local_anchor != full_txt
    with pytest.raises(AssertionError, match="Broken anchor"):
        _assert_markdown_links_resolve(full, broken_local_anchor)


def test_planted_inversion_rule_and_negative_controls(skills_dir):
    """Planted-Inversion Test Rule preserves meaning and polarity, verified via planted inversions."""
    ask = skills_dir / "aleph-skill"
    targets = [
        (ask / "SKILL.md", "SKILL.md", True),
        (ask / "SKILL-compact.md", "SKILL-compact.md", True),
        (ask / "references" / "audit-checklist.md", "audit-checklist.md", False),
    ]

    for path, label, require_examples in targets:
        text = path.read_text(encoding="utf-8")
        _assert_planted_inversion_rule(
            text, label=label, require_examples=require_examples
        )

        # Planted inversion 1: allowing keyword-only tests while keeping all keywords intact.
        mutated_allow_keywords = re.sub(
            r"(?:\*\*)?NEVER(?:\*\*)?\s+isolated\s+keyword\s+presence",
            "MAY use isolated keyword presence",
            text,
            count=1,
        )
        assert mutated_allow_keywords != text, f"{label}: keyword-permission mutation was a no-op"
        with pytest.raises(AssertionError):
            _assert_planted_inversion_rule(
                mutated_allow_keywords,
                label=label,
                require_examples=require_examples,
            )

        # Planted inversion 2: weakening mandatory clause assertion to optional.
        mutated_optional = re.sub(
            r"\bMUST\s+assert\s+the\b",
            "MAY optionally assert the",
            text,
            count=1,
        )
        assert mutated_optional != text, f"{label}: optional-clause mutation was a no-op"
        with pytest.raises(AssertionError):
            _assert_planted_inversion_rule(
                mutated_optional,
                label=label,
                require_examples=require_examples,
            )

        # Planted inversion 3: flipping control outcome from FAIL to PASS.
        mutated_pass = re.sub(
            r"causes\s+the\s+test\s+to\s+(?:\*\*)?FAIL(?:\*\*)?",
            "causes the test to PASS",
            text,
            count=1,
        )
        assert mutated_pass != text, f"{label}: FAIL->PASS mutation was a no-op"
        with pytest.raises(AssertionError):
            _assert_planted_inversion_rule(
                mutated_pass,
                label=label,
                require_examples=require_examples,
            )

        # Planted inversion 4: dropping the mandatory planted-inversion control.
        mutated_drop_control = re.sub(
            r"\binclude\s+at\s+least\s+one\b",
            "optionally skip",
            text,
            count=1,
            flags=re.IGNORECASE,
        )
        assert mutated_drop_control != text, f"{label}: drop-control mutation was a no-op"
        with pytest.raises(AssertionError):
            _assert_planted_inversion_rule(
                mutated_drop_control,
                label=label,
                require_examples=require_examples,
            )

        # Planted inversion 5: weakening guardrail scope away from safety/authority/fail-closed.
        mutated_scope = re.sub(
            r"safety,\s+authority,\s+or\s+fail-closed",
            "cosmetic formatting",
            text,
            count=1,
        )
        assert mutated_scope != text, f"{label}: scope mutation was a no-op"
        with pytest.raises(AssertionError):
            _assert_planted_inversion_rule(
                mutated_scope,
                label=label,
                require_examples=require_examples,
            )

        if require_examples:
            # Planted inversion 6: dropping a mandatory inversion example.
            mutated_drop_example = text.replace(
                "turning a prohibition into permission",
                "reordering headings",
                1,
            )
            assert mutated_drop_example != text, f"{label}: drop-example mutation was a no-op"
            with pytest.raises(AssertionError):
                _assert_planted_inversion_rule(
                    mutated_drop_example,
                    label=label,
                    require_examples=require_examples,
                )
