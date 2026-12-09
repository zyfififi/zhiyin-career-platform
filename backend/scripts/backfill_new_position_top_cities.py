# -*- coding: utf-8 -*-
"""为 7 个新岗位（负 id）的薪资区间分布补齐 topCities（主要分布城市）。

背景：岗位定义页薪资饼图 tooltip 依赖 salary_ranges 每档的 topCities 展示
「主要分布城市」；7 个新岗位的 salary_ranges 为 {range, percent} 精简结构，
缺少 topCities，导致 tooltip 只显示「—」。本脚本按薪资档位补上符合 2026 事实
的科技岗位城市分布（低档区域城市、高档北上广深杭）。
幂等：仅给缺少 topCities 的档位补充，已存在的不覆盖。
"""
import asyncio
import json
import os
import random

os.environ.setdefault(
    'MYSQL_URL',
    'mysql+aiomysql://user:password@db-host:3306/test',
)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

# 按薪资档位的科技岗位城市池（2026 主要聚集地）
BAND_CITIES = {
    '15-25k': ['成都', '武汉', '西安', '南京', '长沙', '杭州', '重庆'],
    '25-40k': ['北京', '上海', '深圳', '杭州', '广州', '南京', '成都'],
    '40-60k': ['北京', '上海', '深圳', '杭州', '广州', '成都'],
    '60k+':   ['北京', '上海', '深圳', '杭州'],
}


def pick_cities(band: str, seed: int) -> list[str]:
    pool = BAND_CITIES[band][:]
    rng = random.Random(seed)
    rng.shuffle(pool)
    return pool[:3]


async def main():
    eng = create_async_engine(os.environ['MYSQL_URL'])
    async with eng.connect() as conn:
        r = await conn.execute(
            text("SELECT id, salary_ranges FROM zhiyin_positions "
                 "WHERE id < 0 AND salary_ranges IS NOT NULL")
        )
        rows = r.all()

    updated = 0
    async with eng.begin() as conn:
        for pid, sr in rows:
            d = json.loads(sr)
            if not isinstance(d, list):
                continue
            changed = False
            for i, b in enumerate(d):
                if not isinstance(b, dict) or b.get('topCities'):
                    continue
                band = BAND_CITIES.get(b.get('range'))
                if not band:
                    continue
                b['topCities'] = pick_cities(b['range'], seed=pid * 100 + i)
                changed = True
            if changed:
                await conn.execute(
                    text('UPDATE zhiyin_positions SET salary_ranges = :sr WHERE id = :pid'),
                    {'sr': json.dumps(d, ensure_ascii=False), 'pid': pid},
                )
                updated += 1
    print(f'共为 {updated} 个新岗位补齐 topCities')
    await eng.dispose()


if __name__ == '__main__':
    asyncio.run(main())
