"""PostgreSQL Zhiyin 业务数据模型 - 岗位、技能、公司、职位、匹配等"""

from datetime import date
from typing import Any

from sqlalchemy import (
    JSON,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.ext.declarative import declarative_base
from yuxi.utils.datetime_utils import format_utc_datetime, utc_now_naive

ZhiyinBase = declarative_base()


def _default_json_array():
    return []


def _default_json_obj():
    return {}


class Position(ZhiyinBase):
    """岗位表 — 归一化后的标准岗位"""

    __tablename__ = "zhiyin_positions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(String(100), unique=True, index=True, comment="API 兼容字符串 ID")
    name = Column(String(100), nullable=False, comment="岗位名称")
    industry = Column(String(100), comment="行业")
    heat = Column(Integer, default=0, comment="热度 0-100")
    discover_time = Column(Date, comment="发现日期")
    source = Column(String(100), comment="数据来源")
    brief = Column(String(500), comment="一句话简述")
    description = Column(Text, comment="职位描述")
    requirements = Column(Text, comment="职位要求")
    job_type = Column(Integer, default=0, comment="岗位类型 0-已有岗位 1-新岗位")
    job_description = Column(Text, comment="岗位详情")
    core_responsibility = Column(Text, comment="核心职责")
    status = Column(Integer, default=1, comment="状态 0-未审核 1-通过 2-驳回")
    tags = Column(JSON, default=_default_json_array, comment="标签数组")
    icon = Column(String(32), default="Cpu", comment="图标名(Icon Component)")
    stars = Column(Float, default=0, comment="评分 0-5")
    develop_year = Column(Integer, default=2026, comment="发现年份")
    source_count = Column(Integer, default=0, comment="来源平台数")
    company_count = Column(Integer, default=0, comment="相关企业数")
    applicable_industries = Column(JSON, default=_default_json_array, comment="适用行业数组")
    definition = Column(JSON, default=_default_json_obj, comment="Definition JSON 对象")
    evolution = Column(JSON, default=_default_json_obj, comment="Evolution JSON 对象")
    salary_trend = Column(JSON, default=_default_json_obj, comment="半年月薪趋势 JSON")
    salary_ranges = Column(JSON, default=_default_json_array, comment="薪资区间分布 JSON")
    demand_trend = Column(JSON, default=_default_json_obj, comment="年度需求量 JSON")
    trend_forecast = Column(JSON, default=_default_json_obj, comment="趋势预测 JSON")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.business_id or str(self.id),
            "name": self.name,
            "industry": self.industry,
            "heat": self.heat,
            "discoverTime": self.discover_time.isoformat() if self.discover_time else None,
            "source": self.source,
            "brief": self.brief,
            "description": self.description,
            "requirements": self.requirements,
            "job_type": self.job_type,
            "job_description": self.job_description,
            "core_responsibility": self.core_responsibility,
            "status": self.status,
            "applicableIndustries": self.applicable_industries,
            "definition": self.definition,
            "evolution": self.evolution,
            "coreSkills": self._extract_core_skills(),
            "plusSkills": self._extract_plus_skills(),
            "tags": self.tags or [],
            "icon": self.icon or "Cpu",
            "stars": self.stars or 0,
            "developYear": self.develop_year,
            "sourceCount": self.source_count or 0,
            "companyCount": self.company_count or 0,
            "created_at": format_utc_datetime(self.created_at),
            "updated_at": format_utc_datetime(self.updated_at),
        }

    def _extract_core_skills(self) -> list[str]:
        """从 position_skills 关系数据中提取核心技能名（需预先加载关系）"""
        # 由 service 层处理，模型层不依赖 relationship
        return []

    def _extract_plus_skills(self) -> list[str]:
        return []


class Skill(ZhiyinBase):
    """技能表"""

    __tablename__ = "zhiyin_skills"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True, comment="技能名称")
    category = Column(String(30), comment="技能分类")
    description = Column(Text, comment="技能描述")
    heat = Column(Integer, default=0, comment="热度")
    source = Column(String(100), comment="数据来源")
    aliases = Column(JSON, default=_default_json_array, comment="别名列表")
    skill_description = Column(Text, comment="技能描述(标准字段)")
    skill_category = Column(String(30), comment="技能分类(标准字段)")
    data_source = Column(String(100), comment="数据来源(标准字段)")
    update_time = Column(DateTime, comment="更新时间(标准字段)")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "heat": self.heat,
            "source": self.source,
            "aliases": self.aliases,
            "skill_category": self.skill_category,
            "skill_description": self.skill_description,
            "data_source": self.data_source,
            "update_time": format_utc_datetime(self.update_time),
            "created_at": format_utc_datetime(self.created_at),
        }


class PositionSkill(ZhiyinBase):
    """岗位-技能关联表"""

    __tablename__ = "zhiyin_position_skills"

    id = Column(Integer, primary_key=True, autoincrement=True)
    position_id = Column(Integer, ForeignKey("zhiyin_positions.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("zhiyin_skills.id", ondelete="CASCADE"), nullable=False)
    weight = Column(Numeric(3, 2), default=0.00, comment="技能权重 0-1")
    skill_role = Column(String(10), default="core", comment="core 或 plus")
    sort_order = Column(Integer, default=0, comment="排序")
    created_at = Column(DateTime, default=utc_now_naive)

    __table_args__ = (
        UniqueConstraint("position_id", "skill_id", name="uq_zhiyin_position_skill"),
        Index("idx_zhiyin_ps_position", "position_id"),
        Index("idx_zhiyin_ps_skill", "skill_id"),
    )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "position_id": self.position_id,
            "skill_id": self.skill_id,
            "weight": float(self.weight) if self.weight else 0.0,
            "skill_role": self.skill_role,
            "sort_order": self.sort_order,
        }


class Company(ZhiyinBase):
    """公司表"""

    __tablename__ = "zhiyin_companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="公司名称")
    industry = Column(String(50), comment="所属行业")
    address = Column(String(200), comment="公司地址")
    city = Column(String(50), comment="城市")
    scale = Column(String(20), comment="公司规模")
    website = Column(String(100), comment="公司网站")
    salary_range = Column(String(100), comment="薪资区间")
    description = Column(Text, comment="公司简介")
    data_source = Column(String(100), comment="数据来源")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "industry": self.industry,
            "address": self.address,
            "city": self.city,
            "scale": self.scale,
            "website": self.website,
            "salaryRange": self.salary_range,
            "description": self.description,
            "dataSource": self.data_source,
            "created_at": format_utc_datetime(self.created_at),
        }


class Job(ZhiyinBase):
    """原始招聘职位 — 爬取数据直接入库"""

    __tablename__ = "zhiyin_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_job_id = Column(String(200), comment="原始 job_id")
    title = Column(String(300), comment="原始岗位名")
    company_name = Column(String(200), comment="公司名")
    city = Column(String(300), comment="城市/Remote")
    salary = Column(String(200), comment="原始薪资文本")
    education = Column(String(50), comment="学历要求")
    experience = Column(String(50), comment="经验要求")
    job_type = Column(String(200), comment="岗位类型")
    industry = Column(String(200), comment="行业")
    company_size = Column(String(50), comment="公司规模")
    job_description = Column(Text, comment="完整职位描述")
    publish_time = Column(DateTime, comment="发布时间")
    crawl_time = Column(DateTime, comment="爬取时间")
    source = Column(String(200), comment="来源平台")
    job_url = Column(String(500), comment="原始链接")
    position_id = Column(Integer, ForeignKey("zhiyin_positions.id", ondelete="SET NULL"), nullable=True, comment="归一化后的岗位 ID")
    raw_data = Column(JSON, default=_default_json_obj, comment="完整原始 JSON")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)

    __table_args__ = (
        Index("idx_zhiyin_jobs_position", "position_id"),
        Index("idx_zhiyin_jobs_source", "source"),
        Index("idx_zhiyin_jobs_crawl_time", "crawl_time"),
    )

    def to_dict(self) -> dict[str, Any]:
        raw_data = self.raw_data or {}
        return {
            "id": self.id,
            "title": self.title,
            "name": self.title,
            "company": self.company_name,
            "area": self.city,
            "city": self.city,
            "salary": self.salary,
            "salaryMin": None,
            "salaryMax": None,
            "degree": self.education,
            "education": self.education,
            "experience": self.experience,
            "job_type": self.job_type,
            "industry": self.industry,
            "company_size": self.company_size,
            "description": self.job_description,
            "job_description": self.job_description,
            "skills": raw_data.get("skills", []) if isinstance(raw_data, dict) else [],
            "publish_time": format_utc_datetime(self.publish_time),
            "crawl_time": format_utc_datetime(self.crawl_time),
            "source": self.source,
            "job_url": self.job_url,
            "position_id": self.position_id,
            "created_at": format_utc_datetime(self.created_at),
        }


class JobSkill(ZhiyinBase):
    """原始职位-技能关联表"""

    __tablename__ = "zhiyin_job_skills"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("zhiyin_jobs.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("zhiyin_skills.id", ondelete="CASCADE"), nullable=False)
    weight = Column(Numeric(3, 2), default=0.00, comment="技能权重 0-1")
    created_at = Column(DateTime, default=utc_now_naive)

    __table_args__ = (
        UniqueConstraint("job_id", "skill_id", name="uq_zhiyin_job_skill"),
        Index("idx_zhiyin_js_job", "job_id"),
        Index("idx_zhiyin_js_skill", "skill_id"),
    )


class LearningResource(ZhiyinBase):
    """学习资源"""

    __tablename__ = "zhiyin_learning_resources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(300), comment="资源标题")
    category = Column(String(50), comment="课程/视频/资料/案例/试题")
    level = Column(String(20), comment="新手入门/初级/中级/高级")
    provider = Column(String(100), comment="提供方")
    duration = Column(String(50), comment="时长")
    description = Column(Text, comment="描述")
    url = Column(String(500), comment="链接")
    skills = Column(JSON, default=_default_json_array, comment="关联技能名数组")
    course_category = Column(String(50), comment="课程方向：大数据/人工智能/后端/前端开发/移动开发/运维/云计算/软件测试/物联网嵌入式")
    rating = Column(Numeric(3, 1), default=4.5, comment="五星评分 0-5")
    heat = Column(Integer, default=0, comment="热度/学习人数（最热排序）")
    cover = Column(String(500), comment="封面图 URL")
    source_platform = Column(String(100), comment="来源平台")
    quiz_available = Column(Integer, default=0, comment="是否可刷题 0/1")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "level": self.level,
            "provider": self.provider,
            "duration": self.duration,
            "description": self.description,
            "url": self.url,
            "skills": self.skills,
            "courseCategory": self.course_category,
            "rating": float(self.rating) if self.rating is not None else 0.0,
            "heat": self.heat,
            "cover": self.cover,
            "sourcePlatform": self.source_platform,
            "quizAvailable": self.quiz_available,
        }


class UserProfile(ZhiyinBase):
    """用户业务资料 — 关联 Postgres User"""

    __tablename__ = "zhiyin_user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_uid = Column(String(100), unique=True, nullable=False, comment="对应 Postgres User.uid")
    display_name = Column(String(80), comment="小程序展示姓名")
    phone = Column(String(20), comment="手机号")
    email = Column(String(100), comment="邮箱")
    company = Column(String(200), comment="公司")
    current_city = Column(String(100), comment="当前城市")
    target_position = Column(String(200), comment="目标岗位")
    skills = Column(JSON, default=_default_json_array, comment="个人技能数组")
    profile_data = Column(JSON, default=_default_json_obj, comment="教育、工作经历等扩展资料")
    role = Column(String(50), default="用户", comment="HR / 用户")
    status = Column(String(20), default="正常", comment="状态")
    register_source = Column(String(50), comment="注册来源")
    register_time = Column(DateTime, comment="注册时间")
    last_login = Column(DateTime, comment="最后登录")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "username": self.user_uid,
            "displayName": self.display_name,
            "phone": self.phone,
            "email": self.email,
            "company": self.company,
            "currentCity": self.current_city,
            "targetPosition": self.target_position,
            "skills": self.skills or [],
            "education": (self.profile_data or {}).get("education", []),
            "workExperience": (self.profile_data or {}).get("workExperience", []),
            "educationSummary": (self.profile_data or {}).get("educationSummary", ""),
            "workSummary": (self.profile_data or {}).get("workSummary", ""),
            "role": self.role,
            "status": self.status,
            "registerSource": self.register_source,
            "registerTime": format_utc_datetime(self.register_time),
            "lastLogin": format_utc_datetime(self.last_login),
        }


class CollectionSource(ZhiyinBase):
    """采集源"""

    __tablename__ = "zhiyin_collection_sources"

    id = Column(String(20), primary_key=True, comment="采集源 ID")
    name = Column(String(100), comment="采集源名称")
    description = Column(Text, comment="描述")
    bg_color = Column(String(20), comment="badge 颜色")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "desc": self.description,
            "bg": self.bg_color,
        }


class CollectionTask(ZhiyinBase):
    """采集任务"""

    __tablename__ = "zhiyin_collection_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(String(20), ForeignKey("zhiyin_collection_sources.id"), comment="采集源")
    type = Column(String(50), comment="岗位数据/公司数据/技能数据")
    status = Column(String(20), default="pending", comment="pending/running/success/failed")
    started_at = Column(DateTime, comment="开始时间")
    completed_at = Column(DateTime, comment="完成时间")
    records_count = Column(Integer, default=0, comment="采集数量")
    error_message = Column(Text, comment="错误信息")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)


class CollectionRecord(ZhiyinBase):
    """采集执行记录 — 对应前端表格行"""

    __tablename__ = "zhiyin_collection_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("zhiyin_collection_tasks.id"), comment="关联任务")
    source_name = Column(String(100), comment="来源名称")
    type = Column(String(50), comment="数据类型")
    status = Column(String(20), default="pending", comment="状态")
    status_label = Column(String(50), comment="状态显示标签")
    executed_at = Column(DateTime, comment="执行时间")
    created_at = Column(DateTime, default=utc_now_naive)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "time": format_utc_datetime(self.executed_at) if self.executed_at else None,
            "source": self.source_name,
            "type": self.type,
            "status": self.status,
            "statusLabel": self.status_label,
        }


class ResumeRecord(ZhiyinBase):
    """用户保存的简历记录 — 解析/编辑确认后入库"""

    __tablename__ = "zhiyin_resumes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, index=True, comment="关联 Postgres User.id")
    task_id = Column(String(32), comment="简历解析任务 ID")
    resume_id = Column(String(100), unique=True, index=True, comment="简历记录 ID")
    source_hash = Column(String(64), index=True, comment="源文件 sha256，用于 HR 去重")
    name = Column(String(100), comment="姓名")
    basic_info = Column(JSON, default=_default_json_obj, comment="基本信息")
    full_data = Column(JSON, default=_default_json_obj, comment="完整简历数据(前端展示结构)")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)

    def to_dict(self) -> dict[str, Any]:
        return {
            "resumeId": self.resume_id,
            "taskId": self.task_id,
            "name": self.name,
            "basicInfo": self.basic_info,
            "fullData": self.full_data,
            "createdAt": format_utc_datetime(self.created_at),
            "updatedAt": format_utc_datetime(self.updated_at),
        }


class MatchResult(ZhiyinBase):
    """人岗匹配结果"""

    __tablename__ = "zhiyin_match_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    resume_id = Column(String(100), comment="简历解析任务 ID")
    job_id = Column(Integer, ForeignKey("zhiyin_jobs.id", ondelete="SET NULL"), nullable=True, comment="关联职位")
    position_id = Column(String(100), index=True, comment="归一化岗位 business_id")
    total_score = Column(Numeric(5, 1), comment="综合评分 0-100")
    skill_score = Column(Numeric(5, 1), comment="技能匹配分")
    education_score = Column(Numeric(5, 1), comment="学历匹配分")
    experience_score = Column(Numeric(5, 1), comment="经验匹配分")
    matched_skills = Column(JSON, default=_default_json_array, comment="匹配的技能")
    missing_skills = Column(JSON, default=_default_json_array, comment="缺失的技能")
    suggestions = Column(JSON, default=_default_json_array, comment="改进建议")
    detail_json = Column(JSON, default=_default_json_obj, comment="完整匹配详情")
    created_at = Column(DateTime, default=utc_now_naive)
    updated_at = Column(DateTime, default=utc_now_naive, onupdate=utc_now_naive)

    __table_args__ = (
        Index("idx_zhiyin_match_resume", "resume_id"),
        Index("idx_zhiyin_match_job", "job_id"),
    )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "resumeId": self.resume_id,
            "jobId": self.job_id,
            "positionId": self.position_id,
            "score": float(self.total_score) if self.total_score else 0,
            "matchedSkills": self.matched_skills,
            "missingSkills": self.missing_skills,
            "suggestions": self.suggestions,
            "detail": self.detail_json,
            "summary": f"匹配评分: {self.total_score}",
        }


class DashboardSnapshot(ZhiyinBase):
    """Dashboard 快照"""

    __tablename__ = "zhiyin_dashboard_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    snapshot_type = Column(String(50), comment="快照类型")
    snapshot_key = Column(String(100), comment="类型内唯一键")
    data = Column(JSON, default=_default_json_obj, comment="快照数据")
    generated_at = Column(DateTime, comment="生成时间")
    created_at = Column(DateTime, default=utc_now_naive)

    __table_args__ = (
        UniqueConstraint("snapshot_type", "snapshot_key", name="uq_zhiyin_snapshot"),
    )
