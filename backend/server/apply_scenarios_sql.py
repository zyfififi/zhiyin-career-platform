# -*- coding: utf-8 -*-
"""逐条执行 insert_scenarios.sql 里的 UPDATE（拆分单条防止 MySQL 单语句长度问题）"""
import asyncio
import os
import re

os.environ.setdefault(
    'MYSQL_URL',
    'mysql+aiomysql://user:password@db-host:3306/test',
)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text


async def main():
    sql_text = open('insert_scenarios.sql', encoding='utf-8').read()

    # 按行扫描，提取从 "UPDATE " 到 ";" 的整段
    updates = []
    cur = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.startswith('--') or not stripped:
            continue
        cur.append(line)
        if stripped.endswith(';'):
            stmt = '\n'.join(cur).strip()
            if stmt.upper().startswith('UPDATE'):
                updates.append(stmt)
            cur = []
    print(f'共 {len(updates)} 条 UPDATE')

    eng = create_async_engine(os.environ['MYSQL_URL'])
    ok = 0
    fail = 0
    async with eng.begin() as conn:
        for stmt in updates:
            try:
                await conn.execute(text(stmt))
                ok += 1
            except Exception as e:
                fail += 1
                print(f'  ✗ 失败: {str(e)[:120]}')
    print(f'\n成功 {ok} / 失败 {fail}')
    await eng.dispose()


asyncio.run(main())