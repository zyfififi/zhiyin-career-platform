# -*- coding: utf-8 -*-
"""为缺「岗位价值」的行业应用场景补齐 value 字段。

背景：7 个新岗位（负 id）的 industryScenarios 为 {case, industry} 结构，
缺少 value，导致岗位定义页卡片正面「岗位价值」为空。其余 78 个岗位的 value
文案为「借助 AI 能力在{行业}场景落地，提升效率与体验」，这里用同款文案补齐，
保证卡片风格统一。幂等：仅给缺 value 的场景补，已有值不覆盖。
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


def value_for(ind: str) -> str:
    return f'借助 AI 能力在{ind}场景落地，提升效率与体验'


async def main():
    eng = create_async_engine(os.environ['MYSQL_URL'])
    async with eng.connect() as conn:
        r = await conn.execute(text(
            "SELECT id, definition FROM zhiyin_positions WHERE definition IS NOT NULL ORDER BY id"
        ))
        rows = r.all()

    updated_positions = 0
    updated_scenarios = 0
    async with eng.begin() as conn:
        for pid, defn in rows:
            d = json.loads(defn)
            scs = d.get('industryScenarios') or []
            changed = False
            for sc in scs:
                if sc.get('value'):
                    continue
                ind = sc.get('industry') or sc.get('name', '').replace('行业', '')
                sc['value'] = value_for(ind)
                changed = True
                updated_scenarios += 1
            if changed:
                await conn.execute(
                    text('UPDATE zhiyin_positions SET definition = :d WHERE id = :pid'),
                    {'d': json.dumps(d, ensure_ascii=False), 'pid': pid},
                )
                updated_positions += 1
    print(f'共补齐 {updated_positions} 个岗位 / {updated_scenarios} 个场景的岗位价值')
    await eng.dispose()


if __name__ == '__main__':
    asyncio.run(main())
