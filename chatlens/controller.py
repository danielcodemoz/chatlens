"""Qt bridge; explicit actions, bounded tasks and no implicit external traffic."""
from __future__ import annotations
from pathlib import Path
from hashlib import sha256
import json
import os
from PySide6.QtCore import QObject, Signal, Slot, Property, QThreadPool, QRunnable, Qt
from PySide6.QtWidgets import QFileDialog
from .archive import Archive
from .importers import import_file, whatsapp, ImportBatch
from .query import answer
from .visual import VisualSession
from .providers import ProviderClient, MODELS
from .exports import write_docx, write_pdf

DEMO_TEXT="""13/12/2026, 10:00 - Ana (demo): Bom dia, equipa. Precisamos de concluir a revisão do projecto Biblioteca.
13/12/2026, 10:05 - Rui (demo): Encontro marcado para sexta-feira, às 14h.
13/12/2026, 10:06 - Sara (demo): Vou enviar o relatório até quinta-feira.
13/12/2026, 10:10 - Ana (demo): Confirmado! O prazo de entrega é sexta-feira.
13/12/2026, 10:12 - Rui (demo): Aprovado o orçamento de demonstração.
13/12/2026, 10:16 - Sara (demo): Vou rever os documentos.
14/12/2026, 09:00 - Ana (demo): Partilhem as dúvidas antes da reunião.
14/12/2026, 09:11 - Rui (demo): A biblioteca comunitária está pronta para a sessão.
14/12/2026, 09:14 - Sara (demo): A tarefa de revisão está concluída.
"""

class JobSignals(QObject): finished=Signal(object,object)
class Job(QRunnable):
    def __init__(self,fn):
        super().__init__();self.fn=fn;self.signals=JobSignals();self.setAutoDelete(False)
    def run(self):
        try:self.signals.finished.emit(self.fn(),None)
        except Exception as e:self.signals.finished.emit(None,str(e)[:350])

class Controller(QObject):
    changed=Signal()
    busyChanged=Signal()
    finished=Signal()
    def __init__(self,data_dir,*,provider_client=None,dialog_factory=QFileDialog):
        super().__init__();self.data_dir=Path(data_dir);self.data_dir.mkdir(parents=True,exist_ok=True)
        self.pref_file=self.data_dir/"preferences.json";self.prefs={"language":"pt","theme":"light","provider":"OpenAI","model":MODELS["OpenAI"][0],"external":False}
        try:
            raw=json.loads(self.pref_file.read_text(encoding="utf-8"))
            if raw.get("language") in ("pt","en"):self.prefs["language"]=raw["language"]
            if raw.get("theme") in ("light","dark"):self.prefs["theme"]=raw["theme"]
            if raw.get("provider") in MODELS:self.prefs["provider"]=raw["provider"]
            self.prefs["model"]=raw["model"] if raw.get("model") in MODELS[self.prefs["provider"]] else MODELS[self.prefs["provider"]][0]
            self.prefs["external"]=raw.get("external") is True
        except (OSError,ValueError,KeyError,TypeError):pass
        self.real_archive=Archive(self.data_dir/"archive.sqlite3");self.archive=self.real_archive;self.demo=False
        self.selected_chat=None;self.page="home";self.search_text="";self.sender="";self.start="";self.end=""
        self.platform="";self.sort_asc=False;self.result_limit=100
        self.rows=[];self.recent=[];self.total=0;self.report=None;self.question="";self.stats={};self.insights={};self.chats=[];self.sources=[];self.senders=[]
        self.status_pt="Arquivo local pronto";self.status_en="Local archive ready";self.error="";self.import_result={}
        self.visual=VisualSession(self.archive);self.active=True;self._busy=False;self._job=None
        self.pool=QThreadPool(self);self.pool.setMaxThreadCount(1)
        self.providers=provider_client or ProviderClient();self.dialog_factory=dialog_factory;self.provider_status={};self.ai_ids=[];self.ai_preview={};self.ai_snapshot=None;self.ai_result={};self._refresh_provider()
        self._refresh()
    def _show(self):self.changed.emit()
    def _status(self,pt,en):self.status_pt=pt;self.status_en=en;self._show()
    def _save(self):
        try:
            tmp=self.pref_file.with_suffix(".tmp");tmp.write_text(json.dumps(self.prefs,ensure_ascii=False),encoding="utf-8");os.replace(tmp,self.pref_file)
        except OSError:self.error="Preferences could not be saved / Não foi possível guardar preferências."
    def _refresh_provider(self):
        self.provider_status=self.providers.status(self.prefs["provider"])
    def _scope(self):
        return dict(chat_id=self.selected_chat,sender=self.sender or None,start=self.start or None,end=self.end or None,platform=self.platform or None)
    def _scope_title(self):
        target=next((c["title"] for c in self.chats if c["id"]==self.selected_chat),None)
        return target or ("Todas as conversas" if self.prefs["language"]=="pt" else "All chats")
    def _refresh(self):
        self.chats=self.archive.chats();self.sources=self.archive.sources();self.senders=self.archive.senders(self.selected_chat)
        self.stats=self.archive.stats(chat_id=self.selected_chat)
        self.insights={**self.stats,"days":self.archive.activity(chat_id=self.selected_chat)}
        self.recent=self.archive.search(chat_id=self.selected_chat,limit=8)
        self.rows=self.archive.search(**self._scope(),text=self.search_text,limit=self.result_limit,ascending=self.sort_asc)
        self.total=self.archive.count(**self._scope(),text=self.search_text);self._show()
    def _invalidate_ai(self):
        self.ai_ids=[];self.ai_preview={};self.ai_snapshot=None;self.ai_result={}
    def _invalidate_report(self):
        self.report=None;self.question="";self._invalidate_ai()
    @Property(bool,notify=busyChanged)
    def busy(self):return self._busy
    @Property("QVariantMap",notify=changed)
    def view(self):
        p=self.prefs
        return {"language":p["language"],"theme":p["theme"],"page":self.page,"demo":self.demo,
                "status":self.status_pt if p["language"]=="pt" else self.status_en,"error":self.error,
                "stats":self.stats,"chats":self.chats,"sources":self.sources,"sourceCount":len(self.sources),
                "selectedChat":self.selected_chat if self.selected_chat is not None else -1,"scopeTitle":self._scope_title(),
                "senders":self.senders,"results":self.rows,"recent":self.recent,"resultTotal":self.total,"searchText":self.search_text,"sender":self.sender,
                "start":self.start,"end":self.end,"platform":self.platform,"sortAsc":self.sort_asc,"canLoadMore":self.total>len(self.rows),
                "insights":self.insights,"question":self.question,"answer":self.report or {},"importResult":self.import_result,
                "visual":self.visual.snapshot(),"provider":p["provider"],"model":p["model"],"models":list(MODELS[p["provider"]]),
                "external":p["external"],"providerStatus":self.provider_status,"aiIds":self.ai_ids,"aiPreview":self.ai_preview,"aiResult":self.ai_result}
    def _job_run(self,fn,done,pt,en):
        if self._busy:return
        self.error="";self._busy=True;self.busyChanged.emit();self._status(pt,en)
        job=Job(fn);self._job=job
        def complete(value,error):
            self._busy=False;self.busyChanged.emit()
            if error:self.error=error;self._status("Operação não concluída","Operation incomplete")
            else:
                try:done(value)
                except Exception as e:self.error=str(e)[:350];self._status("Operação não concluída","Operation incomplete")
            self._job=None;self._show();self.finished.emit()
        job.signals.finished.connect(complete,Qt.QueuedConnection);self.pool.start(job)
    @Slot(str)
    def set_page(self,page):
        if page in ("home","archive","search","ask","import","visual","settings","about"):
            if page!="visual":self.visual.pause()
            self.page=page;self.error="";self._show()
    @Slot(str)
    def language(self,lang):
        if lang in ("pt","en"):
            self.prefs["language"]=lang;self._save()
            if self.report and self.question:self.report=answer(self.archive,self.question,**self._scope(),language=lang)
            self._show()
    @Slot(str)
    def theme(self,theme):
        if theme in ("light","dark"):self.prefs["theme"]=theme;self._save();self._show()
    @Slot(int)
    def select_chat(self,id_):
        if self._busy:return
        if id_!=-1 and not any(c["id"]==id_ for c in self.chats):return
        self.visual.stop();self.selected_chat=None if id_==-1 else id_;self.search_text="";self.sender="";self.start="";self.end="";self.platform="";self.sort_asc=False;self.result_limit=100;self._invalidate_report();self._refresh()
    @Slot(str,str,str,str)
    def find(self,text,sender,start,end):
        self.find_filtered(text,sender,start,end,self.platform,self.sort_asc)
    @Slot(str,str,str,str,str,bool)
    def find_filtered(self,text,sender,start,end,platform,sort_asc):
        self.error=""
        try:
            if len(text)>500:raise ValueError("Search limited to 500 characters / Pesquisa limitada a 500 caracteres.")
            if platform and platform not in ("WhatsApp","Telegram","Slack","Teams"):raise ValueError("Unknown platform / Plataforma desconhecida.")
            self.result_limit=100;self.platform=platform or "";self.sort_asc=bool(sort_asc)
            f=dict(chat_id=self.selected_chat,sender=sender or None,start=start or None,end=end or None,platform=self.platform or None,text=text)
            self.rows=self.archive.search(**f,limit=self.result_limit,ascending=self.sort_asc);self.total=self.archive.count(**f)
            self.search_text,self.sender,self.start,self.end=text,sender,start,end;self._invalidate_report()
            self._status("Pesquisa local concluída","Local search complete")
        except Exception as e:self.error=str(e)[:350];self._show()
    @Slot()
    def load_more(self):
        if self.total<=len(self.rows):return
        self.result_limit=min(200,self.result_limit+100)
        f=dict(chat_id=self.selected_chat,sender=self.sender or None,start=self.start or None,end=self.end or None,platform=self.platform or None,text=self.search_text)
        try:
            self.rows=self.archive.search(**f,limit=self.result_limit,ascending=self.sort_asc);self.total=self.archive.count(**f);self._show()
        except Exception as e:self.error=str(e)[:350];self._show()
    @Slot(int)
    def copy_citation(self,message_id):
        rows=self.archive.by_ids([message_id])
        if not rows:return
        row=rows[0]
        text=f"{row['sender']} · {row['raw_time']} · UTC {row['time_utc']}\n{row['body']}\n{row.get('source','')} · {row.get('locator','')} · SHA-256 {row.get('source_digest','')}"
        from PySide6.QtWidgets import QApplication
        QApplication.clipboard().setText(text)
        self._status("Citação copiada","Citation copied")
    @Slot(str,str,str,str)
    def ask(self,question,sender,start,end):
        if self._busy:return
        self.error=""
        try:
            rpt=answer(self.archive,question,chat_id=self.selected_chat,sender=sender or None,start=start or None,end=end or None,platform=self.platform or None,language=self.prefs["language"])
            new_rows=self.archive.search(chat_id=self.selected_chat,sender=sender or None,start=start or None,end=end or None,platform=self.platform or None,text=self.search_text,limit=self.result_limit,ascending=self.sort_asc)
            new_total=self.archive.count(chat_id=self.selected_chat,sender=sender or None,start=start or None,end=end or None,platform=self.platform or None,text=self.search_text)
            self.report=rpt;self.question=question;self.sender,self.start,self.end=sender,start,end;self.rows=new_rows;self.total=new_total
            self._invalidate_ai();self._status("Resposta local preparada","Local answer ready")
        except Exception as e:self.error=str(e)[:350];self._show()
    @Slot(str,str,str,str)
    def choose_import(self,platform,title,order,zone):
        if self.demo:return
        filters={"WhatsApp":"WhatsApp (*.txt *.zip)","Telegram":"Telegram (*.json)","Slack":"Slack (*.json *.zip)","Teams":"CSV (*.csv)"}
        if platform not in filters:return
        d=self.dialog_factory();d.setWindowTitle("Importar exportação / Import export");d.setNameFilter(filters[platform]);d.setFileMode(QFileDialog.ExistingFile)
        if d.exec()==QFileDialog.Accepted and d.selectedFiles():self.import_path(d.selectedFiles()[0],platform,title,order,zone)
    @Slot(str,str,str,str,str)
    def import_path(self,path,platform,title,order,zone):
        if self.demo:return
        archive=self.archive
        def work():
            batch=import_file(path,platform,title=title or None,date_order=order,zone=zone)
            return {**archive.import_batch(batch),"filename":batch.filename,"ignoredMedia":batch.ignored_media,"warnings":list(batch.warnings)}
        def done(result):
            self.import_result=result;self._invalidate_report();self._refresh()
            self._status(f"{result['imported']} importados · {result['duplicates']} repetidos",f"{result['imported']} imported · {result['duplicates']} duplicates")
        self._job_run(work,done,"A importar localmente…","Importing locally…")
    @Slot()
    def demo_start(self):
        if self._busy:return
        self.visual.stop()
        demo_archive=Archive(self.data_dir/"demo.sqlite3")
        records,warnings=whatsapp(DEMO_TEXT,"Biblioteca · DEMO",date_order="DMY",zone="+02:00",locator="synthetic")
        demo_archive.import_batch(ImportBatch("WhatsApp","synthetic-demo.txt",sha256(DEMO_TEXT.encode()).hexdigest(),tuple(records),0,warnings))
        self.archive=demo_archive;self.visual=VisualSession(demo_archive);self.demo=True;self.selected_chat=None;self.search_text=self.sender=self.start=self.end="";self.platform="";self.sort_asc=False;self.result_limit=100;self._invalidate_report();self._refresh();self.page="home";self._status("Modo demonstração isolado","Isolated demonstration mode")
    @Slot()
    def demo_stop(self):
        if self._busy:return
        self.visual.stop();self.archive=self.real_archive;self.visual=VisualSession(self.archive);self.demo=False;self.selected_chat=None;self.search_text=self.sender=self.start=self.end="";self.platform="";self.sort_asc=False;self.result_limit=100;self._invalidate_report();self._refresh();self._status("Arquivo pessoal activo","Personal archive active")
    @Slot(str)
    def export(self,format_):
        if format_ not in ("docx","pdf") or self._busy:return
        pt=self.prefs["language"]=="pt"; report=self.report if self.page=="ask" else {
            "question":self._scope_title()+(" · "+self.search_text if self.search_text else ""),
            "answer":(f"{self.total} resultados; {len(self.rows)} exibidos." if pt else f"{self.total} results; {len(self.rows)} displayed."),
            "notice":("Limites: apenas os resultados exibidos são exportados." if pt else "Limits: only displayed results are exported."),"evidence":self.rows}
        if self.page=="visual":
            if not self.visual.rows:return
            report={"question":self.visual.chat_title+" · "+self.visual.task,
                    "answer":(f"{len(self.visual.rows)} registos na página lida; revisão manual supervisionada." if pt else f"{len(self.visual.rows)} records on the reviewed page; supervised manual review."),
                    "notice":("Só a página actual; candidatos por palavras explícitas, não conclusões. " if pt else "Current page only; explicit keyword candidates, not conclusions. ")+("SIMULAÇÃO / SIMULATION" if self.visual.adapter=="demo" else "Arquivo local / Local archive"),
                    "evidence":self.visual.rows}
        if not report:return
        directory=str(Path.home()/"Documents"/("ChatLens-report."+format_));name,_=QFileDialog.getSaveFileName(None,"Export report / Exportar relatório",directory,"Word (*.docx)" if format_=="docx" else "PDF (*.pdf)")
        if not name:return
        if Path(name).suffix.lower()!="."+format_:name+="."+format_
        language=self.prefs["language"]
        self._job_run(lambda:(write_docx if format_=="docx" else write_pdf)(name,report,language),lambda p:self._status("Relatório exportado","Report exported"),"A exportar…","Exporting…")
    @Slot(str,str,str,str,str,bool)
    def visual_start(self,adapter,task,phrase,start,end,confirmed):
        try:
            if not self.active or self.page!="visual":raise ValueError("Window must be active and review visible / Janela activa e revisão visível obrigatórias.")
            self.visual.start(adapter,self.selected_chat,task,phrase=phrase,start=start,end=end,confirm=confirmed);self._status("Revisão visível activa","Visible review active")
        except Exception as e:self.error=str(e)[:350];self._show()
    @Slot()
    def visual_step(self):
        try:self.visual.step(foreground=self.active and self.page=="visual");self._status("Navegação só de leitura","Read-only navigation")
        except Exception as e:self.error=str(e)[:350];self._show()
    @Slot()
    def visual_pause(self):self.visual.pause();self._show()
    @Slot()
    def visual_resume(self):
        try:
            if not self.active:raise ValueError("Window must be active / Janela deve estar activa.")
            self.visual.resume(confirm=True);self._show()
        except Exception as e:self.error=str(e)[:350];self._show()
    @Slot()
    def visual_stop(self):self.visual.stop();self._show()
    @Slot(bool)
    def foreground(self,value):
        self.active=value
        if not value:self.visual_pause()
    @Slot(str)
    def provider(self,value):
        if value in MODELS:self.prefs["provider"]=value;self.prefs["model"]=MODELS[value][0];self._invalidate_ai();self._refresh_provider();self._save();self._show()
    @Slot(str)
    def model(self,value):
        if value in MODELS[self.prefs["provider"]]:self.prefs["model"]=value;self._invalidate_ai();self._save();self._show()
    @Slot(bool)
    def external(self,value):self.prefs["external"]=value;self._invalidate_ai();self._save();self._show()
    @Slot(str)
    def save_key(self,key):
        try:self.providers.save(self.prefs["provider"],key);self._refresh_provider();self._status("Chave guardada no cofre","Key stored in native vault")
        except Exception as e:self.error=str(e)[:350];self._show()
    @Slot()
    def remove_key(self):
        try:self.providers.remove(self.prefs["provider"]);self._refresh_provider();self._status("Chave removida","Key removed")
        except Exception as e:self.error=str(e)[:350];self._show()
    @Slot()
    def check_provider(self):
        if not self.prefs["external"] or self.demo:return
        p,m=self.prefs["provider"],self.prefs["model"]
        self._job_run(lambda:self.providers.check(p,m,confirmation=True),lambda _:self._status("Metadados do modelo acessíveis; sem texto enviado","Model metadata accessible; no text sent"),"A verificar metadados…","Checking model metadata…")
    @Slot(int,bool)
    def select_evidence(self,id_,checked):
        valid={r["id"] for r in (self.report or {}).get("evidence",[])}
        if id_ not in valid:return
        if checked and id_ not in self.ai_ids and len(self.ai_ids)<10:self.ai_ids.append(id_)
        elif not checked and id_ in self.ai_ids:self.ai_ids.remove(id_)
        self.ai_preview={};self.ai_snapshot=None;self.ai_result={};self._show()
    @Slot()
    def prepare_ai(self):
        if self.demo or not self.prefs["external"]:return
        try:
            messages=self.archive.by_ids(self.ai_ids)
            self.ai_preview=self.providers.preview(self.prefs["provider"],self.prefs["model"],self.question,messages)
            self.ai_snapshot=(self.prefs["provider"],self.prefs["model"],self.question,messages)
            self._show()
        except Exception as e:self.error=str(e)[:350];self._show()
    @Slot(bool)
    def run_ai(self,confirmed):
        if confirmed is not True or not self.ai_snapshot or self.demo or not self.prefs["external"]:return
        p,m,q,messages=self.ai_snapshot;self.ai_snapshot=None;self.ai_preview={}
        def work():return self.providers.assist(p,m,q,messages,enabled=True,confirmation=True)
        self._job_run(work,lambda r:(setattr(self,"ai_result",r),self._status("Selecção assistida disponível","AI-assisted selection ready")),"A enviar somente os excertos autorizados…","Sending only the approved excerpts…")
