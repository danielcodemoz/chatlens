"""SQLite local archive with FTS5 and per-record provenance."""
from __future__ import annotations
from collections import defaultdict
from contextlib import contextmanager
from datetime import date, datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import re
import sqlite3
from .importers import ImportBatch

SCHEMA="""
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS chats(
  id INTEGER PRIMARY KEY, platform TEXT NOT NULL, chat_key TEXT NOT NULL, title TEXT NOT NULL,
  UNIQUE(platform,chat_key));
CREATE TABLE IF NOT EXISTS sources(
  id INTEGER PRIMARY KEY, platform TEXT NOT NULL, filename TEXT NOT NULL, digest TEXT NOT NULL,
  imported_utc TEXT NOT NULL, warnings TEXT NOT NULL, ignored_media INTEGER NOT NULL,
  UNIQUE(platform,digest));
CREATE TABLE IF NOT EXISTS messages(
  id INTEGER PRIMARY KEY, chat_id INTEGER NOT NULL REFERENCES chats(id), fingerprint TEXT NOT NULL,
  external_id TEXT, sender TEXT NOT NULL, body TEXT NOT NULL, raw_time TEXT NOT NULL,
  time_utc TEXT NOT NULL, kind TEXT NOT NULL, UNIQUE(chat_id,fingerprint));
CREATE UNIQUE INDEX IF NOT EXISTS message_external ON messages(chat_id,external_id) WHERE external_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_message_time ON messages(chat_id,time_utc,id);
CREATE TABLE IF NOT EXISTS provenance(
  message_id INTEGER NOT NULL REFERENCES messages(id), source_id INTEGER NOT NULL REFERENCES sources(id),
  locator TEXT NOT NULL, UNIQUE(message_id,source_id,locator));
CREATE INDEX IF NOT EXISTS idx_provenance_msg ON provenance(message_id);
CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(sender,body, tokenize='unicode61 remove_diacritics 2');
"""

def _digest(values):
    return sha256(json.dumps(values,ensure_ascii=False,separators=(",",":")).encode("utf-8")).hexdigest()

def _day(v):
    if not v: return None
    try: return date.fromisoformat(v).isoformat()
    except ValueError: raise ValueError("Use YYYY-MM-DD / Use AAAA-MM-DD.") from None

def _fts(text,phrase=False):
    terms=re.findall(r"[^\W_]+",text or "",re.UNICODE)
    if len(terms)>30:raise ValueError("Search supports up to 30 terms / Pesquisa limitada a 30 termos.")
    if not terms: return None
    if phrase:return '"'+ " ".join(terms)+'"'
    return " AND ".join('"'+t+'"' for t in terms)

_SELECT="""SELECT m.id,c.platform,c.title AS chat,m.sender,m.body,m.raw_time,m.time_utc,m.kind,
 (SELECT s.filename FROM sources s JOIN provenance p ON p.source_id=s.id WHERE p.message_id=m.id ORDER BY s.id,p.locator LIMIT 1) AS source,
 (SELECT s.digest FROM sources s JOIN provenance p ON p.source_id=s.id WHERE p.message_id=m.id ORDER BY s.id,p.locator LIMIT 1) AS source_digest,
 (SELECT p.locator FROM provenance p WHERE p.message_id=m.id ORDER BY p.source_id,p.locator LIMIT 1) AS locator,
 (SELECT COUNT(*) FROM provenance p WHERE p.message_id=m.id) AS source_count
 FROM messages m JOIN chats c ON c.id=m.chat_id"""

class Archive:
    def __init__(self,path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with self._connect() as c: c.executescript(SCHEMA)

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.path, timeout=20)
        try:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys=ON")
            with connection:
                yield connection
        finally:
            connection.close()

    def import_batch(self,batch:ImportBatch):
        counts={"imported":0,"duplicates":0,"conflicts":0,"source_already_imported":False}
        with self._connect() as c:
            c.execute("BEGIN IMMEDIATE")
            exists=c.execute("SELECT id FROM sources WHERE platform=? AND digest=?",(batch.platform,batch.digest)).fetchone()
            if exists:
                counts.update(source_already_imported=True,duplicates=len(batch.records)); return counts
            source=c.execute("INSERT INTO sources(platform,filename,digest,imported_utc,warnings,ignored_media) VALUES (?,?,?,?,?,?)",
                (batch.platform,batch.filename,batch.digest,datetime.now(timezone.utc).isoformat(),json.dumps(batch.warnings),batch.ignored_media)).lastrowid
            groups={}; occurrences=defaultdict(int)
            for e in batch.records:
                group=(e.platform,e.chat_key)
                if group not in groups:
                    c.execute("INSERT OR IGNORE INTO chats(platform,chat_key,title) VALUES (?,?,?)",(e.platform,e.chat_key,e.chat_title))
                    groups[group]=c.execute("SELECT id FROM chats WHERE platform=? AND chat_key=?",group).fetchone()[0]
                cid=groups[group]
                if e.external_id is not None:
                    fp=_digest(("external",e.external_id))
                    existing=c.execute("SELECT id,body,sender,time_utc FROM messages WHERE chat_id=? AND external_id=?",(cid,e.external_id)).fetchone()
                    if existing and (existing["body"],existing["time_utc"],existing["sender"])!=(e.text,e.time_utc,e.sender):
                        # Do not overwrite historical evidence or assert that a changed record is identical.
                        counts["conflicts"]+=1; continue
                else:
                    signature=(cid,e.time_utc,e.sender,e.text,e.kind)
                    occurrences[signature]+=1
                    fp=_digest(("no-id",e.time_utc,e.sender,e.text,e.kind,occurrences[signature]))
                    existing=c.execute("SELECT id,body,sender,time_utc FROM messages WHERE chat_id=? AND fingerprint=?",(cid,fp)).fetchone()
                if existing:
                    mid=existing["id"]; counts["duplicates"]+=1
                else:
                    mid=c.execute("INSERT INTO messages(chat_id,fingerprint,external_id,sender,body,raw_time,time_utc,kind) VALUES (?,?,?,?,?,?,?,?)",
                        (cid,fp,e.external_id,e.sender,e.text,e.raw_time,e.time_utc,e.kind)).lastrowid
                    c.execute("INSERT INTO messages_fts(rowid,sender,body) VALUES (?,?,?)",(mid,e.sender,e.text))
                    counts["imported"]+=1
                c.execute("INSERT OR IGNORE INTO provenance(message_id,source_id,locator) VALUES (?,?,?)",(mid,source,e.locator))
        return counts

    def chats(self):
        with self._connect() as c:
            return [dict(r) for r in c.execute("""SELECT c.id,c.platform,c.title,count(m.id) AS count,MAX(m.time_utc) AS latest
              FROM chats c LEFT JOIN messages m ON m.chat_id=c.id GROUP BY c.id ORDER BY latest DESC,c.id""")]

    def sources(self):
        with self._connect() as c:
            return [dict(r) for r in c.execute("SELECT platform,filename,digest,imported_utc,warnings,ignored_media FROM sources ORDER BY id DESC")]

    def _scope(self,chat_id=None,sender=None,start=None,end=None,platform=None,text="",phrase=False):
        where=[]; params=[]
        if chat_id is not None:
            where.append("m.chat_id=?");params.append(int(chat_id))
        if sender:
            # Exact matching is explicit, not a guessed identity merge.
            where.append("m.sender=?");params.append(str(sender))
        if platform:
            where.append("c.platform=?");params.append(platform)
        lo,hi=_day(start),_day(end)
        if lo and hi and lo>hi: raise ValueError("Date range reversed / Intervalo de datas invertido.")
        if lo:where.append("m.time_utc>=?");params.append(lo+"T00:00:00.000000Z")
        if hi:where.append("substr(m.time_utc,1,10)<=?");params.append(hi)
        if text:
            q=_fts(text,phrase)
            if not q:where.append("0=1")
            else:where.append("m.id IN (SELECT rowid FROM messages_fts WHERE messages_fts MATCH ?)");params.append(q)
        return (" WHERE "+" AND ".join(where)) if where else "",params

    def search(self,*,text="",chat_id=None,sender=None,start=None,end=None,platform=None,phrase=False,limit=100,offset=0,ascending=False):
        where,params=self._scope(chat_id,sender,start,end,platform,text,phrase)
        direction="ASC" if ascending else "DESC"
        limit=max(1,min(200,int(limit))); offset=max(0,int(offset))
        with self._connect() as c:
            return [dict(r) for r in c.execute(_SELECT+where+f" ORDER BY m.time_utc {direction},m.id {direction} LIMIT ? OFFSET ?",params+[limit,offset])]

    def count(self,**filters):
        where,params=self._scope(**filters)
        with self._connect() as c:return c.execute("SELECT COUNT(*) FROM messages m JOIN chats c ON c.id=m.chat_id"+where,params).fetchone()[0]

    def stats(self,**filters):
        where,params=self._scope(**filters)
        q=" FROM messages m JOIN chats c ON c.id=m.chat_id"+where
        with self._connect() as c:
            row=dict(c.execute("SELECT COUNT(*) AS count,COUNT(DISTINCT m.sender) AS senders,COUNT(DISTINCT m.chat_id) AS chats,MIN(m.time_utc) AS first,MAX(m.time_utc) AS latest"+q,params).fetchone())
            row["senders_top"]=[dict(r) for r in c.execute("SELECT m.sender,COUNT(*) AS count"+q+" GROUP BY m.sender ORDER BY count DESC,m.sender LIMIT 8",params)]
            return row

    def activity(self,*,chat_id=None,sender=None,start=None,end=None,platform=None,text="",phrase=False,limit=14):
        where,params=self._scope(chat_id,sender,start,end,platform,text,phrase)
        limit=max(1,min(60,int(limit)))
        with self._connect() as c:
            return [dict(r) for r in c.execute("SELECT substr(m.time_utc,1,10) AS day,COUNT(*) AS count FROM messages m JOIN chats c ON c.id=m.chat_id"+where+" GROUP BY day ORDER BY day DESC LIMIT ?",params+[limit])]

    def senders(self,chat_id=None):
        where,params=self._scope(chat_id=chat_id)
        with self._connect() as c:return [x[0] for x in c.execute("SELECT DISTINCT m.sender FROM messages m JOIN chats c ON c.id=m.chat_id"+where+" ORDER BY m.sender",params)]

    def by_ids(self,ids):
        ids=list(dict.fromkeys(int(i) for i in ids))[:100]
        if not ids:return []
        with self._connect() as c:
            rows={r["id"]:dict(r) for r in c.execute(_SELECT+" WHERE m.id IN ("+",".join("?" for _ in ids)+")",ids)}
        return [rows[i] for i in ids if i in rows]
