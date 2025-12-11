import asyncio
import asyncpg
import os

async def main():
    conn = await asyncpg.connect(
        host='localhost',
        port=5433,
        user='postgres',
        password='denue2025',
        database='denue2025'
    )
    print('--- cat_scian_sector (first 5) ---')
    rows = await conn.fetch('SELECT * FROM cat_scian_sector LIMIT 5')
    for r in rows:
        print(dict(r))
    print('--- cat_ent (states) count ---')
    rows = await conn.fetch('SELECT DISTINCT cve_ent, nom_ent FROM denue_establecimiento ORDER BY cve_ent LIMIT 10')
    for r in rows:
        print(dict(r))
    print('--- cat_municipios (first 10) ---')
    rows = await conn.fetch('SELECT DISTINCT cve_mun, nom_mun FROM denue_establecimiento ORDER BY cve_mun LIMIT 10')
    for r in rows:
        print(dict(r))
    await conn.close()

if __name__ == '__main__':
    asyncio.run(main())
