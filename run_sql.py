from pathlib import Path
from contextlib import closing
import sqlite3
ROOT=Path(__file__).resolve().parent
with closing(sqlite3.connect(ROOT/'output/fin360_m3_final.sqlite')) as db:
    for line in (ROOT/'sql/queries.sql').read_text().split(';'):
        if not line.strip():continue
        print('\n'+line.strip());c=db.execute(line);print(' | '.join(x[0] for x in c.description));
        for row in c:print(' | '.join(str(x) for x in row))
