from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[3] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from normalize_jobs import (
    _build_skill_matcher,
    _cluster_position_key,
    _cluster_position_name,
    _frequency_factor,
)


def test_frequency_factor_uses_documented_bands():
    assert _frequency_factor(1) == 0.70
    assert _frequency_factor(2) == 0.85
    assert _frequency_factor(3) == 0.85
    assert _frequency_factor(4) == 1.0


def test_short_english_skill_patterns_do_not_match_larger_words():
    _, patterns = _build_skill_matcher(
        [
            {"db_id": 1, "name": "Go", "aliases": []},
            {"db_id": 2, "name": "SQL", "aliases": []},
        ]
    )
    pattern_by_name = {name: pattern for pattern, _, name in patterns}

    assert pattern_by_name["Go"].search("Go language service")
    assert not pattern_by_name["Go"].search("Google Cloud")
    assert pattern_by_name["SQL"].search("Use SQL for reporting")
    assert not pattern_by_name["SQL"].search("MySQL administration")


def test_cluster_business_id_is_stable():
    assert _cluster_position_key(0) == "skill-cluster-0"
    assert _cluster_position_key(37) == "skill-cluster-37"


def test_cluster_name_uses_top_weighted_skill_names():
    import numpy as np

    name = _cluster_position_name(
        np.array([0.1, 0.7, 0.4], dtype=np.float32),
        [10, 11, 12],
        {10: "Python", 11: "FastAPI", 12: "Docker"},
    )

    assert name == "FastAPI + Docker + Python"