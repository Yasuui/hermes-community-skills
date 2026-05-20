#!/usr/bin/env python3
"""Patch trading-pulse SKILL.md to add new reference/template/script links."""
import pathlib

skill_dir = pathlib.Path(__file__).resolve().parent.parent
md_path = skill_dir / "SKILL.md"

new_entries = """| [`references/keychain-session-log.md`](references/keychain-session-log.md) | Keychain session log: status, build fixes, sandbox results |
| [`references/trading-profile-schema.json`](references/trading-profile-schema.json) | JSON Schema for trading sub-profile config |
| [`references/activation-checklist.md`](references/activation-checklist.md) | Full activation steps from keychain to live trading |
| [`references/sandbox-benchmark.md`](references/sandbox-benchmark.md) | First sandbox trade results and 19-action verification |
| [`templates/trading-profile-python.py`](templates/trading-profile-python.py) | Reusable Python template for trading sub-profiles |
| [`scripts/verify-trading-pipeline.sh`](scripts/verify-trading-pipeline.sh) | Full keychain→SDK→sandbox verification script |"""

old = "| [`references/tools-schema.md`](references/tools-schema.md) | Full tool JSON schema |"
replace_with = f"| [`references/tools-schema.md`](references/tools-schema.md) | Full tool JSON schema |\n{new_entries}"

text = md_path.read_text()
if old in text:
    text = text.replace(old, replace_with)
    # Also add kanban-orchestrator to related_skills
    text = text.replace("related_skills: []", "related_skills: [\"kanban-orchestrator\", \"delegation-toolchain\"]")
    md_path.write_text(text)
    print("✅ SKILL.md patched successfully")
else:
    print("⚠️  Old string not found — SKILL.md may already be patched")