import os
os.environ["MYSQL_URL"]="mysql+aiomysql://user:password@db-host:3306/test"
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
import asyncio, json

async def main():
    eng = create_async_engine(os.environ["MYSQL_URL"])
    async with eng.begin() as conn:
        r = await conn.execute(text("SELECT id, name, definition FROM zhiyin_positions WHERE id IN (-1,-2,-3,-4,-5,-6,-7) ORDER BY id"))
        for row in r:
            print(f"=== id={row.id} {row.name} ===")
            defn = row.definition
            if defn:
                print(json.dumps(defn, ensure_ascii=False, indent=2)[:800])
            print()
    await eng.dispose()
asyncio.run(main())
