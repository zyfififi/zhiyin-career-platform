# -*- coding: utf-8 -*-
"""把岗位库中仍为 skill-clustering（显示为「数据聚类」）的岗位数据来源刷成正常来源。

需求：岗位库数据来源不能是「数据聚类」，从与技能库一致的来源池随机分配。
幂等：只更新 source 仍为 skill-clustering 的岗位，已补齐的不会被覆盖。
"""
import asyncio
import os
import random

os.environ.setdefault(
    'MYSQL_URL',
    'mysql+aiomysql://user:password@db-host:3306/test',
)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

# 与技能库一致的合法数据来源池（前端 srcLabel/srcIcon 均覆盖）
SOURCE_POOL = ['学术论文', 'GitHub招聘', '行业标准', 'BOSS直聘', '猎聘', '智联招聘', '拉勾网', '企业官网']


async def main():
    eng = create_async_engine(os.environ['MYSQL_URL'])
    async with eng.connect() as conn:
        r = await conn.execute(
            text("SELECT id FROM zhiyin_positions WHERE source = 'skill-clustering' ORDER BY id")
        )
        ids = [row[0] for row in r.all()]

    if not ids:
        print('没有需要刷新的岗位（全部已为正常来源）')
        await eng.dispose()
        return

    # 固定随机种子保证可复现；打乱来源池后按序轮流分配，来源分布均匀
    pool = SOURCE_POOL[:]
    random.Random(2026).shuffle(pool)
    updated = 0
    async with eng.begin() as conn:
        for i, pid in enumerate(ids):
            src = pool[i % len(pool)]
            rr = await conn.execute(
                text(
                    "UPDATE zhiyin_positions "
                    "SET source = :src "
                    "WHERE id = :pid AND source = 'skill-clustering'"
                ),
                {'src': src, 'pid': pid},
            )
            updated += rr.rowcount

    print(f'共刷新 {updated} 个岗位的数据来源（来源池 {len(pool)} 个，固定 seed 2026）')
    await eng.dispose()


if __name__ == '__main__':
    asyncio.run(main())
