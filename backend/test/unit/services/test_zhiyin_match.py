"""人岗匹配权重算法单元测试。"""

from yuxi.services.zhiyin_service import (
    _compute_match,
    _contains_skill,
    _degree_level,
    _normalize,
    _parse_experience_years,
    _resume_skill_weight,
    _score_label,
)


def _record(
    skills=None,
    education=None,
    work_experience=None,
    projects=None,
    certifications=None,
    self_evaluation="",
):
    return {
        "skills": skills or [],
        "education": education or [],
        "workExperience": work_experience or [],
        "projects": projects or [],
        "certifications": certifications or [],
        "selfEvaluation": self_evaluation,
    }


def _job(**overrides):
    job = {
        "id": 1,
        "name": "测试岗位",
        "company": "测试公司",
        "area": "北京",
        "salary": "20-40K",
        "education": "",
        "experience": "",
    }
    job.update(overrides)
    return job


def _skill(name, weight, category="", aliases=None):
    return {
        "name": name,
        "weight": weight,
        "category": category,
        "aliases": aliases or [],
    }


def test_normalize_lowercases_and_strips():
    assert _normalize("  Python  ") == "python"
    assert _normalize("") == ""
    assert _normalize(None) == ""


def test_degree_level_hierarchy():
    assert _degree_level("博士") == 4
    assert _degree_level("硕士") == 3
    assert _degree_level("本科") == 2
    assert _degree_level("大专") == 1
    assert _degree_level("") == 0


def test_parse_experience_years_takes_lower_bound():
    assert _parse_experience_years("3-5年") == 3
    assert _parse_experience_years("10年") == 10
    assert _parse_experience_years(None) is None
    assert _parse_experience_years("") is None


def test_score_label_ranges():
    assert _score_label(90) == "非常匹配"
    assert _score_label(80) == "比较匹配"
    assert _score_label(60) == "良好匹配"
    assert _score_label(40) == "一般匹配"


def test_short_skill_uses_ascii_boundaries():
    assert _contains_skill("熟悉 Go语言与微服务", ["Go"])
    assert not _contains_skill("负责 Google Cloud 平台", ["Go"])
    assert _contains_skill("熟悉 SQL 查询优化", ["SQL"])
    assert not _contains_skill("负责 MySQL 运维", ["SQL"])
    assert _contains_skill("使用 C++ 开发服务", ["C++"])
    assert not _contains_skill("使用 VC++Tool 构建", ["C++"])


def test_resume_skill_weight_accumulates_each_evidence_source_once():
    record = _record(
        skills=["Python"],
        work_experience=[{"points": ["使用 Python 开发服务", "维护 Python 任务"]}],
        projects=[{"description": "Python 数据处理平台"}],
        self_evaluation="具备 Python 工程能力",
    )

    assert _resume_skill_weight(record, _skill("Python", 0.8)) == 1.0


def test_resume_skill_weight_supports_aliases():
    record = _record(skills=["Py"])
    assert _resume_skill_weight(record, _skill("Python", 0.42, aliases=["Py"])) == 0.4


def test_close_skill_weights_produce_high_match_rate():
    report = _compute_match(
        _record(skills=["Python"]),
        _job(),
        [_skill("Python", 0.42, "编程语言")],
    )

    detail = report["skillDetails"][0]
    assert detail == {
        "name": "Python",
        "category": "编程语言",
        "candidateWeight": 0.4,
        "requiredWeight": 0.42,
        "matchRate": 95,
    }
    assert report["subScores"][0]["value"] == 95
    assert report["score"] == 88


def test_candidate_weight_above_requirement_gets_full_score():
    report = _compute_match(
        _record(skills=["Python"]),
        _job(),
        [_skill("Python", 0.2)],
    )

    assert report["skillDetails"][0]["matchRate"] == 100
    assert report["subScores"][0]["value"] == 100


def test_missing_high_weight_skill_reduces_weighted_score_more():
    report = _compute_match(
        _record(skills=["Docker"]),
        _job(),
        [
            _skill("Python", 0.8),
            _skill("Docker", 0.2),
        ],
    )

    assert report["subScores"][0]["value"] == 20
    assert report["matchedSkills"] == ["Docker"]
    assert report["missingSkills"] == ["Python"]


def test_total_score_uses_70_15_15_weights():
    report = _compute_match(
        _record(
            skills=["Python"],
            education=[{"degree": "本科"}],
            work_experience=[{"period": "2020.01 - 至今", "points": ["使用 Python 开发服务"]}],
        ),
        _job(education="本科", experience="3-5年"),
        [_skill("Python", 0.8)],
    )

    assert report["subScores"][0]["value"] == 88
    assert report["subScores"][1]["value"] == 90
    assert report["subScores"][2]["value"] == 100
    assert report["score"] == round(0.7 * 88 + 0.15 * 90 + 0.15 * 100)


def test_education_requirement_scoring():
    skills = [_skill("Python", 0.4)]
    record = _record(skills=["Python"], education=[{"degree": "本科"}])

    assert _compute_match(record, _job(education="本科"), skills)["subScores"][2]["value"] == 100
    assert _compute_match(record, _job(education="硕士"), skills)["subScores"][2]["value"] == 70
    assert (
        _compute_match(
            _record(skills=["Python"], education=[{"degree": "大专"}]),
            _job(education="硕士"),
            skills,
        )["subScores"][2]["value"]
        == 40
    )
    assert _compute_match(record, _job(), skills)["subScores"][2]["value"] == 70


def test_experience_year_scoring():
    record = _record(
        skills=["Python"],
        work_experience=[{"period": "2020.01 - 至今", "points": []}],
    )
    skills = [_skill("Python", 0.4)]

    assert _compute_match(record, _job(experience="3-5年"), skills)["subScores"][1]["value"] == 90
    assert _compute_match(record, _job(), skills)["subScores"][1]["value"] == 70


def test_radar_aggregates_real_weights_by_category():
    report = _compute_match(
        _record(skills=["Python"]),
        _job(),
        [
            _skill("Python", 0.4, "后端开发"),
            _skill("Docker", 0.6, "后端开发"),
        ],
    )

    assert report["radarDims"] == ["后端开发"]
    assert report["radarCandi"] == [20]
    assert report["radarReq"] == [50]


def test_radar_uses_skill_names_when_categories_are_missing():
    report = _compute_match(
        _record(skills=["Python"]),
        _job(),
        [_skill("Python", 0.42), _skill("Docker", 0.3)],
    )

    assert report["radarDims"] == ["Python", "Docker"]
    assert report["radarCandi"] == [40, 0]
    assert report["radarReq"] == [42, 30]


def test_radar_keeps_uncategorized_skills_separate_from_categories():
    report = _compute_match(
        _record(skills=["Python", "Docker"]),
        _job(),
        [
            _skill("Python", 0.4, "后端开发"),
            _skill("FastAPI", 0.6, "后端开发"),
            _skill("Docker", 0.3),
        ],
    )

    assert report["radarDims"] == ["后端开发", "Docker"]
    assert report["radarCandi"] == [20, 40]
    assert report["radarReq"] == [50, 30]
