"""按行业归一化全库 211 个岗位的 industryScenarios。

目标：同一行业跨岗位文案完全一致，只换 name 为行业名。
策略：对每个岗位：
  1. 读取 definition.industryScenarios
  2. 按 `name` 字段归类（同一行业多条 → 合并到一条，case/value 取 INDUSTRY_TEMPLATES 标准版）
  3. 行业名归一（"医疗" / "医疗行业" → "医疗"）
  4. 若归一后 < 2 条，按 applicable_industries 补到 ≥ 2
  5. 写回 definition

注意：原有「行业名 → 模板」表 = INDUSTRY_TEMPLATES；这是 2026 真实可落地的场景。

Usage:
  docker exec -i api-dev python /app/scripts/rewrite_industry_scenarios.py
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


# 行业名归一（历史脏数据里 "医疗行业" / "客服" 等需要映射）
INDUSTRY_NAME_ALIAS: dict[str, str] = {
    "医疗行业": "医疗",
    "金融行业": "金融",
    "教育行业": "教育",
    "客服": "互联网",  # 之前 backfill_position_sidebar 把"客服"错放成行业；归到互联网
}

# 同行业标准文案（与 backfill_industry_scenarios.py 一致，但所有字段更具体、更严谨）
INDUSTRY_TEMPLATES: dict[str, dict[str, str]] = {
    "人工智能": {
        "case": "面向企业内部的大模型私有化部署、推理加速与多模态能力集成",
        "value": "提升模型可控性、降低单位推理成本、保障核心数据不出域",
    },
    "AIGC": {
        "case": "面向营销、内容、运营场景的图像、视频、3D 资产自动化生成与多轮编辑",
        "value": "把单条内容产能从「人/天」压到「分钟/条」，让创意岗聚焦高价值判断",
    },
    "互联网": {
        "case": "搜索 / 推荐 / 广告 / 用户增长等核心链路的大模型化改造与 AB 实验闭环",
        "value": "持续提升 CTR、CVR、留存与 LTV，缩短从实验设计到全量上版的链路",
    },
    "数据": {
        "case": "离线 + 实时数仓分层建模、指标体系治理、BI 看板与决策归因的端到端建设",
        "value": "把业务决策从「经验驱动」切到「数据驱动」，口径统一可追溯可回放",
    },
    "硬件": {
        "case": "GPU / 推理卡 / 边缘设备的驱动适配、虚拟化、集群调度与能效优化",
        "value": "提升单位算力吞吐、降低 TCO、保障大规模集群在 7×24 下稳定运行",
    },
    "设计": {
        "case": "AI 协作下的产品界面、品牌资产、交互流程的设计、评审与可访问性适配",
        "value": "打通「设计稿 → 工程交付」链路，缩短从概念到上版的迭代周期",
    },
    "教育": {
        "case": "面向 K12、高校、企业的 AI 助教、答疑、作业批改、错题归因与课程生成",
        "value": "把优质教师产能放大 10 倍以上，让每位学生都能获得 1v1 的个性化辅导",
    },
    "金融": {
        "case": "银行、证券、保险场景的智能客服、风控建模、反欺诈、研报摘要与智能投顾",
        "value": "降低合规与操作风险、提升审批与开户效率、让核心金融服务 7×24 在线可用",
    },
    "医疗": {
        "case": "影像辅助诊断、电子病历问答、药物研发、临床路径管理与患者随访",
        "value": "把医生从重复性文书工作中解放出来，把诊疗一致性推到县市级医院",
    },
    "法律": {
        "case": "合同审查、法规检索、案件摘要、法律咨询的智能助手与律所流程自动化",
        "value": "把律师助理级工作量压缩 60% 以上，关键错误率低于人工一审",
    },
    "制造": {
        "case": "工业互联网、设备预测性维护、视觉质检、柔性排产与数字孪生仿真",
        "value": "让设备综合效率（OEE）提升 5-15%，把老师傅经验沉淀为可复制的系统能力",
    },
    "汽车": {
        "case": "智能座舱交互、自动驾驶感知 / 预测 / 规划、车云一体大模型的算法与工程落地",
        "value": "缩短 OTA 周期、降低感知误检率、提升座舱多模态交互的拟人度",
    },
    "机器人": {
        "case": "人形机器人、四足机器人的运动控制、感知、导航、训练数据闭环与仿真",
        "value": "让机器人在家庭、工业、服务场景完成真实任务而非演示 demo",
    },
    "网络安全": {
        "case": "威胁检测、漏洞扫描、渗透测试、供应链安全审计与合规基线管理",
        "value": "把 MTTD / MTTR 从「天」级压到「小时」级，显著收窄对外攻击面",
    },
    "物流": {
        "case": "路径规划、车队调度、仓内拣选、跨境履约的算法化与可视化运营",
        "value": "单车日均单量、空驶率、坪效同步优化，履约成本与时效同时改善",
    },
    "零售": {
        "case": "线下门店数字化、智能导购、库存优化与会员全生命周期运营",
        "value": "把坪效与人效拉到行业头部，把会员复购率做上去",
    },
    "文娱传媒": {
        "case": "短视频、长视频、直播的内容理解、推荐分发、审核与制作工作流 AI 化",
        "value": "让爆款率、完播率、内容审核通过率三项核心指标同时改善",
    },
    "电商": {
        "case": "商品理解、搜索召回、个性化推荐、广告投放、智能客服的全链路智能化",
        "value": "让 GMV、CTR、CVR 三项核心指标可持续、可解释、可归因",
    },
    "营销": {
        "case": "用户洞察、创意生成、媒介投放优化、私域自动化运营的 AI 化",
        "value": "把营销 ROI 从「看天吃饭」变成可度量的工程指标",
    },
    "农业": {
        "case": "病虫害识别、长势监测、产量预测、精准灌溉与农机自动驾驶",
        "value": "降低农药 / 化肥使用量、提升亩均单产、让年轻人愿意回到田间",
    },
    "能源": {
        "case": "风光出力预测、负荷预测、储能优化调度、电网稳态分析与碳排放计量",
        "value": "提升新能源消纳率、降低度电成本、保障电网在大规模波动下稳定运行",
    },
    "环保": {
        "case": "排污在线监测、污染溯源、生态评估、突发环境事件应急响应",
        "value": "让环保监管从「被动响应」转向「主动预警与闭环治理」",
    },
    "出行": {
        "case": "打车、共享出行、租车、高铁民航的供需匹配、动态定价与运力调度",
        "value": "把用户等车时间、空驶率与整体运力效率同时拉到行业最优",
    },
    "航天": {
        "case": "卫星在轨 AI 推理、遥感影像智能解译、星上 - 星间 - 地面的任务规划",
        "value": "让天基数据从「下传到地面处理」升级为「在轨实时可用」",
    },
    "无人机": {
        "case": "低空经济的航线规划、视觉避障、集群协同与行业应用合规落地",
        "value": "把无人机从「能飞起来」带到「安全、合规、可规模商用」",
    },
    "游戏": {
        "case": "NPC 行为树、强化学习对手、玩家匹配、内容生成与反作弊的智能化",
        "value": "让玩家留存、内容产能、对战公平性三项核心指标同步改善",
    },
    "餐饮": {
        "case": "门店选址、菜品推荐、食材采购、智能厨房、会员运营与外卖履约优化",
        "value": "降低食材浪费、提升翻台率，让中小门店也能用上大数据的红利",
    },
    "通信": {
        "case": "5G / 6G 网络优化、信道估计、故障定位、智能客服与网络自愈",
        "value": "把网络 KPI 调优从「专家经验」变成「数据 + 模型驱动的自动闭环」",
    },
    "政务": {
        "case": "政务问答、办事大厅智能导办、12345 热线辅助、舆情分析与决策支持",
        "value": "让群众少跑腿、让基层少填表、让决策有据可依",
    },
    "气象": {
        "case": "短临降水、台风路径、气候模式的深度学习建模与公里级精细化预报",
        "value": "把分钟级、公里级预报从「科研目标」升级为「常态化业务能力」",
    },
    "信息技术": {
        "case": "面向企业内部系统的研发、运维、数据与 AI 一体化能力建设",
        "value": "让系统稳定性、研发效率、业务响应速度同时改善",
    },
    "企业服务": {
        "case": "SaaS、内部业务系统的产品化、定制化与跨行业复制",
        "value": "把单点服务做成可规模化的产品，提升 ARR、续费率与毛利率",
    },
    "咨询服务": {
        "case": "战略 / IT / AI 咨询的项目交付、方法论沉淀与行业模板化",
        "value": "让顾问的方法论可复用、可衡量、可规模化",
    },
    "区块链": {
        "case": "联盟链 / 公链 / 跨链场景的合约开发、隐私计算与链上数据审计",
        "value": "让链上数据可信、可审计、可与业务系统双向打通",
    },
    "半导体": {
        "case": "芯片设计、验证、EDA 工具链与 AI for EDA 的工程落地",
        "value": "缩短 tape-out 周期、降低设计成本、提升良率",
    },
    "生物医药": {
        "case": "分子生成、蛋白结构预测、多组学分析与临床转化研究",
        "value": "把先导化合物发现周期从「年」压到「月」，让罕见病不再无药可用",
    },
    "云计算": {
        "case": "公有云、私有云、边缘云的资源调度、Serverless 与 AI Infra 平台",
        "value": "让企业把基础设施投入聚焦在业务本身而非日常运维",
    },
    "供应链": {
        "case": "需求预测、库存优化、网络设计与多级供应商协同",
        "value": "降低呆滞库存、提升订单履约率、让供应链可视化可决策",
    },
    "新零售": {
        "case": "线上线下融合、即时零售、私域运营、门店数字化的全链路",
        "value": "让流量、履约、复购三个飞轮同时转动",
    },
    "跨境电商": {
        "case": "选品、海外仓、广告投放、跨境支付与本地化合规的全链路",
        "value": "让中小卖家也能拿到大卖家才有的全球供应链与流量能力",
    },
}


def pick_industries_for(position: dict, target_n: int = 3) -> list[str]:
    ai = position.get("applicable_industries") or []
    ind = position.get("industry") or ""
    pool: list[str] = []
    for x in ai:
        if x and x not in pool:
            pool.append(x)
    if ind and ind not in pool:
        pool.append(ind)
    if len(pool) < 2:
        for fallback in ["互联网", "企业服务", "信息技术", "人工智能"]:
            if fallback not in pool:
                pool.append(fallback)
            if len(pool) >= 2:
                break
    return pool[:target_n]


def build_scenario(industry_name: str) -> dict | None:
    """按行业名构造一条 industryScenario（用统一模板）。"""
    canonical = INDUSTRY_NAME_ALIAS.get(industry_name, industry_name)
    tpl = INDUSTRY_TEMPLATES.get(canonical)
    if tpl is None:
        return None
    return {"name": canonical, "case": tpl["case"], "value": tpl["value"]}


async def main() -> None:
    pg_url = os.environ.get("POSTGRES_URL")
    if not pg_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)

    engine = create_async_engine(pg_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    n_total = 0
    n_no_change = 0
    n_updated = 0

    async with factory() as session:
        rows = (await session.execute(text(
            "SELECT id, name, industry, applicable_industries, definition "
            "FROM zhiyin_positions ORDER BY id"
        ))).all()

        updates: list[tuple[int, str]] = []
        for r in rows:
            pid, name, industry_str, ai_json, defn = r
            n_total += 1
            d: dict = defn if isinstance(defn, dict) else (json.loads(defn) if defn else {})
            old_scen = d.get("industryScenarios") or []

            # 解析 applicable_industries
            ai_list: list[str] = []
            if isinstance(ai_json, list):
                ai_list = ai_json
            elif isinstance(ai_json, str) and ai_json.strip():
                try:
                    ai_list = json.loads(ai_json)
                except json.JSONDecodeError:
                    ai_list = []

            # 按行业名归一（保留出现顺序 + 去重）
            seen: set[str] = set()
            ordered_names: list[str] = []
            for s in old_scen:
                nm = (s.get("name") or "").strip()
                if not nm:
                    continue
                canonical = INDUSTRY_NAME_ALIAS.get(nm, nm)
                if canonical in seen:
                    continue
                if canonical not in INDUSTRY_TEMPLATES:
                    continue  # 模板里没有的行业跳过
                seen.add(canonical)
                ordered_names.append(canonical)

            # 若不足 2，从 applicable_industries / industry 补
            if len(ordered_names) < 2:
                pool = pick_industries_for({"industry": industry_str, "applicable_industries": ai_list}, target_n=3)
                for ind in pool:
                    canonical = INDUSTRY_NAME_ALIAS.get(ind, ind)
                    if canonical in INDUSTRY_TEMPLATES and canonical not in seen:
                        ordered_names.append(canonical)
                        seen.add(canonical)
                    if len(ordered_names) >= 3:
                        break
            # 仍不足 2（极端兜底）
            if len(ordered_names) < 2:
                for fb in ["互联网", "信息技术"]:
                    if fb not in seen and fb in INDUSTRY_TEMPLATES:
                        ordered_names.append(fb)
                        seen.add(fb)
                    if len(ordered_names) >= 2:
                        break

            new_scen = [build_scenario(nm) for nm in ordered_names[:3] if build_scenario(nm)]
            # 比较新旧是否一致（按 (name,case,value) 元组排序）
            old_key = sorted((s.get("name", ""), s.get("case", ""), s.get("value", "")) for s in old_scen)
            new_key = sorted((s["name"], s["case"], s["value"]) for s in new_scen)
            if old_key == new_key:
                n_no_change += 1
                continue

            d["industryScenarios"] = new_scen
            updates.append((pid, json.dumps(d, ensure_ascii=False)))

        for pid, new_defn in updates:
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
        r = await session.execute(text(
            "SELECT COUNT(*) FROM zhiyin_positions WHERE "
            "jsonb_typeof((definition::jsonb)->'industryScenarios') <> 'array' OR "
            "jsonb_array_length((definition::jsonb)->'industryScenarios') < 2"
        ))
        n_still_short = r.scalar()

    print(f"扫描岗位:                {n_total}")
    print(f"未变化（已规范）:        {n_no_change}")
    print(f"实际 UPDATE:             {n_updated}")
    print(f"最终 ≥2 条的岗位:        {n_with_enough}")
    print(f"最终仍 <2 条的岗位:      {n_still_short}")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())