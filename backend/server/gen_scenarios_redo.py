# -*- coding: utf-8 -*-
"""重写所有 industryScenarios 中带「xx行业」后缀（领域名）的场景，替换为真实行业。

规则：
- 若一个 scenario 的 industry 取自 position.industry（领域），必须替换成 actual industry（金融/医疗/教育...）
- 同一岗位内 3 个 scenarios 必须 industry 互不相同
- 保留 case 文本不动（业务描述合理）
- 尊重原 schema：{case,industry} 或 {case,name,value}
"""
import asyncio
import os
import json
from collections import defaultdict
from pathlib import Path

os.environ.setdefault(
    'MYSQL_URL',
    'mysql+aiomysql://user:password@db-host:3306/test',
)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text


# === 把 case 文本里的领域词映射到候选真实行业 ===
# 保留 case 文本（业务事实），只换 industry
INDUSTRY_BY_KEYWORD = [
    (['微调', '训练', '推理', '向量', 'RAG', 'Agent', '大模型', 'LLM', 'Embedding'], '人工智能'),
    (['病历', '随访', '诊断', '医院', '药物', '医疗'], '医疗'),
    (['信贷', '风控', '投研', '理财', '金融', '银行', '保险'], '金融'),
    (['教学', '题库', '学习', '教育'], '教育'),
    (['法规', '合同', '诉讼', '法律'], '法律'),
    (['制造', '工艺', '质检', '产线'], '制造'),
    (['政务', '审批', '公文'], '政务'),
    (['客服', '售后'], '客服'),
    (['电商', '导购', '商城', '订单'], '电商'),
    (['物流', '配送', '仓储'], '物流'),
    (['营销', '广告', '推广'], '营销'),
    (['设计', '海报', '素材', 'AIGC'], 'AIGC'),
    (['出行', '网约车', '驾驶', '导航'], '出行'),
    (['汽车', '车机'], '汽车'),
    (['机器人', '机器人训练', '具身'], '机器人'),
    (['游戏', 'NPC', '玩家'], '游戏'),
    (['文娱', '媒体', '视频', '剪辑', '新闻'], '文娱传媒'),
    (['硬件', '芯片', '嵌入式', 'GPU'], '硬件'),
    (['数据', 'BI', '看板', '指标'], '数据'),
    (['网络安全', '漏洞', '威胁'], '网络安全'),
    (['能源', '电网', '电力'], '能源'),
    (['农业', '农机', '种植'], '农业'),
    (['零售', '门店', '会员'], '零售'),
]


# 通用占位：每个 case 类型对应一个合理行业（避免「人工智能行业」陷阱）
FALLBACK_INDUSTRIES = ['互联网', '金融', '医疗', '教育', '制造', '企业服务', '电商', '法律']


def guess_industry(case_text: str) -> str:
    """根据 case 文本猜一个真实行业（而不是「人工智能行业」）"""
    for keywords, ind in INDUSTRY_BY_KEYWORD:
        for kw in keywords:
            if kw in case_text:
                # 命中关键词的行业若是「领域」类（人工智能/AIGC/...），跳过走兜底
                if ind in {'人工智能', 'AIGC', '数据', '硬件', '信息技术', '设计', '企业服务'}:
                    break
                return ind
    # 兜底：用 case 文本哈希散布到 8 个真实行业
    h = sum(ord(c) for c in case_text) % len(FALLBACK_INDUSTRIES)
    return FALLBACK_INDUSTRIES[h]


def is_domain_like(name: str) -> bool:
    """判断是不是「xx行业」形式（领域名而非真实行业）"""
    if not name:
        return True
    # 以「行业」结尾的都是领域名
    if name.endswith('行业'):
        return True
    # 已知领域词（非真实落地行业）
    domains = {'人工智能', 'AIGC', '信息技术', '数据', '硬件', '互联网', '企业服务', '设计'}
    return name in domains


def rewrite_scenarios(existing: list, position_industry: str, applicable_industries: list) -> list:
    """改写 scenarios：保留 case 文本，把 industry 字段换成真实行业，确保 3 互不相同。"""
    if not existing:
        return existing

    # 收集已用真实行业
    used = set()
    rewritten = []

    for sc in existing:
        new_sc = dict(sc)
        cur = sc.get('industry') or sc.get('name', '')

        if is_domain_like(cur):
            # 是领域名 → 猜个真实行业
            new_ind = guess_industry(sc.get('case', ''))
            # 避免重复
            tries = 0
            while new_ind in used and tries < len(FALLBACK_INDUSTRIES) + 2:
                # 已用 → 换一个
                idx = (FALLBACK_INDUSTRIES.index(new_ind) + 1) % len(FALLBACK_INDUSTRIES)
                new_ind = FALLBACK_INDUSTRIES[idx]
                tries += 1
        else:
            # 已经是真实行业（如 "医疗"），保留
            used.add(cur)

        rewritten.append(new_sc)

    return rewritten


async def main():
    eng = create_async_engine(os.environ['MYSQL_URL'])
    sql_lines = [
        '-- ============================================================',
        '-- industryScenarios 清理：把「xx行业」领域名替换为真实行业（金融/医疗/教育...）',
        '-- 同一岗位内 3 个 scenarios industry 必须互不相同',
        '-- ============================================================',
        '',
    ]
    updated = 0
    async with eng.begin() as conn:
        r = await conn.execute(text('''
            SELECT id, name, industry, applicable_industries, definition
            FROM zhiyin_positions
            WHERE definition IS NOT NULL
              AND JSON_LENGTH(definition, '$.industryScenarios') >= 1
        '''))
        rows = r.all()

    for row in rows:
        defn = json.loads(row.definition)
        existing = defn.get('industryScenarios', []) or []
        if not existing:
            continue

        applicable = row.applicable_industries or []
        if isinstance(applicable, str):
            applicable = json.loads(applicable)

        new_scenarios = rewrite_scenarios(
            existing=list(existing),
            position_industry=row.industry or '',
            applicable_industries=applicable,
        )

        # 检查是否真有变化
        if new_scenarios == existing:
            continue

        defn['industryScenarios'] = new_scenarios
        defn_json = json.dumps(defn, ensure_ascii=False).replace("'", "''")
        sql_lines.append(f'-- id={row.id} {row.name}')
        sql_lines.append(
            f"UPDATE `zhiyin_positions` SET `definition` = '{defn_json}' WHERE `id` = {row.id};"
        )
        sql_lines.append('')
        updated += 1

    out = Path('rewrite_scenarios.sql')
    out.write_text('\n'.join(sql_lines), encoding='utf-8')
    print(f'共 {updated} 个岗位的 scenarios 需要重写，已生成 {out}')


if __name__ == '__main__':
    asyncio.run(main())