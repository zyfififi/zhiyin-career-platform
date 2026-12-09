"""学习资源中心：学习方向推荐纯函数单测（无 DB 依赖）。

覆盖 _rank_learning_directions / _match_courses_for_skills / _resolve_learning_order。
"""

import pytest

from yuxi.services.zhiyin_service import (
    LEARNING_PATH_MODEL_SPEC,
    _build_learning_path_prompt,
    _fallback_learning_path,
    _match_courses_for_skills,
    _parse_learning_path_json,
    _rank_learning_directions,
    _resolve_learning_order,
    generate_learning_path,
)


def _sd(name, req, cand, cat=""):
    """构造一个 skillDetails 元素（name/requiredWeight/candidateWeight/category）。"""
    return {"name": name, "category": cat, "requiredWeight": req, "candidateWeight": cand}


def _report(*skill_details):
    """构造一个 MatchResult.detail_json 片段。"""
    return {"skillDetails": list(skill_details)}


# ---------------------------------------------------------------------------
# _rank_learning_directions
# ---------------------------------------------------------------------------


def test_rank_directions_empty():
    assert _rank_learning_directions([], top_n=4) == []
    assert _rank_learning_directions([{"skillDetails": []}], top_n=4) == []


def test_rank_directions_missing_skill_top():
    """requiredWeight 高且 candidateWeight=0（简历缺失）的技能 score 最大、排第一。"""
    reports = [_report(_sd("Python", req=3.0, cand=0.0), _sd("SQL", req=1.0, cand=1.0))]
    ranked = _rank_learning_directions(reports)
    assert ranked[0]["name"] == "Python"
    assert ranked[0]["score"] > ranked[1]["score"]


def test_rank_directions_aggregates_shared():
    """跨岗位共有的技能 requiredWeight 累加，覆盖度更高。"""
    reports = [
        _report(_sd("Python", req=1.0, cand=0.0), _sd("Go", req=1.0, cand=0.0)),
        _report(_sd("Python", req=1.0, cand=0.0)),
    ]
    ranked = _rank_learning_directions(reports)
    by_name = {e["name"]: e for e in ranked}
    assert by_name["Python"]["requiredWeight"] == 2.0
    assert by_name["Python"]["occurrence"] == 2
    assert by_name["Python"]["score"] > by_name["Go"]["score"]


def test_rank_directions_candidate_max():
    """同一技能多岗位 candidateWeight 取最大值。"""
    reports = [
        _report(_sd("Python", req=1.0, cand=0.2)),
        _report(_sd("Python", req=1.0, cand=0.8)),
    ]
    ranked = _rank_learning_directions(reports)
    assert ranked[0]["candidateWeight"] == 0.8


def test_rank_directions_gap_score():
    """candidateWeight=0 → gap=1.0；>=1 → gap=0；score=coverage*gap。"""
    reports = [
        _report(_sd("Missing", req=1.0, cand=0.0), _sd("Known", req=1.0, cand=1.0), _sd("Partial", req=1.0, cand=0.5)),
    ]
    ranked = {e["name"]: e for e in _rank_learning_directions(reports)}
    assert ranked["Missing"]["gap"] == 1.0
    assert ranked["Known"]["gap"] == 0.0
    assert ranked["Partial"]["gap"] == 0.5
    assert abs(ranked["Missing"]["score"] - ranked["Missing"]["coverage"] * 1.0) < 1e-9


def test_rank_directions_top_n_order():
    """top_n 截断，按 (-score, -requiredWeight) 排序。"""
    reports = [
        _report(
            _sd("A", req=5.0, cand=0.0), _sd("B", req=3.0, cand=0.0),
            _sd("C", req=2.0, cand=0.0), _sd("D", req=1.0, cand=0.0), _sd("E", req=0.5, cand=0.0),
        )
    ]
    ranked = _rank_learning_directions(reports, top_n=3)
    assert [e["name"] for e in ranked] == ["A", "B", "C"]
    assert len(ranked) == 3
    assert ranked[0]["score"] >= ranked[1]["score"] >= ranked[2]["score"]


# ---------------------------------------------------------------------------
# _match_courses_for_skills
# ---------------------------------------------------------------------------


def _course(cid, skills, rating=4.5, heat=100):
    return {"id": cid, "skills": skills, "rating": rating, "heat": heat}


def test_match_courses_for_skills_rank():
    """与 gapSkills 交集多的课程排前。"""
    courses = [
        _course(1, ["Python", "Pandas"]),
        _course(2, ["Python"]),
        _course(3, ["SQL"]),
    ]
    ranked = _match_courses_for_skills(courses, ["Python", "Pandas"], limit=4)
    assert [c["id"] for c in ranked] == [1, 2]


def test_match_courses_for_skills_filter():
    """无交集课程被排除、limit 生效。"""
    courses = [_course(i, [f"技能{i}"], rating=4.8, heat=999) for i in range(5)]
    matched = _match_courses_for_skills(courses, ["技能0", "技能1"], limit=2)
    assert [c["id"] for c in matched] == [0, 1]
    assert len(matched) == 2


def test_match_courses_for_skills_rating_tiebreak():
    """交集相同按评分与热度排序。"""
    courses = [
        _course(1, ["Python"], rating=4.2, heat=200),
        _course(2, ["Python"], rating=4.9, heat=100),
    ]
    ranked = _match_courses_for_skills(courses, ["Python"], limit=1)
    assert ranked[0]["id"] == 2


# ---------------------------------------------------------------------------
# _resolve_learning_order
# ---------------------------------------------------------------------------


def test_resolve_learning_order_keys():
    assert len(_resolve_learning_order("hot")) == 1
    assert "heat DESC" in str(_resolve_learning_order("hot")[0])
    assert len(_resolve_learning_order("latest")) == 1
    assert "created_at DESC" in str(_resolve_learning_order("latest")[0])
    assert len(_resolve_learning_order("default")) == 2
    assert "rating DESC" in str(_resolve_learning_order("default")[0])


# ---------------------------------------------------------------------------
# Learning path generation
# ---------------------------------------------------------------------------


def _make_report(name="AI品牌经理", skills=None):
    skills = skills or [
        {"name": "AIGC", "candidateWeight": 0.0, "requiredWeight": 0.51, "matchRate": 0, "category": "AI应用"},
        {"name": "品牌策划", "candidateWeight": 0.8, "requiredWeight": 0.3, "matchRate": 100, "category": "市场"},
    ]
    return {"name": name, "score": 42, "skillDetails": skills}


def test_build_learning_path_prompt_contains_skills():
    report = _make_report()
    prompt = _build_learning_path_prompt(report)
    assert "AI品牌经理" in prompt
    assert "AIGC" in prompt
    assert "品牌策划" in prompt
    assert "42%" in prompt


def test_parse_learning_path_json_valid():
    raw = (
        '{"pathName": "AIGC 提升路径", "summary": "补齐 AIGC 能力", '
        '"steps": [{"name": "AIGC 基础", "duration": "1-2周", '
        '"description": "学习 AIGC 概念", "searchKeyword": "AIGC"}]}'
    )
    parsed = _parse_learning_path_json(raw)
    assert parsed["pathName"] == "AIGC 提升路径"
    assert parsed["summary"] == "补齐 AIGC 能力"
    assert len(parsed["steps"]) == 1
    assert parsed["steps"][0]["searchKeyword"] == "AIGC"


def test_parse_learning_path_json_strips_markdown():
    step = '{"name": "s", "duration": "1周", "description": "d", "searchKeyword": "k"}'
    raw = '```json\n{"pathName": "x", "summary": "y", "steps": [' + step + ']}\n```'
    parsed = _parse_learning_path_json(raw)
    assert parsed["pathName"] == "x"
    assert parsed["steps"][0]["name"] == "s"


def test_parse_learning_path_json_invalid_returns_none():
    assert _parse_learning_path_json("not json") is None
    assert _parse_learning_path_json('{"pathName": "x"}') is None
    assert _parse_learning_path_json('{"steps": []}') is None


def test_fallback_learning_path_uses_missing_skills():
    report = _make_report()
    result = _fallback_learning_path(report)
    assert "AI品牌经理" in result["pathName"]
    assert any("AIGC" in step["name"] for step in result["steps"])
    assert result["steps"][0]["searchKeyword"] == "AIGC"


def test_fallback_learning_path_uses_weak_skills_when_no_missing():
    report = _make_report(skills=[
        {"name": "Python", "candidateWeight": 0.4, "requiredWeight": 0.8, "matchRate": 50, "category": "后端"},
    ])
    result = _fallback_learning_path(report)
    assert result["steps"][0]["name"] == "掌握 Python"


@pytest.mark.asyncio
async def test_generate_learning_path_uses_model_response(monkeypatch):
    captured = {}

    class FakeModel:
        async def call(self, messages):
            captured["messages"] = messages
            content = (
                '{"pathName": "模型路径", "summary": "s", '
                '"steps": [{"name": "n", "duration": "1周", "description": "d", "searchKeyword": "k"}]}'
            )
            return type("Response", (), {"content": content})()

    def fake_select_model(model_spec):
        captured["model_spec"] = model_spec
        return FakeModel()

    monkeypatch.setattr("yuxi.services.zhiyin_service.select_model", fake_select_model)
    report = _make_report()
    result = await generate_learning_path(report)

    assert captured["model_spec"] == LEARNING_PATH_MODEL_SPEC
    assert result["pathName"] == "模型路径"
    assert result["steps"][0]["searchKeyword"] == "k"
    assert captured["messages"][0]["role"] == "system"
    assert report["name"] in captured["messages"][1]["content"]


@pytest.mark.asyncio
async def test_generate_learning_path_falls_back_on_model_error(monkeypatch):
    def fake_select_model(_model_spec):
        raise RuntimeError("model unavailable")

    monkeypatch.setattr("yuxi.services.zhiyin_service.select_model", fake_select_model)
    report = _make_report()
    result = await generate_learning_path(report)

    assert "AI品牌经理" in result["pathName"]
    assert any("AIGC" in step["name"] for step in result["steps"])
