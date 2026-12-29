"""Deterministic questions: evidence, counts and explicit limits, not invented conclusions."""
import re
import unicodedata

def _plain(v):
    return "".join(c for c in unicodedata.normalize("NFKD",v.casefold()) if not unicodedata.combining(c))

_CANDIDATES={
    "decisions":("decidido","decidimos","acordado","acordo","confirmado","aprovado","aprovamos","agreed","decided","approved","confirmed"),
    "deadlines":("prazo","amanhã","sexta","até","deadline","due","tomorrow","until"),
    "tasks":("tarefa","responsável","faça","precisamos","enviar","entregar","task","action","assigned","send","deliver"),
}

def answer(archive,question,*,chat_id=None,sender=None,start=None,end=None,platform=None,language="pt"):
    text=str(question or "").strip()
    if not text or len(text)>500:raise ValueError("Enter a question up to 500 characters / Escreva uma pergunta até 500 caracteres.")
    pt=language=="pt"; f=dict(chat_id=chat_id,sender=sender,start=start,end=end,platform=platform); normalized=_plain(text)
    quoted=re.findall(r'["“”«»]([^"“”«»]+)["“”«»]',text)
    intent=""; evidence=[]; note=""; total=archive.count(**f)
    if quoted:
        phrase=quoted[0]
        intent="phrase"; evidence=archive.search(text=phrase,phrase=True,**f,limit=100)
        match_count=archive.count(text=phrase,phrase=True,**f)
        note=(f"{match_count} mensagens contêm a expressão pesquisada (correspondência de palavras)." if pt else f"{match_count} messages match the searched phrase (word matching).")
    elif re.search(r"\b(quantas|quantos|how many|count|contagem)\b",normalized):
        intent="count"; note=(f"{total} registos no âmbito seleccionado." if pt else f"{total} records in the selected scope.")
        evidence=archive.search(**f,limit=10)
    elif re.search(r"\b(resum[oea]|summary|summari[sz]e|panorama|overview)\b",normalized):
        intent="summary"; s=archive.stats(**f)
        lines=[(f"{s['count']} registos · {s['senders']} remetentes · {s['chats']} conversas." if pt else f"{s['count']} records · {s['senders']} senders · {s['chats']} chats.")]
        if s["first"]:lines.append(("Primeiro / último (UTC): " if pt else "First / latest (UTC): ")+s["first"][:19]+" / "+s["latest"][:19])
        if s["senders_top"]:lines.append(("Remetentes mais activos: " if pt else "Most active senders: ")+", ".join(f"{r['sender']} ({r['count']})" for r in s["senders_top"]))
        lines.append("Resumo estatístico, não resumo semântico." if pt else "Statistical summary, not a semantic summary.")
        note="\n".join(lines);evidence=archive.search(**f,limit=12)
    elif re.search(r"\b(ultim[ao]s?|recentes?|latest|recent)\b",normalized):
        intent="latest";evidence=archive.search(**f,limit=30)
        note=(f"Últimos {len(evidence)} registos, ordenados pela hora UTC." if pt else f"Latest {len(evidence)} records by UTC time.")
    else:
        for name,markers in {"decisions":("decis","acord","approv","agreed","decided"),"deadlines":("prazo","deadline","due date"),"tasks":("tarefa","respons","action","to do","task")}.items():
            if any(m in normalized for m in markers):intent=name;break
        if intent:
            rows={}
            for word in _CANDIDATES[intent]:
                for row in archive.search(text=word,**f,limit=100):rows[row["id"]]=row
            evidence=sorted(rows.values(),key=lambda r:(r["time_utc"],r["id"]),reverse=True)[:100]
            note=("Mensagens candidatas por palavras explícitas; confirme o contexto. Não é uma lista completa de compromissos." if pt else "Candidate messages based on explicit keywords; confirm context. Not a complete list of commitments.")
        else:
            intent="unsupported"
            note=("Não consigo determinar essa resposta com regras locais. Use uma expressão entre aspas, contagem, resumo, últimos registos, decisões, prazos ou tarefas." if pt else "Local rules cannot establish this answer. Use a quoted phrase, count, summary, latest records, decisions, deadlines or tasks.")
    return {"question":text,"intent":intent,"answer":note,"scope_count":total,"evidence":evidence,"evidence_count":len(evidence),
            "notice":"A resposta usa apenas o arquivo importado e cita mensagens exactas. A ausência de evidência não prova ausência na conversa." if pt else "Answer uses only the imported archive and cites exact messages. Absence of evidence does not prove absence in the conversation."}
