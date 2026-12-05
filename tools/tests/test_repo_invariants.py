"""Deterministic guardrails for agent configuration and load-bearing fork invariants."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
IMG_SRC_RE = re.compile(r'<img\b[^>]*\bsrc="([^"]+)"')
AGENT_REF_RE = re.compile(r"`(\.agents/[A-Za-z0-9_./-]+)`")


def _parse_frontmatter(skill_md: Path) -> tuple[dict, str]:
    text = skill_md.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{skill_md} must start with YAML frontmatter"
    _, fm_text, body = text.split("---\n", 2)
    data = yaml.safe_load(fm_text)
    assert isinstance(data, dict), f"{skill_md} frontmatter must be a mapping"
    return data, body


def test_agents_md_exists_within_line_budget_and_not_shadowed():
    agents_md = ROOT / "AGENTS.md"
    assert agents_md.is_file()
    lines = agents_md.read_text(encoding="utf-8").splitlines()
    assert len(lines) <= 150, f"AGENTS.md has {len(lines)} lines; keep it <= 150"
    assert not (ROOT / "CLAUDE.md").exists(), "CLAUDE.md would shadow AGENTS.md"


def test_agents_md_local_references_exist():
    text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    refs = sorted(set(AGENT_REF_RE.findall(text)))
    assert refs, "AGENTS.md should link to on-demand .agents/ references and skills"
    for rel in refs:
        target = ROOT / rel.rstrip("/")
        assert target.exists(), f"AGENTS.md references missing path: {rel}"


def test_agent_skills_follow_open_spec():
    skills_dir = ROOT / ".agents" / "skills"
    assert skills_dir.is_dir()
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    names = {p.name for p in skill_dirs}
    assert "never-forget" in names

    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        assert skill_md.is_file(), f"Missing SKILL.md in {skill_dir}"
        lines = skill_md.read_text(encoding="utf-8").splitlines()
        assert len(lines) <= 500, f"{skill_md} exceeds 500-line skill budget"

        fm, body = _parse_frontmatter(skill_md)
        name = fm.get("name")
        desc = fm.get("description")
        assert name == skill_dir.name, f"{skill_md} name must match directory name"
        assert isinstance(name, str) and 1 <= len(name) <= 64
        assert SKILL_NAME_RE.match(name), f"Invalid skill name: {name}"
        assert isinstance(desc, str) and 1 <= len(desc.strip()) <= 1024
        assert body.strip(), f"{skill_md} body must not be empty"


def test_agent_role_specs_exist_and_have_required_sections():
    agents_dir = ROOT / ".agents" / "agents"
    expected = ("researcher.md", "implementer.md", "verifier.md", "memory-steward.md")
    for filename in expected:
        path = agents_dir / filename
        assert path.is_file(), f"Missing role spec: {path}"
        content = path.read_text(encoding="utf-8")
        for heading in ("## Purpose", "## Constraints", "## Required Output Format"):
            assert heading in content, f"{path} missing {heading}"


def test_sentence_join_registered_length_property():
    scss = (ROOT / "src" / "scss" / "responsive" / "style.scss").read_text(
        encoding="utf-8"
    )
    assert "@property --sentence-join-size" in scss
    assert 'syntax: "<length>"' in scss


def test_pitch_styles_keep_legacy_and_ajt_classes():
    scss = (ROOT / "src" / "scss" / "base" / "common.scss").read_text(encoding="utf-8")
    for selector in (".pitchoverline", ".downstep", ".high", ".high_drop"):
        assert selector in scss, f"Missing pitch selector {selector} in common.scss"


def test_custom_back_button_icons_synced_and_kotu_absent():
    buttons_html = (
        ROOT / "overrides" / "jp-mining-note" / "partials" / "custom_back_buttons.html"
    ).read_text(encoding="utf-8")
    note_files = (ROOT / "tools" / "note_files.py").read_text(encoding="utf-8")

    assert "kotu" not in buttons_html.lower(), "KOTU was intentionally removed"
    icons = IMG_SRC_RE.findall(buttons_html)
    assert icons, "Expected lookup button icons in custom_back_buttons.html"
    for icon in icons:
        assert (ROOT / "media" / icon).is_file(), f"Missing media/{icon}"
        assert f'"{icon}"' in note_files, f"{icon} missing from tools/note_files.py"


def test_ankiconnect_xhr_omits_content_type_and_probe_is_scoped():
    ac_dir = ROOT / "src" / "modules" / "anki-connect-actions"
    for js_file in sorted(ac_dir.glob("*.js")):
        text = js_file.read_text(encoding="utf-8")
        assert (
            "content-type" not in text.lower()
        ), f"{js_file} must not set Content-Type (breaks Anki webview CORS preflight)"

    for module_name in ("customize-open-fields", "check-duplicate-key"):
        js_path = ROOT / "src" / "modules" / module_name / "main.js"
        text = js_path.read_text(encoding="utf-8")
        assert (
            "jpmnAnkiConnectReady" not in text
        ), f"{module_name} must stay behind raw enable-ankiconnect-features"
