"""从简历纯文本（rawText）兜底提取结构化字段。

LLM 调用失败时（model_spec 不可用、网络问题、ascii编码错误等），analyzer 的
structure_output 会是空 dict，最终 result 只有 rawText。本模块用规则/正则把
rawText 切成前端能展示的基本结构，避免详情页空白。
"""
from __future__ import annotations

import re
from typing import Any


_EMAIL = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_PHONE = re.compile(r"(?:\+?\d{1,3}[- ]?)?(?:1[3-9]\d{9}|\d{3,4}-\d{3,4}-\d{3,4})")
_QQ = re.compile(r"\bQQ[：: ]*([1-9]\d{4,10})\b", re.IGNORECASE)
_WECHAT = re.compile(r"微信[：: ]*([A-Za-z0-9_-]{4,30})")
_GENDER = re.compile(r"\b(男|女)\b")
_AGE = re.compile(r"\b(?:年龄|岁数)[：: ]*(\d{1,2})\s*(?:岁|years?)?", re.IGNORECASE)
_AGE_NUM = re.compile(r"\b(\d{1,2})\s*岁\b")
_DEGREE = re.compile(r"(博士|硕士|研究生|本科|大专|高中|中专)")
_PERIOD = re.compile(r"(\d{4}[.\-/年]\d{1,2}(?:[.\-/月]\d{1,2})?(?:日)?)\s*[-–—~至到]+\s*(\d{4}[.\-/年]\d{1,2}(?:[.\-/月]\d{1,2})?(?:日)?|今|至今|present|now|Present|Now)", re.IGNORECASE)
_SECTION_HEADERS = {
    "教育背景": ["教育背景", "教育经历", "教育", "学历", "Academic"],
    "工作经历": ["工作经历", "工作经验", "工作", "实习经历", "实习经验", "实习", "Work"],
    "项目经验": ["项目经验", "项目经历", "项目", "Project"],
    "技能":      ["专业技能", "技能", "技术栈", "Skills", "技能证书"],
    "自我评价":   ["自我评价", "个人评价", "自我介绍", "Summary", "About"],
}


def _first(pat: re.Pattern, text: str, group: int = 0) -> str:
    m = pat.search(text)
    return m.group(group).strip() if m else ""


def _split_sections(text: str) -> dict[str, str]:
    """把简历文本按常见小标题切段：教育背景/工作经历/项目经验/技能/自我评价。"""
    sections: dict[str, str] = {key: "" for key in _SECTION_HEADERS}
    lines = text.splitlines()
    current_key = "其他"
    buf: dict[str, list[str]] = {key: [] for key in _SECTION_HEADERS}
    other: list[str] = []

    def match_header(line: str) -> str | None:
        line = line.strip()
        if not line:
            return None
        for canonical, aliases in _SECTION_HEADERS.items():
            if any(line == a or line.startswith(a) for a in aliases):
                return canonical
        return None

    for line in lines:
        canonical = match_header(line)
        if canonical:
            current_key = canonical
            continue
        if current_key == "其他":
            other.append(line)
        else:
            buf[current_key].append(line)

    for k, v in buf.items():
        sections[k] = "\n".join(v).strip()
    sections["其他"] = "\n".join(other).strip()
    return sections


def _parse_period(text: str) -> str:
    m = _PERIOD.search(text)
    if not m:
        return ""
    return f"{m.group(1)} - {m.group(2)}"


def _parse_education(text: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    sections = _split_sections(text)
    block = sections.get("教育背景", "")
    if not block:
        return out
    # 按行切：每行一条教育经历
    for line in block.splitlines():
        line = line.strip()
        if not line:
            continue
        deg = _first(_DEGREE, line)
        period = _parse_period(line)
        out.append({
            "period": period,
            "school": line.split("|")[0].strip() if "|" in line else line,
            "degree": deg,
            "major": "",
            "gpa": "",
        })
    return out[:5]


def _parse_work(text: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    sections = _split_sections(text)
    block = sections.get("工作经历", "")
    if not block:
        return out
    # 按空行 / 「公司」边界切
    lines = [l for l in block.splitlines() if l.strip()]
    current: dict[str, Any] | None = None
    for line in lines:
        if re.search(r"(?:有限公司|科技|集团|互联网|股份|Co\.|Inc\.|工作室)", line) or _PERIOD.search(line):
            if current:
                out.append(current)
            current = {
                "period": _parse_period(line),
                "company": line.strip(),
                "position": "",
                "points": [],
            }
            continue
        if current is None:
            current = {"period": "", "company": "", "position": "", "points": []}
        # 职位猜测（在前 1-2 行）
        if not current["position"] and re.search(r"(工程师|经理|总监|主管|助理|专员|负责人|Designer|Engineer|Manager)", line):
            current["position"] = line.strip()
        else:
            t = line.strip()
            if t.startswith(("•", "-", "·", "—", "*")):
                t = t.lstrip("•-·—* ").strip()
            if t:
                current["points"].append(t)
    if current:
        out.append(current)
    return out[:6]


def _parse_projects(text: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    sections = _split_sections(text)
    block = sections.get("项目经验", "")
    if not block:
        return out
    for line in [l for l in block.splitlines() if l.strip()]:
        out.append({
            "name": line[:30],
            "role": "",
            "time": "",
            "description": "",
            "responsibilities": "",
            "achievement": "",
        })
    return out[:5]


def _parse_skills(text: str) -> list[str]:
    """从「技能」段中提取常见技术名词。"""
    KNOWN = {
        "Python", "Java", "JavaScript", "TypeScript", "Go", "Rust", "C++", "C#", "C",
        "PHP", "Ruby", "Swift", "Kotlin", "Scala", "R", "MATLAB",
        "PyTorch", "TensorFlow", "Keras", "Scikit", "Pandas", "NumPy",
        "CUDA", "TensorRT", "vLLM", "DeepSpeed", "Megatron",
        "LangChain", "LlamaIndex", "LangGraph", "MCP", "ComfyUI",
        "FastAPI", "Flask", "Django", "Spring", "React", "Vue", "Angular", "Node.js",
        "Milvus", "Qdrant", "Weaviate", "Pinecone", "Faiss", "Neo4j",
        "Kubernetes", "Docker", "Kubeflow", "MLflow", "Hadoop", "Spark", "Ray",
        "PostgreSQL", "MySQL", "MongoDB", "Redis", "Kafka", "RabbitMQ",
        "Elasticsearch", "Figma", "LangChain", "RAG", "LLM", "Prompt",
        "HuggingFace", "Transformers", "Stable Diffusion", "Midjourney", "Sora",
        "微服务", "高并发", "分布式", "前端", "后端", "运维",
    }
    sections = _split_sections(text)
    block = sections.get("技能", "") or text
    found: list[str] = []
    seen: set[str] = set()
    for kw in KNOWN:
        if kw.lower() in block.lower() and kw not in seen:
            found.append(kw)
            seen.add(kw)
    return found[:20]


def extract_from_text(raw_text: str) -> dict[str, Any]:
    """兜底提取：从 rawText 反推出前端需要的结构。"""
    if not raw_text:
        return {}

    email = _first(_EMAIL, raw_text)
    phone = _first(_PHONE, raw_text)
    qq    = _first(_QQ, raw_text, 1)
    wx    = _first(_WECHAT, raw_text, 1)

    age_match = _AGE.search(raw_text) or _AGE_NUM.search(raw_text)
    age = age_match.group(1) if age_match else ""

    gender = _first(_GENDER, raw_text)

    # 姓名：取第一行非空内容（简历顶部几乎都是姓名）
    name = ""
    for line in raw_text.splitlines():
        s = line.strip()
        if s and not any(c in s for c in "@:"):
            # 过滤明显的标签行（"简历"、"Curriculum Vitae" 等）
            if s in {"简历", "个人简历", "Resume", "Curriculum Vitae"}:
                continue
            name = s
            break
    # 如果首行含大量数字/电话格式，说明首行不是姓名，清空
    if name and (len(name) > 12 or re.search(r"\d{6,}", name)):
        name = ""

    # 期望岗位：找「求职意向 / 期望岗位 / 目标岗位」后第一行
    target = ""
    m = re.search(r"(?:求职意向|期望岗位|目标岗位|应聘岗位)[：: ]*([^\n]+)", raw_text)
    if m:
        target = m.group(1).strip()
    # 期望薪资
    salary_m = re.search(r"(?:期望薪资|期望薪酬|薪资期望)[：: ]*([^\n]+)", raw_text)
    salary = salary_m.group(1).strip() if salary_m else ""

    return {
        "basicInfo": {
            "name": name,
            "gender": gender,
            "age": age,
            "phone": phone,
            "email": email,
            "city": "",
            "linkedin": "",
            "qq": qq,
            "wechat": wx,
            "currentLocation": "",
            "desiredLocation": "",
            "targetPosition": target,
            "targetIndustry": "",
            "targetCity": "",
            "targetSalary": salary,
        },
        "education": _parse_education(raw_text),
        "workExperience": _parse_work(raw_text),
        "projects": _parse_projects(raw_text),
        "skills": _parse_skills(raw_text),
        "selfEvaluation": "",
        "certifications": [],
        "languages": [],
    }


def merge_with_llm(structure_output: dict[str, Any], raw_text: str) -> dict[str, Any]:
    """把 LLM 输出 + fallback 提取合并：LLM 字段优先，缺失字段用 fallback 补全。"""
    fallback = extract_from_text(raw_text) if raw_text else {}
    if not structure_output:
        return fallback

    merged = dict(structure_output)
    fallback_basic = fallback.get("basicInfo", {})
    llm_basic = merged.get("basicInfo", {})
    if llm_basic or fallback_basic:
        merged_basic = dict(fallback_basic)
        merged_basic.update({k: v for k, v in llm_basic.items() if v})
        merged["basicInfo"] = merged_basic

    for key in ("education", "workExperience", "projects", "skills"):
        if not merged.get(key):
            merged[key] = fallback.get(key, [])

    for key in ("certifications", "languages"):
        if not merged.get(key):
            merged[key] = fallback.get(key, [])

    if not merged.get("selfEvaluation"):
        merged["selfEvaluation"] = fallback.get("selfEvaluation", "")
    return merged