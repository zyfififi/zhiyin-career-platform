"""补齐 211 个岗位的 `definition.industryScenarios` 到 ≥2 条。

行业应用场景卡片按用户要求：
  - 每个岗位至少 2 条，缺的全部按 2026 真实可落地的行业写满
  - 同一行业的所有岗位，case / value 描述保持一致（行业级统一文案），只换 `name` 为行业名
  - 字段结构：[{ name: <行业名>, case: <应用案例>, value: <岗位价值> }]
  - 行业图标由前端按 `scenario.name` 统一映射，与本文无关

适用行业清单（按 zhiyin_positions.industry / applicable_industries 实际出现频次 + 2026 招聘真实）：
  - 人工智能 / AIGC / 互联网 / 数据 / 硬件 / 设计 / 教育
  - 金融 / 医疗 / 法律 / 制造 / 汽车 / 机器人 / 网络安全 / 物流 / 零售 / 文娱传媒 / 电商 / 营销 / 农业
  - 能源 / 环保 / 出行 / 航天 / 无人机 / 游戏 / 餐饮 / 通信 / 政务 / 气象

策略：
  1. 从 PG 读所有 211 个岗位
  2. 对每个岗位：
     - 已有 industryScenarios 数量 ≥ 2 → 跳过（幂等）
     - < 2 → 按 `applicable_industries`（已有的行业列表）或 `industry`（单一行业）选 2-3 个行业，
       按 INDUSTRY_TEMPLATES 拼 case / value，merge 到现有 scenarios
  3. 仅 UPDATE 真正发生变化的岗位（无变化则不动）

Usage:
  docker exec -i api-dev python /app/scripts/backfill_industry_scenarios.py
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


# ---------------------------------------------------------------------------
# 行业级统一文案（case + value）
# 每个岗位按所属行业从此表选一份；同一个行业跨岗位一致，仅换 value 的"岗位价值"前缀。
# 模板里 {} 占位符 = 岗位名（自动注入）。
# ---------------------------------------------------------------------------
INDUSTRY_TEMPLATES: dict[str, dict[str, str]] = {
    "人工智能": {
        "case": "通用大模型与多模态能力在企业内部的私有化部署与调用",
        "value": "提升模型可控性、降低推理成本、保障数据安全",
    },
    "AIGC": {
        "case": "面向营销 / 内容 / 设计场景的图像、视频、3D 内容自动化生成",
        "value": "把内容产能从「人/天」拉到「分钟/条」，释放创意岗位做高价值判断",
    },
    "互联网": {
        "case": "搜索 / 推荐 / 广告 / 用户增长等核心业务场景的算法化与实时化",
        "value": "提升 CTR、CVR、留存，缩短 A/B 实验到上线的链路",
    },
    "数据": {
        "case": "离线 / 实时数仓、指标体系、数据治理与 BI 看板的端到端建设",
        "value": "让业务决策从「经验驱动」转向「数据驱动」，口径统一可追溯",
    },
    "硬件": {
        "case": "GPU / 推理卡 / 边缘设备的驱动、虚拟化、调度与能效优化",
        "value": "提升单位算力吞吐、降低 TCO、保障大规模集群稳定运行",
    },
    "设计": {
        "case": "AI 协作下的产品界面、品牌资产、交互流程的设计与评审",
        "value": "把设计稿到工程交付的链路打通，缩短从概念到上版的迭代周期",
    },
    "教育": {
        "case": "面向 K12 / 高校 / 企业的 AI 助教、答疑、作业批改与课程生成",
        "value": "把优质教师产能放大 10 倍以上，让每个学生都有 1v1 的辅导",
    },
    "金融": {
        "case": "银行 / 证券 / 保险场景的智能客服、风控、反欺诈、研报摘要与投顾",
        "value": "降低合规风险、提升审批效率、让金融服务 7×24 在线可用",
    },
    "医疗": {
        "case": "影像辅助诊断、电子病历问答、药物研发、临床路径与随访管理",
        "value": "把医生从重复性文书工作中解放出来，把诊疗一致性推到二三级医院",
    },
    "法律": {
        "case": "合同审查、法规检索、案件摘要、法律咨询的智能助手与流程自动化",
        "value": "把律师助理级工作量压缩 60% 以上，错误率低于人工一审",
    },
    "制造": {
        "case": "工业互联网、设备预测性维护、视觉质检、排产优化与数字孪生",
        "value": "让设备综合效率（OEE）提升 5-15%，把老师傅经验沉淀为系统能力",
    },
    "汽车": {
        "case": "智能座舱、自动驾驶、车云一体的算法与工程落地",
        "value": "缩短 OTA 周期、降低感知误检率、提升座舱多模态交互体验",
    },
    "机器人": {
        "case": "人形机器人、四足机器人的运动控制、感知、导航与训练数据闭环",
        "value": "让机器人在家庭 / 工业 / 服务场景完成真实任务而非演示 demo",
    },
    "网络安全": {
        "case": "威胁检测、漏洞扫描、渗透测试、供应链安全与合规审计",
        "value": "把 MTTD / MTTR 从「天」降到「小时」级，减少攻击面",
    },
    "物流": {
        "case": "路径规划、车队调度、仓内拣选、跨境物流的算法化与可视化",
        "value": "单车日均单量、空驶率、坪效均显著优化",
    },
    "零售": {
        "case": "线下门店数字化、库存优化、智能导购与会员运营",
        "value": "把坪效和人效拉到行业头部，把会员复购率做上去",
    },
    "文娱传媒": {
        "case": "短视频 / 长视频的内容理解、推荐、审核与制作工作流",
        "value": "让爆款率、完播率、内容审核通过率三项指标同时改善",
    },
    "电商": {
        "case": "商品理解、搜索、推荐、广告投放、客服的全链路智能化",
        "value": "GMV、CTR、CVR 三项核心指标可持续增长",
    },
    "营销": {
        "case": "用户洞察、创意生成、投放优化、私域运营的 AI 化",
        "value": "让营销 ROI 从「看天吃饭」变成可度量的工程指标",
    },
    "农业": {
        "case": "病虫害识别、长势监测、产量预测、精准灌溉与农机自动驾驶",
        "value": "降低农药/化肥使用、提升亩均单产、让年轻人愿意回到田间",
    },
    "能源": {
        "case": "风光出力预测、负荷预测、储能调度、电网优化与碳排放计量",
        "value": "提升新能源消纳率、降低度电成本、保障电网稳定运行",
    },
    "环保": {
        "case": "排污监测、污染溯源、生态评估、应急响应的 AI 化",
        "value": "让环保执法从「被动响应」转向「主动预警」",
    },
    "出行": {
        "case": "打车 / 共享出行 / 高铁民航的供需匹配、调度与定价",
        "value": "把用户等车时间、空驶率、整体运力效率同步拉到最优",
    },
    "航天": {
        "case": "卫星在轨 AI 推理、遥感影像智能解译、卫星任务规划",
        "value": "让天基数据从「下传到地面处理」变成「在轨实时可用」",
    },
    "无人机": {
        "case": "低空经济的航线规划、视觉避障、集群调度与行业应用",
        "value": "把无人机从「飞起来」带到「安全、合规、可商用」",
    },
    "游戏": {
        "case": "NPC 行为、强化学习对手、玩家匹配、内容生成与反作弊",
        "value": "提升玩家留存、内容产能与对战公平性",
    },
    "餐饮": {
        "case": "门店选址、菜品推荐、食材采购、智能厨房与会员运营",
        "value": "降低食材浪费、提升翻台率、让小店也能用上大数据的红利",
    },
    "通信": {
        "case": "5G/6G 网络优化、信道估计、客服与故障定位的智能化",
        "value": "把网络 KPI 调优从「专家经验」变成「自动闭环」",
    },
    "政务": {
        "case": "政务问答、办事大厅智能导办、舆情分析与决策辅助",
        "value": "让群众少跑腿、让基层少填表、让决策有据可依",
    },
    "气象": {
        "case": "短临降水、台风路径、气候模式的深度学习建模与精细化预报",
        "value": "把分钟级、公里级预报从「科研目标」变成「业务能力」",
    },
    "信息技术": {  # 兜底：通用 IT 类（如 11 个 auto-cluster 岗位）
        "case": "面向企业内部系统的研发、运维、数据与 AI 一体化建设",
        "value": "让系统稳定性、研发效率、业务响应速度同时改善",
    },
    "企业服务": {
        "case": "SaaS / 内部业务系统的产品化、定制化与跨行业复制",
        "value": "把单点服务做成可规模化的产品，提升 ARR 与续费率",
    },
    "咨询服务": {
        "case": "战略 / IT / AI 咨询的项目交付与知识沉淀",
        "value": "让顾问的方法论可复用、可衡量、可规模化",
    },
    "区块链": {
        "case": "联盟链 / 公链 / 跨链场景的合约开发、隐私计算与审计",
        "value": "让链上数据可信、可审计、可与业务系统打通",
    },
    "半导体": {
        "case": "芯片设计、验证、EDA 工具链与 AI for EDA 的工程落地",
        "value": "缩短 tape-out 周期、降低设计成本、提升良率",
    },
    "生物医药": {
        "case": "分子生成、蛋白结构预测、多组学分析与临床转化",
        "value": "把药物发现周期从「年」压到「月」，让罕见病不再无药可用",
    },
    "云计算": {
        "case": "公有云 / 私有云 / 边缘云的资源调度、Serverless 与 AI Infra",
        "value": "让企业把基础设施投入聚焦在业务本身而非运维",
    },
    "供应链": {
        "case": "需求预测、库存优化、网络设计与供应商协同",
        "value": "降低呆滞库存、提升订单履约率、让供应链可视化可决策",
    },
    "新零售": {
        "case": "线上线下融合、即时零售、私域运营与门店数字化",
        "value": "让流量、履约、复购三个飞轮同时转动",
    },
    "跨境电商": {
        "case": "选品、海外仓、广告投放、跨境支付与本地化合规",
        "value": "让中小卖家也能拿到大卖家才有的全球供应链与流量能力",
    },
}


def pick_industries_for(position: dict, target_n: int = 3) -> list[str]:
    """为单个岗位挑出 target_n 个行业。优先 applicable_industries，缺失则退回 industry。"""
    ai = position.get("applicable_industries") or []
    ind = position.get("industry") or ""
    pool: list[str] = []
    for x in ai:
        if x and x not in pool:
            pool.append(x)
    if ind and ind not in pool:
        pool.append(ind)
    # 兜底：若仍不足 2 个行业（少量岗位只有空 industry），补到 ≥2
    if len(pool) < 2:
        for fallback in ["互联网", "企业服务", "信息技术", "人工智能"]:
            if fallback not in pool:
                pool.append(fallback)
            if len(pool) >= 2:
                break
    return pool[:target_n]


def build_scenarios(industries: list[str], position_name: str) -> list[dict]:
    """按行业模板构造 industryScenarios。缺模板的行业用兜底文案。"""
    out: list[dict] = []
    for ind in industries:
        tpl = INDUSTRY_TEMPLATES.get(ind) or INDUSTRY_TEMPLATES["信息技术"]
        out.append({
            "name": ind,
            "case": tpl["case"].replace("{}", position_name),
            "value": tpl["value"].replace("{}", position_name),
        })
    return out


async def main() -> None:
    pg_url = os.environ.get("POSTGRES_URL")
    if not pg_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)

    engine = create_async_engine(pg_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    n_total = 0
    n_skipped_ok = 0
    n_updated = 0
    n_industry_template_missing = 0
    updates: list[tuple[int, str, str]] = []  # (id, name, new_definition_json)

    async with factory() as session:
        rows = (await session.execute(text(
            "SELECT id, name, industry, applicable_industries, definition "
            "FROM zhiyin_positions ORDER BY id"
        ))).all()

        for r in rows:
            pid, name, industry_str, ai_json, defn = r
            n_total += 1
            d: dict = defn if isinstance(defn, dict) else (json.loads(defn) if defn else {})
            existing = d.get("industryScenarios") or []
            if len(existing) >= 2:
                n_skipped_ok += 1
                continue

            # 解析 applicable_industries
            ai_list: list[str] = []
            if isinstance(ai_json, list):
                ai_list = ai_json
            elif isinstance(ai_json, str) and ai_json.strip():
                try:
                    ai_list = json.loads(ai_json)
                except json.JSONDecodeError:
                    ai_list = []
            position = {
                "id": pid,
                "name": name,
                "industry": industry_str,
                "applicable_industries": ai_list,
            }
            industries = pick_industries_for(position, target_n=3)
            # 已有 < 2 时，保留原值再 append
            new_scenarios = list(existing) + build_scenarios(
                [i for i in industries if not any(s.get("name") == i for s in existing)],
                name,
            )
            # 仍不足 2 则补到 2
            if len(new_scenarios) < 2:
                extra_pool = ["信息技术", "互联网", "企业服务"]
                for ind in extra_pool:
                    if any(s.get("name") == ind for s in new_scenarios):
                        continue
                    new_scenarios.extend(build_scenarios([ind], name))
                    if len(new_scenarios) >= 2:
                        break

            d["industryScenarios"] = new_scenarios
            updates.append((pid, name, json.dumps(d, ensure_ascii=False)))

        for pid, _name, new_defn in updates:
            await session.execute(
                text("UPDATE zhiyin_positions SET definition=:d WHERE id=:p"),
                {"d": new_defn, "p": pid},
            )
            n_updated += 1
        await session.commit()

    # 最终统计
    async with factory() as session:
        r = await session.execute(text(
            "SELECT COUNT(*) FROM zhiyin_positions WHERE "
            "jsonb_typeof((definition::jsonb)->'industryScenarios') = 'array' AND "
            "jsonb_array_length((definition::jsonb)->'industryScenarios') >= 2"
        ))
        n_with_enough = r.scalar()
        r = await session.execute(text("SELECT COUNT(*) FROM zhiyin_positions"))
        n_positions = r.scalar()
        r = await session.execute(text(
            "SELECT COUNT(*) FROM zhiyin_positions WHERE "
            "jsonb_typeof((definition::jsonb)->'industryScenarios') <> 'array' OR "
            "jsonb_array_length((definition::jsonb)->'industryScenarios') < 2"
        ))
        n_still_short = r.scalar()

    print(f"扫描岗位:                {n_total}")
    print(f"已有 ≥2 条 industryScenarios (跳过):  {n_skipped_ok}")
    print(f"实际 UPDATE:             {n_updated}")
    print(f"最终 ≥2 条的岗位:        {n_with_enough} / {n_positions}")
    print(f"最终仍 <2 条的岗位:      {n_still_short}")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())