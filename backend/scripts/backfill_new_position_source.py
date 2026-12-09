# -*- coding: utf-8 -*-
"""为 7 个新岗位（负 id、skill-clustering 聚类生成）补齐数据来源与更新时间。

需求：岗位库中这 7 个新岗位的数据来源不能是「数据聚类」，改从与技能库一致的
来源池里分配；更新时间按今天（UTC+8）写入。幂等：只更新 source 仍为
skill-clustering 的负 id 岗位，重复执行不会覆盖已补齐的来源。
"""
import asyncio
import os
from datetime import datetime, timedelta, timezone

os.environ.setdefault(
    'MYSQL_URL',
    'mysql+aiomysql://user:password@db-host:3306/test',
)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

# 与技能库一致的合法数据来源池（前端 srcLabel/srcIcon 均覆盖）
SOURCE_POOL = ['学术论文', 'GitHub招聘', '行业标准', 'BOSS直聘', '猎聘', '智联招聘', '拉勾网', '企业官网']

# 7 个新岗位的固定分配（8 取 7，各不相同，可自行调整）
ASSIGN = {
    -7: '学术论文',   # AI 数据合成工程师
    -6: 'GitHub招聘', # 行业大模型落地工程师
    -5: '行业标准',   # 数字人研发工程师
    -4: 'BOSS直聘',   # AI 安全对齐工程师
    -3: '猎聘',       # LLM 推理服务工程师
    -2: '智联招聘',   # 企业知识库 RAG 架构师
    -1: '拉勾网',     # AI Agent 应用架构师
}


async def main():
    eng = create_async_engine(os.environ['MYSQL_URL'])
    today = (datetime.now(timezone.utc) + timedelta(hours=8)).strftime('%Y-%m-%d %H:%M:%S')
    updated = 0
    async with eng.begin() as conn:
        for pid, source in sorted(ASSIGN.items()):
            r = await conn.execute(
                text(
                    "UPDATE zhiyin_positions "
                    "SET source = :src, updated_at = :ua "
                    "WHERE id = :pid AND source = 'skill-clustering'"
                ),
                {'src': source, 'ua': today, 'pid': pid},
            )
            updated += r.rowcount
    print(f'更新时间基准（UTC+8）：{today}')
    print(f'共更新 {updated} 个新岗位的数据来源与更新时间')
    await eng.dispose()


if __name__ == '__main__':
    asyncio.run(main())
