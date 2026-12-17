import sqlite3,json
from .engine import canonical,digest
class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path); self.db.execute('CREATE TABLE IF NOT EXISTS runs (hash TEXT PRIMARY KEY, status TEXT NOT NULL, report TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP)')
    def put(self,r):
        raw=dict(r); h=raw.pop('sha256');
        if digest(raw)!=h: raise ValueError('Integridade inválida')
        with self.db:self.db.execute('INSERT OR IGNORE INTO runs(hash,status,report) VALUES(?,?,?)',(h,r['status'],canonical(r)))
        return h
    def list(self):return self.db.execute('SELECT hash,status,created FROM runs ORDER BY created DESC,hash').fetchall()
    def get(self,h):
        row=self.db.execute('SELECT report FROM runs WHERE hash=?',(h,)).fetchone(); return json.loads(row[0]) if row else None
    def close(self):self.db.close()
