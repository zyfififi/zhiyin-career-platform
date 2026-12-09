# -*- coding: utf-8 -*-
"""为所有 scenarios < 3 的岗位补齐到 3 个应用场景。

策略：
- 查询 zhiyin_positions，找出 industryScenarios 数量 < 3 的岗位
- 已有 scenarios 的不动，按"已有 industry + applicable_industries + 岗位类型" 推断补哪几个
- 写入时尊重原有 JSON schema（{case,industry} vs {case,name,value}），不破坏现有结构

目标：每个岗位 3-5 个场景，最低保证 3 个。
"""
import json
import asyncio
import os
import sys
from pathlib import Path
from collections import defaultdict

os.environ.setdefault(
    'MYSQL_URL',
    'mysql+aiomysql://user:password@db-host:3306/test',
)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text


# === 行业 → 候选应用场景模板（高大上、不与具体岗位绑死） ===
# 每条 (industry, case) 是个独立场景单元；同一岗位补多个时去重 + 按 industry 偏好排
INDUSTRY_SCENARIOS = [
    # 金融
    ('金融', '智能投研报告自动撰写与多源数据交叉核验'),
    ('金融', '信贷风控建模与反欺诈实时识别'),
    ('金融', '客户画像与个性化理财产品推荐'),
    ('金融', '智能客服与 7x24 业务问答'),
    ('金融', '监管合规自动审查与报送'),
    # 医疗
    ('医疗', '电子病历结构化与辅助诊断建议'),
    ('医疗', '医学影像智能识别与病灶标注'),
    ('医疗', '药物研发数据治理与靶点发现'),
    ('医疗', '智能随访与患者管理'),
    ('医疗', '医疗知识库检索与临床决策支持'),
    # 互联网
    ('互联网', '内容审核与违规识别'),
    ('互联网', '搜索推荐与用户增长'),
    ('互联网', '智能客服与工单自动化'),
    ('互联网', 'A/B 测试与效果归因'),
    ('互联网', '舆情监测与品牌分析'),
    # 制造
    ('制造', '生产线视觉质检与缺陷识别'),
    ('制造', '设备预测性维护与故障预警'),
    ('制造', '工艺参数优化与数字孪生'),
    ('制造', '供应链排产与库存调度'),
    # 教育
    ('教育', '自适应学习路径与个性化练习'),
    ('教育', '智能题库生成与作业批改'),
    ('教育', '学情分析与教学辅助决策'),
    ('教育', '在线 1v1 答疑与口语陪练'),
    # 法律
    ('法律', '法规检索与类案推送'),
    ('法律', '合同智能审查与风险提示'),
    ('法律', '诉讼文档整理与证据分析'),
    # 政务
    ('政务', '政务热线智能问答与工单分派'),
    ('政务', '公文写作辅助与政策匹配'),
    ('政务', '审批流程自动化与合规校验'),
    # 零售
    ('零售', '门店选址与商圈分析'),
    ('零售', '商品定价与动态调价'),
    ('零售', '会员画像与精准营销'),
    # 物流
    ('物流', '路径规划与配送调度'),
    ('物流', '仓库自动化与库存预警'),
    ('物流', '运单识别与异常监测'),
    # 出行
    ('出行', '网约车智能调度与供需匹配'),
    ('出行', '路线规划与实时路况'),
    ('出行', '司机画像与安全驾驶评估'),
    # 通信
    ('通信', '网络故障诊断与根因分析'),
    ('通信', '客服话术辅助与情绪识别'),
    ('通信', '套餐推荐与客户挽留'),
    # 能源
    ('能源', '电网负荷预测与调度'),
    ('能源', '设备健康监测与故障预警'),
    ('能源', '能耗分析与节能优化'),
    # 农业
    ('农业', '农作物长势监测与产量预估'),
    ('农业', '病虫害识别与精准施药'),
    ('农业', '农机自动驾驶与作业调度'),
    # 环保
    ('环保', '污染源识别与排放监测'),
    ('环保', '环境质量预测与预警'),
    # 文娱传媒
    ('文娱传媒', '内容创作辅助与素材生成'),
    ('文娱传媒', '热点发现与选题策划'),
    ('文娱传媒', '智能剪辑与字幕生成'),
    # 游戏
    ('游戏', 'NPC 行为生成与剧情设计'),
    ('游戏', '玩家行为分析与精准运营'),
    ('游戏', '测试用例自动生成'),
    # 营销
    ('营销', '投放策略优化与素材生成'),
    ('营销', '私域运营与客户分层'),
    ('营销', '竞品监测与市场洞察'),
    # 电商
    ('电商', '商品文案与详情页生成'),
    ('电商', '智能客服与售后自动化'),
    ('电商', '搜索导购与个性化推荐'),
    # 设计
    ('设计', 'AIGC 海报与素材批量生成'),
    ('设计', '品牌视觉一致性校验'),
    # 企业服务
    ('企业服务', '内部知识库问答与办公自动化'),
    ('企业服务', '客户成功与商机洞察'),
    ('企业服务', '财务、HR 等流程自动化'),
    # 硬件
    ('硬件', '嵌入式 AI 模型部署与优化'),
    ('硬件', '硬件故障诊断与远程运维'),
    # 信息技术
    ('信息技术', '代码生成与单元测试'),
    ('信息技术', '运维告警智能分析'),
    ('信息技术', '网络安全威胁识别'),
    # 数据
    ('数据', '数据治理与质量监控'),
    ('数据', '指标体系与可视化看板'),
    ('数据', '数据资产盘点与血缘追踪'),
    # 人工智能
    ('人工智能', '大模型微调与领域适配'),
    ('人工智能', '推理服务性能优化'),
    ('人工智能', '评测体系建设与回归测试'),
    # AIGC
    ('AIGC', '多模态内容生成'),
    ('AIGC', '数字人主播与互动'),
    # 网络安全
    ('网络安全', '威胁检测与异常行为分析'),
    ('网络安全', '漏洞扫描与修复建议'),
    # 汽车
    ('汽车', '智能驾驶感知与决策'),
    ('汽车', '车机语音助手与多模态交互'),
    # 机器人
    ('机器人', '机器人运动控制与路径规划'),
    ('机器人', '机器人示教学习与模仿训练'),
    # 无人机
    ('无人机', '航线规划与自主巡检'),
    ('无人机', '航拍影像分析与异常识别'),
    # 航天
    ('航天', '卫星遥测数据智能分析'),
    ('航天', '发射流程辅助决策'),
]


# 按 industry 索引方便查
INDUSTRY_INDEX = defaultdict(list)
for ind, case in INDUSTRY_SCENARIOS:
    INDUSTRY_INDEX[ind].append(case)


def sql_escape(v: str) -> str:
    """MySQL 字符串字面量转义（双单引号）"""
    return str(v).replace("\\", "\\\\").replace("'", "''")


def detect_schema(existing_scenarios: list) -> str:
    """根据已有 scenarios 的字段判断 schema：'industry' 还是 'name'+'value' """
    if not existing_scenarios:
        return 'unknown'
    sample = existing_scenarios[0]
    if 'industry' in sample:
        return 'industry'   # {case, industry}
    if 'name' in sample and 'value' in sample:
        return 'name_value'  # {case, name, value}
    return 'unknown'


def build_scenarios(
    existing: list,
    pos_industry: str,
    applicable: list,
    target_min: int = 3,
) -> list:
    """补到至少 target_min 个，返回合并后的 scenarios 列表（保持原 schema）"""
    if len(existing) >= target_min:
        return existing

    schema = detect_schema(existing)

    # 已用 (industry, case) 去重
    used = set()
    for sc in existing:
        ind = sc.get('industry') if schema == 'industry' else _name_to_industry(sc.get('name', ''))
        used.add((ind, sc.get('case', '')))

    # 候选行业优先级：岗位 industry → applicable_industries → 通用保底
    priority_industries = []
    if pos_industry:
        priority_industries.append(pos_industry)
    for ind in (applicable or []):
        if ind and ind not in priority_industries:
            priority_industries.append(ind)

    picked = list(existing)

    def try_pick(industry: str) -> bool:
        for case in INDUSTRY_INDEX.get(industry, []):
            key = (industry, case)
            if key in used:
                continue
            if schema == 'industry':
                picked.append({'case': case, 'industry': industry})
            else:  # name_value
                picked.append({
                    'case': case,
                    'name': f'{industry}行业',
                    'value': f'借助 AI 能力在{industry}场景落地，提升效率与体验',
                })
            used.add(key)
            return True
        return False

    for ind in priority_industries:
        while len(picked) < target_min:
            if not try_pick(ind):
                break

    # 还不够就用通用 5 个保底行业
    if len(picked) < target_min:
        for fallback_ind in ['互联网', '金融', '医疗', '教育', '制造']:
            while len(picked) < target_min:
                if not try_pick(fallback_ind):
                    break
            if len(picked) >= target_min:
                break

    return picked[:5]  # 最多 5


# 简易映射："{行业}行业" → 行业
def _name_to_industry(name: str) -> str:
    if name.endswith('行业'):
        return name[:-2]
    return name


async def main():
    eng = create_async_engine(os.environ['MYSQL_URL'])

    async with eng.begin() as conn:
        # 1) 拉所有岗位
        r = await conn.execute(text('''
            SELECT id, name, industry, applicable_industries, definition
            FROM zhiyin_positions
            WHERE definition IS NOT NULL
        '''))
        rows = r.all()

    sql_lines = [
        '-- ============================================================',
        '-- 将所有 scenarios < 3 的岗位补到 3 个（最多 5 个）',
        '-- 尊重每个岗位原有的 JSON schema（{case,industry} 或 {case,name,value}）',
        '-- ============================================================',
        '',
    ]
    updated = 0
    for row in rows:
        defn = json.loads(row.definition)
        existing = defn.get('industryScenarios', []) or []
        if len(existing) >= 3:
            continue

        applicable = row.applicable_industries or []
        if isinstance(applicable, str):
            applicable = json.loads(applicable)

        new_scenarios = build_scenarios(
            existing=list(existing),
            pos_industry=row.industry or '',
            applicable=applicable,
            target_min=3,
        )

        if len(new_scenarios) <= len(existing):
            continue

        defn['industryScenarios'] = new_scenarios
        defn_json = json.dumps(defn, ensure_ascii=False)

        sql = (
            f"UPDATE `zhiyin_positions` "
            f"SET `definition` = '{sql_escape(defn_json)}' "
            f"WHERE `id` = {row.id};"
        )
        sql_lines.append(f'-- id={row.id} {row.name}  {len(existing)} -> {len(new_scenarios)}')
        sql_lines.append(sql)
        sql_lines.append('')
        updated += 1

    out = Path('insert_scenarios.sql')
    out.write_text('\n'.join(sql_lines), encoding='utf-8')
    print(f'共 {updated} 个岗位需要补场景，已生成 {out}')

    await eng.dispose()


if __name__ == '__main__':
    asyncio.run(main())