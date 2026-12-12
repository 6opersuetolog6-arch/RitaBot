import aiosqlite, json
from datetime import datetime, date
from zoneinfo import ZoneInfo
from pathlib import Path
from config import config

DB=config.database_path
SCHEMA='''
CREATE TABLE IF NOT EXISTS sent(id INTEGER PRIMARY KEY AUTOINCREMENT, recipient INTEGER, kind TEXT, text TEXT, normalized TEXT, fingerprint TEXT, sent_at TEXT, source TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS ux_sent_fingerprint ON sent(fingerprint);
CREATE TABLE IF NOT EXISTS photos(id INTEGER PRIMARY KEY AUTOINCREMENT, url TEXT UNIQUE, used_at TEXT);
CREATE TABLE IF NOT EXISTS schedules(id INTEGER PRIMARY KEY AUTOINCREMENT, send_at TEXT UNIQUE, kind TEXT, payload TEXT, status TEXT DEFAULT 'pending');
CREATE TABLE IF NOT EXISTS memories(id INTEGER PRIMARY KEY AUTOINCREMENT, event_date TEXT, title TEXT, description TEXT, photo_id TEXT, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS opened_reasons(number INTEGER PRIMARY KEY, opened_at TEXT);
CREATE TABLE IF NOT EXISTS opened_notes(note_id INTEGER PRIMARY KEY, opened_at TEXT);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS postcards(id INTEGER PRIMARY KEY AUTOINCREMENT, path TEXT, text TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS moods(id INTEGER PRIMARY KEY AUTOINCREMENT, mood TEXT, created_at TEXT);
'''
async def init_db():
 async with aiosqlite.connect(DB) as db:
  await db.executescript(SCHEMA); await db.commit()
def normalize(s): return ' '.join(''.join(c.lower() if c.isalnum() else ' ' for c in s).split())
async def was_sent(text):
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute('SELECT 1 FROM sent WHERE normalized=?',(normalize(text),)); return await cur.fetchone() is not None
async def record_sent(recipient,kind,text,source='auto'):
 import hashlib
 norm=normalize(text); fp=hashlib.sha256((str(recipient)+':'+norm).encode()).hexdigest()
 async with aiosqlite.connect(DB) as db:
  await db.execute('INSERT OR IGNORE INTO sent(recipient,kind,text,normalized,fingerprint,sent_at,source) VALUES(?,?,?,?,?,?,?)',(recipient,kind,text,norm,fp,datetime.now(ZoneInfo(config.timezone)).isoformat(),source)); await db.commit()
async def get_history(limit=30):
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute('SELECT kind,text,sent_at,source FROM sent ORDER BY id DESC LIMIT ?',(limit,)); return await cur.fetchall()
async def count_today():
 today=datetime.now(ZoneInfo(config.timezone)).date().isoformat()
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute("SELECT COUNT(*) FROM sent WHERE source='auto' AND substr(sent_at,1,10)=?",(today,)); return (await cur.fetchone())[0]
async def get_setting(k,default=None):
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute('SELECT value FROM settings WHERE key=?',(k,)); row=await cur.fetchone(); return row[0] if row else default
async def set_setting(k,v):
 async with aiosqlite.connect(DB) as db: await db.execute('INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)',(k,str(v))); await db.commit()
async def save_schedule(items):
 async with aiosqlite.connect(DB) as db:
  await db.execute("DELETE FROM schedules WHERE status='pending'")
  for dt,kind,payload in items: await db.execute('INSERT OR IGNORE INTO schedules(send_at,kind,payload) VALUES(?,?,?)',(dt.isoformat(),kind,json.dumps(payload,ensure_ascii=False)))
  await db.commit()
async def pending_schedule():
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute("SELECT id,send_at,kind,payload FROM schedules WHERE status='pending' ORDER BY send_at"); return await cur.fetchall()
async def mark_schedule(i,status='sent'):
 async with aiosqlite.connect(DB) as db: await db.execute('UPDATE schedules SET status=? WHERE id=?',(status,i)); await db.commit()
async def add_memory(d,t,desc,photo=''):
 async with aiosqlite.connect(DB) as db: await db.execute('INSERT INTO memories(event_date,title,description,photo_id) VALUES(?,?,?,?)',(d,t,desc,photo)); await db.commit()
async def list_memories():
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute('SELECT id,event_date,title,description,photo_id FROM memories WHERE active=1 ORDER BY event_date'); return await cur.fetchall()
async def open_reason(n):
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute('SELECT 1 FROM opened_reasons WHERE number=?',(n,));
  if await cur.fetchone(): return False
  await db.execute('INSERT INTO opened_reasons(number,opened_at) VALUES(?,?)',(n,datetime.now().isoformat())); await db.commit(); return True
async def opened_reason_numbers():
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute('SELECT number FROM opened_reasons'); return {r[0] for r in await cur.fetchall()}
async def use_photo(url):
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute('SELECT 1 FROM photos WHERE url=?',(url,));
  if await cur.fetchone(): return False
  await db.execute('INSERT INTO photos(url,used_at) VALUES(?,?)',(url,datetime.now().isoformat())); await db.commit(); return True
async def stats():
 async with aiosqlite.connect(DB) as db:
  out={}
  for key,sql in [('sent','SELECT COUNT(*) FROM sent'),('auto','SELECT COUNT(*) FROM sent WHERE source="auto"'),('memories','SELECT COUNT(*) FROM memories'),('reasons','SELECT COUNT(*) FROM opened_reasons')]:
   cur=await db.execute(sql); out[key]=(await cur.fetchone())[0]
  return out

async def open_note(note_id):
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute('SELECT 1 FROM opened_notes WHERE note_id=?',(note_id,))
  if await cur.fetchone(): return False
  await db.execute('INSERT INTO opened_notes(note_id,opened_at) VALUES(?,?)',(note_id,datetime.now(ZoneInfo(config.timezone)).isoformat())); await db.commit(); return True
async def opened_note_ids():
 async with aiosqlite.connect(DB) as db:
  cur=await db.execute('SELECT note_id FROM opened_notes'); return {r[0] for r in await cur.fetchall()}
