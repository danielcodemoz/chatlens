"""Visible, foreground, user-stepped read-only visual review.

The only real adapter is the imported ChatLens archive. External chat apps are
not controlled nor watched. A synthetic fixture demonstrates the interaction.
"""
from dataclasses import dataclass
from datetime import date
from .query import answer

DEMO_ROWS=(
    {"id":1,"platform":"WhatsApp Web (demo)","chat":"Equipa fictícia","sender":"Ana (demo)","body":"Confirmamos a reunião para sexta-feira.","raw_time":"09/12/2026 10:00","time_utc":"2026-12-09T08:00:00.000000Z","source":"Synthetic demonstration","locator":"fixture:1"},
    {"id":2,"platform":"WhatsApp Web (demo)","chat":"Equipa fictícia","sender":"Rui (demo)","body":"Vou enviar o relatório antes da reunião.","raw_time":"09/12/2026 10:01","time_utc":"2026-12-09T08:01:00.000000Z","source":"Synthetic demonstration","locator":"fixture:2"},
    {"id":3,"platform":"WhatsApp Web (demo)","chat":"Equipa fictícia","sender":"Ana (demo)","body":"Obrigada. O prazo fica confirmado.","raw_time":"09/12/2026 10:02","time_utc":"2026-12-09T08:02:00.000000Z","source":"Synthetic demonstration","locator":"fixture:3"},
)

class VisualProblem(ValueError): pass

@dataclass
class VisualSession:
    archive: object
    state:str="stopped"
    adapter:str=""
    chat_id:int|None=None
    chat_title:str=""
    task:str=""
    phrase:str=""
    start_date:str=""
    end_date:str=""
    action:str="idle"
    rows:list=None
    steps:int=0
    def __post_init__(self): self.rows=[]
    def start(self,adapter,chat_id,task,*,phrase="",start="",end="",confirm=False):
        if confirm is not True:raise VisualProblem("Confirm scope / Confirme o âmbito.")
        if adapter not in {"archive","demo"} or task not in {"latest","phrase","decisions","deadlines","tasks"}:raise VisualProblem("Unsupported adapter or task / Adaptador ou tarefa não suportados.")
        if task=="phrase" and not phrase.strip():raise VisualProblem("Enter a search phrase / Indique uma expressão.")
        try:
            start=date.fromisoformat(start).isoformat() if start else ""
            end=date.fromisoformat(end).isoformat() if end else ""
            if start and end and start>end:raise ValueError
        except ValueError:raise VisualProblem("Use valid UTC dates YYYY-MM-DD / Use datas UTC válidas AAAA-MM-DD.") from None
        if adapter=="archive":
            chats={c["id"]:c for c in self.archive.chats()}
            if chat_id not in chats:raise VisualProblem("Select a single imported chat / Seleccione uma conversa importada.")
            title=chats[chat_id]["title"]
        else:chat_id=None;title="Synthetic example / Exemplo sintético"
        self.state="active";self.adapter=adapter;self.chat_id=chat_id;self.chat_title=title;self.task=task;self.phrase=phrase[:200];self.start_date=start;self.end_date=end;self.rows=[];self.steps=0;self.action="ready"
    def step(self,*,foreground=False):
        if self.state!="active" or foreground is not True:raise VisualProblem("Review must be active and visible / A revisão deve estar activa e visível.")
        if self.steps>=5:raise VisualProblem("Step limit reached; start another scoped task / Limite atingido; inicie nova tarefa.")
        if self.adapter=="archive":
            if self.task in {"decisions","deadlines","tasks"}:
                phrase={"decisions":"decisions","deadlines":"deadlines","tasks":"tasks"}[self.task]
                rows=answer(self.archive,phrase,chat_id=self.chat_id,start=self.start_date,end=self.end_date,language="en")["evidence"]
                self.rows=rows[20*self.steps:20*(self.steps+1)]
            else:
                self.rows=self.archive.search(chat_id=self.chat_id,start=self.start_date,end=self.end_date,text=self.phrase if self.task=="phrase" else "",phrase=self.task=="phrase",limit=20,offset=20*self.steps)
        elif self.adapter=="demo":
            rows=[r for r in reversed(DEMO_ROWS) if (not self.start_date or r["time_utc"][:10]>=self.start_date) and (not self.end_date or r["time_utc"][:10]<=self.end_date)]
            if self.task=="phrase":rows=[r for r in rows if self.phrase.casefold() in r["body"].casefold()]
            elif self.task=="decisions":rows=[r for r in rows if "confirm" in r["body"].casefold()]
            elif self.task=="deadlines":rows=[r for r in rows if any(x in r["body"].casefold() for x in ("prazo","sexta","antes"))]
            elif self.task=="tasks":rows=[r for r in rows if "enviar" in r["body"].casefold()]
            self.rows=rows
            if self.steps:self.rows=[]
        else:raise VisualProblem("Adapter unavailable / Adaptador indisponível.")
        self.steps+=1;self.action="read_only_review"
        return self.rows
    def pause(self):
        if self.state=="active":self.state="paused";self.action="paused"
    def resume(self,*,confirm=False):
        if self.state!="paused" or confirm is not True:raise VisualProblem("Explicit resume required / Retoma explícita necessária.")
        self.state="active";self.action="ready"
    def stop(self):
        self.state="stopped";self.action="stopped";self.rows=[];self.chat_id=None;self.chat_title="";self.adapter="";self.task="";self.phrase="";self.start_date=self.end_date="";self.steps=0
    def snapshot(self):
        return {"state":self.state,"adapter":self.adapter,"chat":self.chat_title,"task":self.task,"action":self.action,
                "rows":self.rows,"steps":self.steps,"maxSteps":5,"simulated":self.adapter=="demo",
                "start":self.start_date,"end":self.end_date,"phrase":self.phrase}
