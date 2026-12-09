import pytest


@pytest.mark.unit
def test_process_resume_data_preserves_all_smartresume_categories():
    from yuxi.knowledge.resume.data_processor import DataProcessor

    processor = DataProcessor.__new__(DataProcessor)
    raw_data = {
        "basicInfo": {"name": "Alice", "phoneNumber": "13800138000"},
        "education": [
            {
                "school": "Example University",
                "major": "Computer Science",
                "degreeLevel": "Bachelor",
                "period": {"startDate": "2016", "endDate": "2020"},
            }
        ],
        "projects": [{"name": "Resume Platform", "role": "Developer"}],
        "selfEvaluation": "Careful and collaborative.",
        "skills": ["Python", "Vue"],
        "certifications": [{"name": "PMP", "issuer": "PMI"}],
        "languages": [{"name": "English", "proficiency": "Professional"}],
    }

    result = processor.process_resume_data(
        raw_data,
        ["Alice 13800138000 Example University Computer Science"],
    )

    assert result["basicInfo"]["name"] == "Alice"
    assert result["education"][0]["school"] == "Example University"
    assert result["projects"] == raw_data["projects"]
    assert result["selfEvaluation"] == raw_data["selfEvaluation"]
    assert result["skills"] == raw_data["skills"]
    assert result["certifications"] == raw_data["certifications"]
    assert result["languages"] == raw_data["languages"]