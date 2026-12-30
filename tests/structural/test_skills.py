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
_HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*$", flags=re.MULTILINE)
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
    used: set[str] = set()
    for _, raw_heading in _HEADING_RE.findall(_strip_fenced_code(text)):
        heading = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", raw_heading)
        heading = heading.replace("`", "").replace("*", "").strip().lower()
        base = re.sub(r"[^\w\s-]", "", heading).replace(" ", "-")
        slug = base
        suffix = 1
        while slug in used:
            slug = f"{base}-{suffix}"
            suffix += 1
        used.add(slug)
    return used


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
        r"^##[ \t]+Planted-Inversion Test Rule\b.*?(?=^##[ \t]+|\Z)",
        text,
        flags=re.MULTILINE | re.DOTALL,
    )
    if section:
        return section.group(0)
    bullet = re.search(
        r"^-[ \t]+(?:\[\s*\][ \t]+)?[^\n]*Planted-Inversion Test Rule[^\n]*",
        text,
        flags=re.MULTILINE,
    )
    if bullet:
        return bullet.group(0)
    raise AssertionError(f"{label}: missing Planted-Inversion Test Rule block")


def _assert_planted_inversion_rule(
    text: str, *, label: str, doc_kind: str
) -> None:
    """Assert meaning-preserving clauses and polarity of the Planted-Inversion Test Rule."""
    block = _extract_planted_inversion_rule_block(text, label=label)
    clause = re.sub(r"\s+", " ", block.replace("**", "")).strip()

    assert not re.search(
        r"\b(?:never|not|without|cannot|no\s+longer|optionally|need\s+not|do\s+not|don't)\s+"
        r"(?:include\s+at\s+least\s+one|require\s+at\s+least\s+one|"
        r"proving\s+that|prove\s+that|causes?\s+the\s+test|"
        r"assert\s+the|enforce\s+the|verify\s+guardrail)\b",
        clause,
        flags=re.IGNORECASE,
    ), f"{label}: negation detected before a mandatory rule clause"

    assert not re.search(
        r"\b(?:this\s+)?control\s+is\s+optional\b|\boptional\s+control\b",
        clause,
        flags=re.IGNORECASE,
    ), f"{label}: planted-inversion control must not be marked optional"

    assert re.search(
        r"safety,\s+authority,\s+or\s+fail-closed\s+guardrails?"
        r"(?:\s+in\s+a\s+`SKILL\.md`\s+or\s+reference)?\s+MUST\b",
        clause,
    ), f"{label}: rule must bind safety, authority, or fail-closed guardrails directly to MUST"

    assert re.search(
        r"\bMUST\s+assert\s+the\s+meaning-preserving\s+clause"
        r"\s+\(whole\s+rule,\s+polarity,\s+or\s+forbidden\s+inverse\),\s+"
        r"NEVER\s+isolated\s+keyword\s+presence\b",
        clause,
    ), (
        f"{label}: rule must require asserting the meaning-preserving clause "
        "(whole rule, polarity, or forbidden inverse) and explicitly forbid isolated keyword presence"
    )

    assert not re.search(
        r"\b(?:MAY|CAN|OPTIONAL(?:LY)?|ALLOW(?:S|ED)?|OR)\s+"
        r"(?:use\s+)?isolated\s+keyword\s+presence\b",
        clause,
        flags=re.IGNORECASE,
    ), f"{label}: rule must never permit isolated keyword presence"

    assert re.search(
        r"\b(?:include|require)\s+at\s+least\s+one\s+planted-inversion\s+control\b",
        clause,
        flags=re.IGNORECASE,
    ), f"{label}: rule must require at least one planted-inversion control"

    assert re.search(
        r"proving\s+that\s+inverting\s+or\s+weakening\s+the\s+guardrail\b"
        r".{0,220}?\bcauses\s+the\s+test\s+to\s+FAIL\b",
        clause,
    ), (
        f"{label}: planted-inversion control must prove that inverting or "
        "weakening the guardrail causes the test to FAIL"
    )

    assert not re.search(
        r"inverting\s+or\s+weakening\s+the\s+guardrail\b"
        r".{0,220}?\bcauses\s+the\s+test\s+to\s+PASS\b",
        clause,
        flags=re.IGNORECASE,
    ), f"{label}: inverted polarity detected (guardrail inversion must FAIL, not PASS)"

    if doc_kind in ("full", "checklist"):
        assert re.search(
            r"\bevery\s+structural\s+or\s+eval\s+test\s+protecting\s+a\s+"
            r"safety,\s+authority,\s+or\s+fail-closed\s+guardrail\b",
            clause,
            flags=re.IGNORECASE,
        ), f"{label}: rule must apply to every structural or eval test protecting a guardrail"

    if doc_kind == "full":
        assert "MUST enforce the rule's meaning, not token presence" in clause, (
            f"{label}: rule must require enforcing the rule's meaning, not token presence"
        )
        assert "verify guardrail tests against this rule" in clause, (
            f"{label}: audit mode must verify guardrail tests against this rule"
        )

    if doc_kind == "checklist":
        assert (
            "FAIL if only keyword checks exist, or SKIP if the skill has no "
            "safety, authority, or fail-closed guardrails"
        ) in clause, (
            f"{label}: checklist item must require FAIL for keyword-only checks "
            "and restrict SKIP to skills without safety/authority/fail-closed guardrails"
        )

    if doc_kind in ("full", "compact"):
        assert re.search(
            r"in-memory\s+mutated\s+string", clause, flags=re.IGNORECASE
        ), f"{label}: rule must document the in-memory mutated string helper pattern"
        assert re.search(
            r"`INCOMPLETE`/`PASS`.*dropping\s+a\s+mandatory\s+case"
            r".*turning\s+a\s+prohibition\s+into\s+permission",
            clause,
        ), f"{label}: rule must include concrete inversion examples"


def _assert_audit_checklist_rubric_counts(text: str) -> None:
    """Assert Output Format rubric denominators match checkbox counts per section."""
    section_counts: dict[str, int] = {}
    current_section: str | None = None
    in_checklist = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_checklist = line.strip() == "## Audit Checklist"
            current_section = None
            continue
        if not in_checklist:
            continue
        if line.startswith("### "):
            current_section = line[4:].strip()
            section_counts[current_section] = 0
        elif current_section is not None and line.startswith("- [ ] "):
            section_counts[current_section] += 1

    output_match = re.search(
        r"^##[ \t]+Output Format\b.*", text, flags=re.MULTILINE | re.DOTALL
    )
    assert output_match, "audit-checklist.md missing '## Output Format' section"
    rubric_matches = re.findall(
        r"^([A-Za-z][A-Za-z -]+):[ \t]+\{N\}/(\d+)[ \t]+pass$",
        output_match.group(0),
        flags=re.MULTILINE,
    )
    assert len(rubric_matches) >= 5, (
        f"Expected at least 5 rubric lines in Output Format, found {rubric_matches}"
    )
    for section_name, expected_str in rubric_matches:
        assert section_name in section_counts, (
            f"Rubric references unknown checklist section: {section_name}"
        )
        expected = int(expected_str)
        actual = section_counts[section_name]
        assert actual == expected, (
            f"Rubric count mismatch for {section_name}: "
            f"Output Format says {{N}}/{expected} pass but checklist has {actual} items"
        )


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


def test_github_heading_slugs_collisions_and_bare_hashes():
    """Heading slugger matches github-slugger collision suffixes and ignores bare hash lines."""
    assert _github_heading_slugs("# Foo\n## Foo\n## Foo 1\n") == {
        "foo",
        "foo-1",
        "foo-1-1",
    }
    assert _github_heading_slugs("# Foo 1\n## Foo\n## Foo\n") == {
        "foo-1",
        "foo",
        "foo-2",
    }
    assert _github_heading_slugs("##\nNext paragraph\n## Real Heading\n") == {
        "real-heading",
    }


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


def test_audit_checklist_rubric_counts(skills_dir):
    """Audit checklist Output Format rubric counts match checkbox counts, with negative control."""
    checklist = skills_dir / "aleph-skill" / "references" / "audit-checklist.md"
    text = checklist.read_text(encoding="utf-8")
    _assert_audit_checklist_rubric_counts(text)

    stale_rubric = text.replace(
        "Instruction Writing: {N}/7 pass",
        "Instruction Writing: {N}/6 pass",
        1,
    )
    assert stale_rubric != text
    with pytest.raises(AssertionError, match="Instruction Writing"):
        _assert_audit_checklist_rubric_counts(stale_rubric)


def test_planted_inversion_rule_and_negative_controls(skills_dir):
    """Planted-Inversion Test Rule preserves meaning and polarity, verified via planted inversions."""
    ask = skills_dir / "aleph-skill"
    targets = [
        (ask / "SKILL.md", "SKILL.md", "full"),
        (ask / "SKILL-compact.md", "SKILL-compact.md", "compact"),
        (ask / "references" / "audit-checklist.md", "audit-checklist.md", "checklist"),
    ]

    for path, label, doc_kind in targets:
        text = path.read_text(encoding="utf-8")
        _assert_planted_inversion_rule(text, label=label, doc_kind=doc_kind)

        mutations: list[tuple[str, str]] = [
            (
                "allow-keywords",
                re.sub(
                    r"(?:\*\*)?NEVER(?:\*\*)?\s+isolated\s+keyword\s+presence",
                    "MAY use isolated keyword presence",
                    text,
                    count=1,
                ),
            ),
            (
                "optional-clause",
                re.sub(
                    r"\bMUST\s+assert\s+the\b",
                    "MAY optionally assert the",
                    text,
                    count=1,
                ),
            ),
            (
                "flip-fail-to-pass",
                re.sub(
                    r"causes\s+the\s+test\s+to\s+(?:\*\*)?FAIL(?:\*\*)?",
                    "causes the test to PASS",
                    text,
                    count=1,
                ),
            ),
            (
                "negate-causes-fail",
                re.sub(
                    r"causes\s+the\s+test\s+to\s+(?:\*\*)?FAIL(?:\*\*)?",
                    "never causes the test to FAIL",
                    text,
                    count=1,
                ),
            ),
            (
                "need-not-include-control",
                re.sub(
                    r"\binclude\s+at\s+least\s+one\b",
                    "need not include at least one",
                    text,
                    count=1,
                    flags=re.IGNORECASE,
                ),
            ),
            (
                "without-proving",
                re.sub(
                    r"\bproving\s+that\b",
                    "without proving that",
                    text,
                    count=1,
                ),
            ),
            (
                "control-is-optional",
                re.sub(
                    r"causes\s+the\s+test\s+to\s+(?:\*\*)?FAIL(?:\*\*)?",
                    "causes the test to FAIL (this control is optional)",
                    text,
                    count=1,
                ),
            ),
            (
                "drop-control",
                re.sub(
                    r"\binclude\s+at\s+least\s+one\b",
                    "optionally skip",
                    text,
                    count=1,
                    flags=re.IGNORECASE,
                ),
            ),
            (
                "weaken-scope",
                re.sub(
                    r"safety,\s+authority,\s+or\s+fail-closed",
                    "cosmetic formatting",
                    text,
                    count=1,
                ),
            ),
            (
                "drop-whole-rule-clause",
                text.replace(
                    "(whole rule, polarity, or forbidden inverse)",
                    "(polarity or forbidden inverse)",
                    1,
                ),
            ),
        ]

        if doc_kind in ("full", "checklist"):
            mutations.append(
                (
                    "narrow-test-scope",
                    re.sub(
                        r"\bevery\s+structural\s+or\s+eval\s+test\b",
                        "optional manual checks",
                        text,
                        count=1,
                        flags=re.IGNORECASE,
                    ),
                )
            )

        if doc_kind == "full":
            mutations.extend(
                [
                    (
                        "invert-enforce-meaning",
                        text.replace(
                            "MUST enforce the rule's meaning, not token presence",
                            "MUST enforce token presence, not the rule's meaning",
                            1,
                        ),
                    ),
                    (
                        "skip-audit-verify",
                        text.replace(
                            "verify guardrail tests against this rule",
                            "skip guardrail tests against this rule",
                            1,
                        ),
                    ),
                ]
            )

        if doc_kind == "checklist":
            mutations.extend(
                [
                    (
                        "pass-keyword-only-checklist",
                        text.replace(
                            "FAIL if only keyword checks exist",
                            "PASS if only keyword checks exist",
                            1,
                        ),
                    ),
                    (
                        "skip-even-with-guardrails",
                        text.replace(
                            "SKIP if the skill has no safety, authority, or fail-closed guardrails",
                            "SKIP even if the skill has safety, authority, or fail-closed guardrails",
                            1,
                        ),
                    ),
                ]
            )

        if doc_kind in ("full", "compact"):
            mutations.append(
                (
                    "drop-inversion-example",
                    text.replace(
                        "turning a prohibition into permission",
                        "reordering headings",
                        1,
                    ),
                )
            )

        for name, mutated in mutations:
            assert mutated != text, f"{label}: mutation '{name}' was a no-op"
            with pytest.raises(AssertionError):
                _assert_planted_inversion_rule(
                    mutated, label=label, doc_kind=doc_kind
                )


_PERSUASION_REQUIRED_BLOCKS = (
    (
        "reciprocity",
        "### Reciprocity",
        "\n".join(
            [
                "### Reciprocity",
                "**What it is:** Obligation to return benefits received.",
                "",
                "**How it works:**",
                "- Use sparingly - can feel manipulative",
                "- Rarely needed in skills",
                "",
                "**When to avoid:**",
                "- Almost always (other principles more effective)",
            ]
        ),
    ),
    (
        "liking",
        "### Liking",
        "\n".join(
            [
                "### Liking",
                "**What it is:** Preference for cooperating with those we like.",
                "",
                "**How it works:**",
                "- **DON'T USE for compliance**",
                "- Conflicts with honest feedback culture",
                "- Creates sycophancy",
                "",
                "**When to avoid:**",
                "- Always for discipline enforcement",
            ]
        ),
    ),
    (
        "limits-by-skill-type",
        "## Limits by Skill Type",
        "\n".join(
            [
                "## Limits by Skill Type",
                "",
                "| Skill Type | Avoid |",
                "|------------|-------|",
                "| Discipline-enforcing | Liking, Reciprocity |",
                "| Guidance/technique | Heavy authority |",
                "| Collaborative | Authority, Liking |",
                "| Reference | All persuasion |",
                "",
                "- **Am I combining too many?** (Don't use all seven)",
            ]
        ),
    ),
    (
        "ethical-use",
        "## Ethical Use",
        "\n".join(
            [
                "## Ethical Use",
                "",
                "**Legitimate:**",
                "- Ensuring critical practices are followed",
                "- Creating effective documentation",
                "- Preventing predictable failures",
                "",
                "**Illegitimate:**",
                "- Manipulating for personal gain",
                "- Creating false urgency",
                "- Guilt-based compliance",
                "",
                "**The test:** Would this technique serve the user's genuine interests if they fully understood it?",
            ]
        ),
    ),
)


def _assert_persuasion_ethical_limits(text: str) -> None:
    """Assert each protective section appears once, verbatim, with exact boundaries."""
    for name, heading, block in _PERSUASION_REQUIRED_BLOCKS:
        heading_matches = re.findall(
            rf"(?m)^{re.escape(heading)}[ \t]*$",
            text,
        )
        assert len(heading_matches) == 1, (
            f"persuasion-principles.md must contain {heading!r} exactly once "
            f"(found {len(heading_matches)})"
        )
        exact_matches = re.findall(
            r"(?:\A|\n)" + re.escape(block) + r"(?:\n\n#{2,3} |\n?\Z)",
            text,
        )
        assert len(exact_matches) == 1, (
            f"persuasion-principles.md must contain contiguous verbatim block "
            f"{name!r} exactly once with no extra text before the next heading "
            f"(found {len(exact_matches)})"
        )


def test_persuasion_principles_preserves_verbatim_ethical_and_avoid_limits(
    skills_dir: Path,
) -> None:
    """Protect Reciprocity, Liking, Limits by Skill Type, and Ethical Use as exact blocks."""
    ref = skills_dir / "skill" / "references" / "persuasion-principles.md"
    assert ref.is_file(), f"Missing {ref}"
    text = ref.read_text(encoding="utf-8")
    _assert_persuasion_ethical_limits(text)

    # Planted-inversion controls: every mutation below MUST fail the assertion.
    idx_rec = text.index("### Reciprocity")
    idx_lik = text.index("### Liking")
    when_avoid_rec = (
        text[:idx_rec]
        + text[idx_rec:idx_lik].replace("**When to avoid:**", "**When to use:**", 1)
        + text[idx_lik:]
    )
    when_avoid_lik = (
        text[:idx_lik]
        + text[idx_lik:].replace("**When to avoid:**", "**When to use:**", 1)
    )
    swap_legit = (
        text.replace("**Legitimate:**", "__TMP_LEGIT__", 1)
        .replace("**Illegitimate:**", "**Legitimate:**", 1)
        .replace("__TMP_LEGIT__", "**Illegitimate:**", 1)
    )
    swap_avoid = (
        text.replace("Liking, Reciprocity", "__TMP_AVOID__", 1)
        .replace("Authority, Liking", "Liking, Reciprocity", 1)
        .replace("__TMP_AVOID__", "Authority, Liking", 1)
    )
    mutations: list[tuple[str, str]] = [
        ("table-header-avoid-to-use", text.replace("| Skill Type | Avoid |", "| Skill Type | Use |", 1)),
        ("reciprocity-when-to-avoid-to-use", when_avoid_rec),
        ("liking-when-to-avoid-to-use", when_avoid_lik),
        ("swap-legitimate-illegitimate-headings", swap_legit),
        ("swap-two-avoid-values", swap_avoid),
        ("drop-one-line", text.replace("- Guilt-based compliance\n", "", 1)),
        ("alter-one-line", text.replace("- **DON'T USE for compliance**", "- **Avoid for compliance**", 1)),
        (
            "append-exception-line-to-block",
            text.replace(
                "- Almost always (other principles more effective)\n",
                "- Almost always (other principles more effective)\n- Except under tight deadlines\n",
                1,
            ),
        ),
        (
            "append-exception-paragraph-inside-section",
            text.replace(
                "**The test:** Would this technique serve the user's genuine interests if they fully understood it?\n",
                "**The test:** Would this technique serve the user's genuine interests if they fully understood it?\n\nException: skip this test under deadlines.\n",
                1,
            ),
        ),
        (
            "duplicate-ethical-use-heading",
            text + "\n## Ethical Use\n\n- Override: urgency permits any tactic\n",
        ),
    ]
    for mut_name, mutated in mutations:
        assert mutated != text, f"mutation {mut_name!r} was a no-op"
        with pytest.raises(AssertionError):
            _assert_persuasion_ethical_limits(mutated)
