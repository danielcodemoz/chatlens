"""Bounded local imports. No network, credentials, media extraction or live scraping."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path, PurePosixPath
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import csv
import io
import json
import re
import zipfile

MAX_FILE=64*1024*1024
MAX_EXPANDED=32*1024*1024
MAX_MESSAGES=100_000
MAX_MESSAGE_BYTES=128*1024
MAX_ZIP_MEMBERS=5000

class ImportProblem(ValueError): pass
class AmbiguousDate(ImportProblem): pass

@dataclass(frozen=True)
class Event:
    platform: str
    chat_key: str
    chat_title: str
    sender: str
    text: str
    raw_time: str
    time_utc: str
    locator: str
    external_id: str|None=None
    kind: str="message"

@dataclass(frozen=True)
class ImportBatch:
    platform: str
    filename: str
    digest: str
    records: tuple[Event,...]
    ignored_media:int=0
    warnings:tuple[str,...]=()

def _check(value):
    if not isinstance(value,str): raise ImportProblem("Invalid text / Texto inválido.")
    if len(value.encode("utf-8"))>MAX_MESSAGE_BYTES: raise ImportProblem("Message exceeds 128 KB / Mensagem excede 128 KB.")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]",value):raise ImportProblem("Text contains unsupported control characters / Texto contém caracteres de controlo inválidos.")
    return value

def _name(value,fallback="Imported chat"):
    return str(value or fallback).strip().replace("\x00","�")[:240] or fallback

def _zone(value):
    if value in {"UTC","Z"}: return timezone.utc
    m=re.fullmatch(r"([+-])(\d{2}):(\d{2})",value or "")
    if m:
        h,minute=int(m[2]),int(m[3])
        if h>14 or minute>59 or (h==14 and minute): raise ImportProblem("Invalid time zone / Fuso inválido.")
        return timezone(timedelta(minutes=(1 if m[1]=="+" else -1)*(60*h+minute)))
    try: return ZoneInfo(value)
    except (ZoneInfoNotFoundError,TypeError,ValueError):
        raise ImportProblem("Unknown time zone; use IANA or +HH:MM / Fuso desconhecido; use IANA ou +HH:MM.") from None

def _localize(naive,zone):
    if naive.tzinfo is not None: return naive.astimezone(timezone.utc)
    a,b=naive.replace(tzinfo=zone,fold=0),naive.replace(tzinfo=zone,fold=1)
    if a.utcoffset()!=b.utcoffset(): raise AmbiguousDate("Ambiguous daylight-saving time; select precise UTC offset / Hora de Verão ambígua; indique desvio UTC.")
    return a.astimezone(timezone.utc)

def _utc(d): return d.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00","Z")

def _iso(value,zone):
    try:
        raw=str(value)
        if not re.search(r"[T ]\d{2}:\d{2}",raw):raise ValueError
        return _utc(_localize(datetime.fromisoformat(raw.replace("Z","+00:00")),zone))
    except (ValueError,TypeError,OverflowError): raise ImportProblem("Invalid or ambiguous ISO timestamp / Hora ISO inválida ou ambígua.") from None

def _epoch(value):
    try:
        number=Decimal(str(value))
        if not number.is_finite(): raise ValueError
        # Seconds are standard; some exports store milliseconds.
        if number.copy_abs()>=Decimal("100000000000"):
            number=number/Decimal(1000)
        return _utc(datetime(1970,1,1,tzinfo=timezone.utc)+timedelta(microseconds=int(number*1_000_000)))
    except (InvalidOperation,ValueError,TypeError,OverflowError): raise ImportProblem("Invalid Unix timestamp / Hora Unix inválida.") from None

_WA=re.compile(r"^\s*(?:\[(?P<d1>\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4}),?\s+(?P<t1>\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AaPp]\.?[Mm]\.?)?)\]\s*|(?P<d2>\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4}),?\s+(?P<t2>\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AaPp]\.?[Mm]\.?)?)\s+-\s+)(?P<body>.*)$")

def _wa_match(line):
    # Unicode whitespace in headers is accepted by the regex; never normalize message bodies.
    return _WA.match(line.lstrip("\ufeff\u200e\u200f\u202a\u202b\u202c"))

def _wa_order(headers,requested):
    if requested not in {"auto","DMY","MDY"}: raise ImportProblem("Choose DMY or MDY / Escolha DMY ou MDY.")
    evidence=set(); ambiguous=False
    for m in headers:
        a,b,c=re.split(r"[/.-]",m["d1"] or m["d2"])
        if len(a)==4: continue
        if int(a)>12 and int(b)<=12: evidence.add("DMY")
        elif int(b)>12 and int(a)<=12: evidence.add("MDY")
        elif int(a)!=int(b) and int(a)<=12 and int(b)<=12: ambiguous=True
    if requested!="auto": return requested
    if len(evidence)>1: raise AmbiguousDate("Mixed date order / Ordem de datas mista.")
    if evidence: return evidence.pop()
    if ambiguous: raise AmbiguousDate("Both day/month orders possible; choose DMY or MDY / Datas ambíguas; escolha DMY ou MDY.")
    return "DMY"

def _wa_time(m,order,tz):
    date,time=m["d1"] or m["d2"],m["t1"] or m["t2"]
    a,b,c=re.split(r"[/.-]",date)
    if len(a)==4: year,month,day=int(a),int(b),int(c)
    else:
        day,month=(int(a),int(b)) if order=="DMY" else (int(b),int(a))
        year=int(c)
        if year<100: year+=2000
    suffix=re.search(r"\s*([AaPp])\.?[Mm]\.?$",time)
    fields=list(map(int,(time[:suffix.start()] if suffix else time).strip().split(":")))
    hour,minute,second=fields[0],fields[1],fields[2] if len(fields)>2 else 0
    if suffix:
        if not 1<=hour<=12: raise ImportProblem("Invalid 12-hour timestamp / Hora inválida.")
        hour=hour%12+(12 if suffix[1].upper()=="P" else 0)
    try: dt=datetime(year,month,day,hour,minute,second)
    except ValueError: raise ImportProblem("Date does not match selected order / Data incompatível com a ordem escolhida.") from None
    return f"{date} {time}",_utc(_localize(dt,tz))

def whatsapp(text,chat,*,date_order="auto",zone="UTC",locator="TXT"):
    lines=text.splitlines(); headers=[m for line in lines if (m:=_wa_match(line))]
    if not headers: raise ImportProblem("No WhatsApp headers recognised / Sem cabeçalhos WhatsApp reconhecidos.")
    order=_wa_order(headers,date_order); tz=_zone(zone); chat=_name(chat); key=chat.casefold(); events=[]; current=None; skipped=0
    def append():
        if current is None: return
        raw,stamp,author,parts,line,kind=current
        events.append(Event("WhatsApp",key,chat,author,_check("\n".join(parts)),raw,stamp,f"{locator}:{line}",kind=kind))
        if len(events)>MAX_MESSAGES: raise ImportProblem("Message limit exceeded / Limite de mensagens excedido.")
    for no,line in enumerate(lines,1):
        m=_wa_match(line)
        if m:
            append(); raw,stamp=_wa_time(m,order,tz); body=m["body"]; author,sep,message=body.partition(": ")
            msg=bool(sep and author.strip() and len(author)<=240)
            current=[raw,stamp,_name(author,"Unknown sender") if msg else "System",[message if msg else body],no,"message" if msg else "system"]
        elif current is not None: current[3].append(line)
        elif line.strip(): skipped+=1
    append()
    return events,(f"Date order: {order}; zone: {zone}",)+((f"Skipped preamble: {skipped}",) if skipped else ())

def _telegram_text(value):
    if isinstance(value,str): return value
    if isinstance(value,list):
        return "".join(x if isinstance(x,str) else x.get("text","") if isinstance(x,dict) and isinstance(x.get("text"),str) else "" for x in value)
    return ""

def telegram(data,*,zone="UTC",locator="JSON"):
    if not isinstance(data,dict): raise ImportProblem("Invalid Telegram JSON / JSON Telegram inválido.")
    if isinstance(data.get("messages"),list): chats=[data]
    elif isinstance(data.get("chats"),dict) and isinstance(data["chats"].get("list"),list): chats=data["chats"]["list"]
    else: raise ImportProblem("Unsupported export structure / Estrutura Telegram não suportada.")
    tz=_zone(zone); events=[]
    for c in chats:
        if not isinstance(c,dict) or not isinstance(c.get("messages"),list): continue
        title=_name(c.get("name")); key=_name(c.get("id"),title.casefold())
        for idx,m in enumerate(c["messages"],1):
            if not isinstance(m,dict): raise ImportProblem("Invalid Telegram message / Mensagem Telegram inválida.")
            raw=str(m.get("date") or m.get("date_unixtime") or "")
            stamp=_epoch(m["date_unixtime"]) if m.get("date_unixtime") not in (None,"") else _iso(raw,tz)
            kind="system" if m.get("type")=="service" else "message"
            author=_name(m.get("from") or m.get("actor") or m.get("from_id"),"System" if kind=="system" else "Unknown sender")
            body=_telegram_text(m.get("text"))
            if not body and any(k in m for k in ("photo","file","media_type","sticker")): body="[Media not imported / Média não importado]"
            if not body and kind=="system": body="[Service event: "+_name(m.get("action"),"unspecified")+"]"
            if not body: continue
            ext=str(m["id"]) if m.get("id") is not None else None
            events.append(Event("Telegram",key,title,author,_check(body),raw,stamp,f"{locator}:{key}:{idx}",ext,kind))
            if len(events)>MAX_MESSAGES: raise ImportProblem("Message limit exceeded / Limite de mensagens excedido.")
    if not events: raise ImportProblem("No supported messages / Sem mensagens suportadas.")
    return events,("Telegram Unix timestamps take precedence over local dates.",)

def slack(data,title,*,locator="JSON",chat_key=None,users=None):
    if not isinstance(data,list): raise ImportProblem("Slack channel JSON must be an array / JSON Slack deve ser uma lista.")
    title=_name(title); key=_name(chat_key,title.casefold()); events=[]; users=users or {}
    for idx,m in enumerate(data,1):
        if not isinstance(m,dict): raise ImportProblem("Invalid Slack message / Mensagem Slack inválida.")
        if m.get("type","message")!="message" or m.get("subtype") in {"message_changed","message_deleted"}: continue
        if not m.get("ts"): raise ImportProblem("Slack message missing timestamp / Mensagem Slack sem hora.")
        stamp=_epoch(m["ts"]); uid=str(m.get("user") or m.get("bot_id") or m.get("username") or "Unknown sender")
        author=_name(users.get(uid,uid)); body=m.get("text") or ("[Media not imported / Média não importado]" if m.get("files") else "")
        if not body: continue
        events.append(Event("Slack",key,title,author,_check(body),str(m["ts"]),stamp,f"{locator}:{idx}",str(m["ts"])))
        if len(events)>MAX_MESSAGES: raise ImportProblem("Message limit exceeded / Limite de mensagens excedido.")
    return events,()

def teams_csv(text,*,zone="UTC",locator="CSV"):
    """User-created CSV, not a claim about native Teams export."""
    tz=_zone(zone); events=[]; reader=csv.DictReader(io.StringIO(text)); needed={"chat","sender","timestamp","text"}
    headers=[(name or "").strip() for name in (reader.fieldnames or [])]
    if not headers or not needed.issubset(headers): raise ImportProblem("Required CSV: chat,sender,timestamp,text (optional message_id) / Colunas CSV obrigatórias.")
    reader.fieldnames=headers
    for idx,m in enumerate(reader,2):
        row={(k or "").strip():(v.strip() if isinstance(v,str) and k!="text" else v) for k,v in m.items()}
        title=_name(row.get("chat")); raw=row.get("timestamp")
        if not raw or not row.get("sender") or row.get("text") is None: raise ImportProblem("Missing CSV field / Campo CSV em falta.")
        events.append(Event("Teams",title.casefold(),title,_name(row["sender"]),_check(row["text"]),raw,_iso(raw,tz),f"{locator}:{idx}",row.get("message_id") or None))
        if len(events)>MAX_MESSAGES: raise ImportProblem("Message limit exceeded / Limite de mensagens excedido.")
    if not events: raise ImportProblem("Empty CSV / CSV vazio.")
    return events,("User-created CSV; not native Teams history verification.",)

def _decode(data):
    try: return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        if data.startswith((b"\xff\xfe",b"\xfe\xff")):
            try: return data.decode("utf-16")
            except UnicodeDecodeError: pass
        raise ImportProblem("Only UTF-8 or BOM UTF-16 supported / Apenas UTF-8 ou UTF-16 com BOM.") from None

def _json(data):
    try: return json.loads(_decode(data))
    except (ValueError,TypeError,RecursionError): raise ImportProblem("Invalid JSON export / Exportação JSON inválida.") from None

def import_file(path,platform,*,title=None,date_order="auto",zone="UTC"):
    path=Path(path)
    try:
        size=path.stat().st_size
    except OSError:
        raise ImportProblem("File not found or unreadable / Ficheiro não encontrado ou ilegível.") from None
    if size>MAX_FILE: raise ImportProblem("File exceeds 64 MB / Ficheiro excede 64 MB.")
    try:
        data=path.read_bytes()
    except OSError:
        raise ImportProblem("File not found or unreadable / Ficheiro não encontrado ou ilegível.") from None
    if len(data)>MAX_FILE: raise ImportProblem("File exceeds 64 MB / Ficheiro excede 64 MB.")
    digest=sha256(data).hexdigest(); ext=path.suffix.lower(); ignored=0; warnings=(); records=[]
    title=title or _name(re.sub(r"^(WhatsApp Chat with |Conversa do WhatsApp com )","",path.stem,flags=re.I))
    if ext==".zip":
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                all_members=z.infolist()
                if len(all_members)>MAX_ZIP_MEMBERS: raise ImportProblem("Too many ZIP entries / ZIP com demasiadas entradas.")
                members=[m for m in all_members if not m.is_dir()]
                if any(m.flag_bits&1 for m in members): raise ImportProblem("Encrypted ZIP unsupported / ZIP cifrado não suportado.")
                if len({m.filename for m in members})!=len(members): raise ImportProblem("Duplicate ZIP entries / Entradas ZIP duplicadas.")
                if platform=="WhatsApp":
                    chosen=[m for m in members if m.filename.lower().endswith(".txt")]
                    if len(chosen)!=1: raise ImportProblem("WhatsApp ZIP must have exactly one TXT / ZIP WhatsApp deve ter um TXT.")
                    selected=chosen[0]; ignored=len(members)-1
                    if selected.file_size>MAX_EXPANDED: raise ImportProblem("Expanded TXT exceeds 32 MB / TXT excede 32 MB.")
                    raw=z.read(selected)
                    if len(raw)>MAX_EXPANDED: raise ImportProblem("Expanded TXT exceeds 32 MB / TXT excede 32 MB.")
                    records,warnings=whatsapp(_decode(raw),title,date_order=date_order,zone=zone,locator=selected.filename)
                elif platform=="Slack":
                    chosen=[m for m in members if re.fullmatch(r"[^/]+/\d{4}-\d{2}-\d{2}\.json",m.filename)]
                    meta=[m for m in members if m.filename in {"users.json","channels.json"}]
                    if not chosen: raise ImportProblem("No Slack channel date JSON / ZIP sem JSON diário Slack.")
                    if sum(m.file_size for m in chosen+meta)>MAX_EXPANDED: raise ImportProblem("Expanded JSON exceeds 32 MB / JSON excede 32 MB.")
                    users={}; channels={}; expanded=0
                    for m in meta:
                        raw=z.read(m); expanded+=len(raw)
                        if expanded>MAX_EXPANDED: raise ImportProblem("Expanded JSON exceeds 32 MB / JSON excede 32 MB.")
                        values=_json(raw)
                        if not isinstance(values,list): continue
                        for item in values:
                            if not isinstance(item,dict) or not item.get("id"): continue
                            if m.filename=="users.json": users[str(item["id"])]=_name(item.get("real_name") or item.get("name"),str(item["id"]))
                            elif item.get("name"): channels[str(item["name"])]=str(item["id"])
                    for m in sorted(chosen,key=lambda m:m.filename):
                        channel=PurePosixPath(m.filename).parts[0]
                        raw=z.read(m); expanded+=len(raw)
                        if expanded>MAX_EXPANDED: raise ImportProblem("Expanded JSON exceeds 32 MB / JSON excede 32 MB.")
                        entries,_=slack(_json(raw),channel,locator=m.filename,chat_key=channels.get(channel),users=users)
                        records.extend(entries)
                        if len(records)>MAX_MESSAGES: raise ImportProblem("Message limit exceeded / Limite de mensagens excedido.")
                    ignored=len(members)-len(chosen)-len(meta)
                else: raise ImportProblem("ZIP supports WhatsApp or Slack only / ZIP disponível para WhatsApp ou Slack.")
        except (zipfile.BadZipFile,RuntimeError,NotImplementedError): raise ImportProblem("Unreadable ZIP / ZIP ilegível.") from None
    else:
        if len(data)>MAX_EXPANDED: raise ImportProblem("Text export exceeds 32 MB / Exportação excede 32 MB.")
        if platform=="WhatsApp" and ext==".txt": records,warnings=whatsapp(_decode(data),title,date_order=date_order,zone=zone)
        elif platform=="Telegram" and ext==".json": records,warnings=telegram(_json(data),zone=zone)
        elif platform=="Slack" and ext==".json": records,warnings=slack(_json(data),title)
        elif platform=="Teams" and ext==".csv": records,warnings=teams_csv(_decode(data),zone=zone)
        else: raise ImportProblem("File format does not match source / Formato não corresponde à fonte.")
    if not records: raise ImportProblem("No supported messages / Sem mensagens suportadas.")
    return ImportBatch(platform,path.name,digest,tuple(records),ignored,warnings)
