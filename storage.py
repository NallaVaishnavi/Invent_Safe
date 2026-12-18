import sqlite3
from pathlib import Path
from datetime import datetime
DB=Path(__file__).parent/'data'/'inventsafe.db'
def conn():
    DB.parent.mkdir(exist_ok=True)
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute('CREATE TABLE IF NOT EXISTS ideas(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,description TEXT,created TEXT)'); c.commit(); return c
def save_idea(name,description):
    with conn() as c: c.execute('INSERT INTO ideas(name,description,created) VALUES(?,?,?)',(name,description,datetime.now().strftime('%Y-%m-%d %H:%M')))
def list_ideas():
    with conn() as c: return [dict(x) for x in c.execute('SELECT * FROM ideas ORDER BY id DESC').fetchall()]
def delete_idea(i):
    with conn() as c: c.execute('DELETE FROM ideas WHERE id=?',(i,))
