"""Unit tests for the regex gate (stage 1). No model or LLM is needed."""
import json
from pathlib import Path

import pytest

from core.regex_gate import run_gate

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize(
    "log_line, technique",
    [
        ("powershell -enc ABC123==", "T1059.001"),
        ("mimikatz sekurlsa::logonpasswords", "T1003.001"),
        ("vssadmin delete shadows /all /quiet", "T1490"),
    ],
)
def test_known_attacks_are_flagged(log_line, technique):
    assert technique in {hit["technique"] for hit in run_gate(log_line)}


def test_normal_login_is_not_flagged():
    assert run_gate("User logged in successfully from 192.168.1.1") == []


def test_no_false_alarms_on_real_hdfs_logs():
    """Regression test: two broad rules once flagged 608 of these lines."""
    text = (ROOT / "data" / "hdfs_2k.log").read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if line.strip()]
    assert len(lines) == 2000
    assert [line for line in lines if run_gate(line)] == []


def test_every_rule_is_complete():
    rules = json.loads((ROOT / "rules" / "patterns.json").read_text(encoding="utf-8"))
    required = {"id", "pattern", "technique", "technique_name", "tactic", "confidence"}
    assert len(rules) == 50
    assert len({rule["id"] for rule in rules}) == len(rules)
    assert all(required <= rule.keys() for rule in rules)
