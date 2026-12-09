# -*- coding: utf-8 -*-
"""把每个岗位的行业应用场景统一重建为：从 {金融, 医疗, 电商, 教育} 这 4 个
有专属贴图的行业里挑 3 个（同一岗位 3 个行业不重复）。

背景：岗位定义页行业应用场景应为真正的行业（金融/医疗/电商/教育均有本地贴图），
此前大量场景是「人工智能/互联网/数据」等领域类行业。需求：每个岗位的 3 个
行业应用场景只从这 4 个行业里选，行业文案按各自模板。
确定性：按岗位 id 排序轮换起始行业，重复执行结果一致。
"""
import asyncio
import json
import os

os.environ.setdefault(
    'MYSQL_URL',
    'mysql+aiomysql://user:password@db-host:3306/test',
)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

# 4 个有专属贴图的行业（顺序即轮换顺序）
FOUR_INDUSTRIES = ['金融', '医疗', '电商', '教育']

# 各行业的应用场景文案模板
INDUSTRY_CASES = {
    '金融': [
        '智能投研报告自动撰写与多源数据交叉核验',
        '信贷风控建模与反欺诈实时识别',
        '客户画像与个性化理财产品推荐',
        '智能客服与 7x24 业务问答',
        '监管合规自动审查与报送',
    ],
    '医疗': [
        '电子病历结构化与辅助诊断建议',
        '医学影像智能识别与病灶标注',
        '药物研发数据治理与靶点发现',
        '智能随访与患者管理',
        '医疗知识库检索与临床决策支持',
    ],
    '电商': [
        '商品文案与详情页生成',
        '智能客服与售后自动化',
        '搜索导购与个性化推荐',
    ],
    '教育': [
        '自适应学习路径与个性化练习',
        '智能题库生成与作业批改',
        '学情分析与教学辅助决策',
        '在线 1v1 答疑与口语陪练',
    ],
}


def build_scenarios(pos_index: int, schema: str) -> list[dict]:
    """按岗位序号从 4 个行业里确定性挑 3 个（不重复），返回该岗位的新场景列表。"""
    start = pos_index % len(FOUR_INDUSTRIES)
    picked = [FOUR_INDUSTRIES[(start + k) % len(FOUR_INDUSTRIES)] for k in range(3)]
    result = []
    for k, ind in enumerate(picked):
        cases = INDUSTRY_CASES[ind]
        case = cases[(pos_index + k) % len(cases)]
        if schema == 'industry':
            result.append({'case': case, 'industry': ind})
        else:  # name_value
            result.append({
                'case': case,
                'name': f'{ind}行业',
                'value': f'借助 AI 能力在{ind}场景落地，提升效率与体验',
            })
    return result


def detect_schema(existing: list) -> str:
    if existing and 'industry' in existing[0]:
        return 'industry'
    return 'name_value'


async def main():
    eng = create_async_engine(os.environ['MYSQL_URL'])
    async with eng.connect() as conn:
        r = await conn.execute(text(
            "SELECT id, definition FROM zhiyin_positions "
            "WHERE definition IS NOT NULL ORDER BY id"
        ))
        rows = r.all()

    updated = 0
    async with eng.begin() as conn:
        for pos_index, (pid, defn) in enumerate(rows):
            d = json.loads(defn)
            existing = d.get('industryScenarios') or []
            schema = detect_schema(existing)
            d['industryScenarios'] = build_scenarios(pos_index, schema)
            await conn.execute(
                text('UPDATE zhiyin_positions SET definition = :d WHERE id = :pid'),
                {'d': json.dumps(d, ensure_ascii=False), 'pid': pid},
            )
            updated += 1
    print(f'共重建 {updated} 个岗位的行业应用场景（每个从 {len(FOUR_INDUSTRIES)} 个行业中挑 3 个）')
    await eng.dispose()


if __name__ == '__main__':
    asyncio.run(main())
