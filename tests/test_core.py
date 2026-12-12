"""Synthetic, offline integration and unit tests. No real conversation or account."""
from __future__ import annotations
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sqlite3
import unittest
import zipfile
from hashlib import sha256
from docx import Document
from pypdf import PdfReader
from chatlens.importers import import_file,whatsapp,AmbiguousDate,ImportProblem,ImportBatch
from chatlens.archive import Archive
from chatlens.query import answer
from chatlens.exports import write_pdf,write_docx
from chatlens.visual import VisualSession,VisualProblem
from chatlens.providers import ProviderClient,ProviderProblem,SERVICE

WA="13/12/2026, 18:05 - Ana: Entregar relatório amanhã.\nLinha de continuação.\n13/12/2026, 18:06 - Rui: Aprovado.\n"

class CoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.archive=Archive(self.root/"a.sqlite3")
    def file(self,name,data):
        p=self.root/name
        p.write_bytes(data if isinstance(data,bytes) else data.encode("utf-8"))
        return p
    def wa(self,text=WA,name="group.txt",title="Equipa",zone="+02:00"):
        return import_file(self.file(name,text),"WhatsApp",title=title,zone=zone)
    def test_connection_closes_after_commit_and_rollback(self):
        with self.archive._connect() as db:
            db.execute("CREATE TABLE probe (value INTEGER)")
            db.execute("INSERT INTO probe VALUES (1)")
        with self.assertRaises(sqlite3.ProgrammingError):
            db.execute("SELECT 1")
        with self.assertRaisesRegex(RuntimeError, "rollback"):
            with self.archive._connect() as failed:
                failed.execute("INSERT INTO probe VALUES (2)")
                raise RuntimeError("rollback")
        with self.assertRaises(sqlite3.ProgrammingError):
            failed.execute("SELECT 1")
        with self.archive._connect() as reopened:
            self.assertEqual(reopened.execute("SELECT count(*) FROM probe").fetchone()[0], 1)

    def test_whatsapp_multiline_provenance_timezone(self):
        batch=self.wa()
        self.assertEqual(len(batch.records),2);self.assertEqual(batch.records[0].text,"Entregar relatório amanhã.\nLinha de continuação.")
        self.assertEqual(batch.records[0].time_utc,"2026-12-13T16:05:00.000000Z")
        self.assertEqual(batch.records[0].locator,"TXT:1")
        self.assertEqual(batch.records[1].locator,"TXT:3")
        self.assertEqual(self.archive.import_batch(batch)["imported"],2)
        row=self.archive.search(text="relatorio")[0]
        self.assertEqual(row["source_digest"],batch.digest);self.assertEqual(row["source"],"group.txt")
    def test_whatsapp_ios_mdy_am_pm_and_exact_text(self):
        text="[12/13/26, 6:05:10\u202fPM] Ana: Citação\u00a0exacta\n[12/13/26, 12:00 AM] Rui: Mensagem\n"
        rows,_=whatsapp(text,"Teste",zone="UTC")
        self.assertEqual(rows[0].time_utc,"2026-12-13T18:05:10.000000Z")
        self.assertEqual(rows[0].text,"Citação\u00a0exacta")
        self.assertEqual(rows[1].time_utc,"2026-12-13T00:00:00.000000Z")
    def test_ambiguous_dates_require_choice(self):
        text="12/09/26, 10:22 - Ana: Exemplo"
        with self.assertRaises(AmbiguousDate):whatsapp(text,"Teste")
        d,_=whatsapp(text,"Teste",date_order="DMY",zone="UTC")
        m,_=whatsapp(text,"Teste",date_order="MDY",zone="UTC")
        self.assertTrue(d[0].time_utc.startswith("2026-09-12"));self.assertTrue(m[0].time_utc.startswith("2026-12-09"))
        with self.assertRaises(AmbiguousDate):
            whatsapp("13/12/26, 10:00 - A: X\n12/13/26, 10:01 - B: Y","Teste")
    def test_dst_ambiguity_and_utc_offset(self):
        text="01/11/26, 01:30 - Ana: Teste"
        with self.assertRaises(AmbiguousDate):whatsapp(text,"Teste",date_order="DMY",zone="America/New_York")
        self.assertTrue(whatsapp(text,"Teste",date_order="DMY",zone="-04:00")[0][0].time_utc.startswith("2026-11-01T05:30"))
    def test_zip_media_not_extracted_and_duplicate_names_rejected(self):
        p=self.root/"whatsapp.zip"
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("chat.txt",WA);z.writestr("../../synthetic.png",b"not an image")
        b=import_file(p,"WhatsApp",date_order="DMY",zone="UTC")
        self.assertEqual(b.ignored_media,1);self.assertEqual(len(b.records),2)
        self.assertEqual(sorted(x.name for x in self.root.iterdir()),["a.sqlite3","whatsapp.zip"])
        with zipfile.ZipFile(p,"w") as z:z.writestr("one.txt",WA);z.writestr("two.txt",WA)
        with self.assertRaises(ImportProblem):import_file(p,"WhatsApp")
    def test_dedup_same_and_overlapping_export(self):
        first=self.wa(); self.archive.import_batch(first)
        again=self.archive.import_batch(first);self.assertTrue(again["source_already_imported"])
        b=self.wa(WA+"13/12/2026, 18:07 - Ana: Confirmado.\n",name="overlap.txt")
        r=self.archive.import_batch(b)
        self.assertEqual((r["imported"],r["duplicates"]),(1,2))
        self.assertEqual(self.archive.count(),3)
        self.assertEqual(self.archive.search(text="relatorio")[0]["source_count"],2)
    def test_identical_messages_with_same_minute_preserved(self):
        text="13/12/2026, 18:05 - Ana: Olá\n13/12/2026, 18:05 - Ana: Olá\n"
        r=self.archive.import_batch(self.wa(text));self.assertEqual(r["imported"],2)
        self.assertEqual(self.archive.count(text="ola"),2)
    def test_telegram_ids_entities_and_conflict(self):
        data={"name":"Demo","id":99,"messages":[{"id":10,"type":"message","date":"2026-12-13T10:22:30","from":"Ana","text":["Relatório ",{"type":"bold","text":"aprovado"}]},{"id":11,"date_unixtime":"1797157350","from":"Rui","text":"Pronto"}]}
        b=import_file(self.file("t.json",json.dumps(data)),"Telegram",zone="+02:00")
        self.assertEqual(b.records[0].text,"Relatório aprovado");self.assertTrue(b.records[0].time_utc.startswith("2026-12-13T08:22"))
        self.archive.import_batch(b)
        data["messages"][0]["text"]="Alterado"
        r=self.archive.import_batch(import_file(self.file("later.json",json.dumps(data)),"Telegram",zone="+02:00"))
        self.assertEqual(r["conflicts"],1);self.assertEqual(self.archive.count(),2)
        self.assertEqual(self.archive.count(text="alterado"),0)
    def test_slack_json_and_standard_zip(self):
        payload=[{"type":"message","text":"Entrega confirmada","ts":"1797157350.123456","user":"U1"}]
        p=self.root/"slack.zip"
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("projeto/2026-12-13.json",json.dumps(payload))
            z.writestr("users.json",json.dumps([{"id":"U1","real_name":"Ana"}]))
            z.writestr("channels.json",json.dumps([{"id":"C1","name":"projeto"}]))
            z.writestr("media.bin","ignored")
        b=import_file(p,"Slack");self.assertEqual(b.records[0].sender,"Ana");self.assertEqual(b.records[0].chat_key,"C1")
        self.assertTrue(b.records[0].time_utc.endswith(".123456Z"));self.assertEqual(b.ignored_media,1)
    def test_teams_manual_csv(self):
        p=self.file("manual.csv",'chat,sender,timestamp,text,message_id\nEquipe,Ana,2026-12-13T18:05:00+02:00,"Aprovação\nmultilinha",1\n')
        b=import_file(p,"Teams")
        self.assertEqual(b.records[0].text,"Aprovação\nmultilinha");self.assertTrue(b.records[0].time_utc.startswith("2026-12-13T16:05"))
        with self.assertRaises(ImportProblem):import_file(self.file("bad.csv","some,field\n1,2"),"Teams")
        with self.assertRaises(ImportProblem):import_file(self.file("date-only.csv","chat,sender,timestamp,text\nTeam,Test,2026-12-13,Example"),"Teams")
    def test_scope_filters_parameterization_and_question(self):
        self.archive.import_batch(self.wa())
        self.archive.import_batch(self.wa("14/12/2026, 09:00 - Carla: Relatório final\n",name="other.txt",title="Outro"))
        groups={row["title"]:row["id"] for row in self.archive.chats()}
        self.assertEqual(self.archive.count(chat_id=groups["Equipa"]),2)
        self.assertEqual(self.archive.count(sender="Ana"),1)
        self.assertEqual(self.archive.count(sender="Ana' OR 1=1 --"),0)
        self.assertEqual(self.archive.count(start="2026-12-14"),1)
        self.assertEqual(self.archive.count(text="relatorio"),2)
        self.assertEqual(answer(self.archive,"Quais os prazos?",chat_id=groups["Equipa"])["evidence_count"],1)
        self.assertEqual(answer(self.archive,'Quem escreveu "relatório amanhã"?',chat_id=groups["Equipa"])["evidence_count"],1)
        self.assertEqual(answer(self.archive,"Quem tem razão?")["intent"],"unsupported")
        self.assertIn("3",answer(self.archive,"Quantas mensagens?")["answer"])
    def test_export_docx_pdf_exact_citations(self):
        self.archive.import_batch(self.wa())
        r=answer(self.archive,"Quais as tarefas?")
        d=write_docx(self.root/"report.docx",r);p=write_pdf(self.root/"report.pdf",r)
        paragraphs="\n".join(z.text for z in Document(d).paragraphs)
        pdf_text=" ".join(page.extract_text() or "" for page in PdfReader(p).pages)
        for value in ("Entregar relatório amanhã.","group.txt","TXT:1","SHA-256"):
            self.assertIn(value,paragraphs);self.assertIn(value,pdf_text)
    def test_visual_user_step_only_and_scoped_archive(self):
        self.archive.import_batch(self.wa());group=self.archive.chats()[0]["id"]
        v=VisualSession(self.archive)
        with self.assertRaises(VisualProblem):v.start("archive",group,"latest")
        with self.assertRaises(VisualProblem):v.start("archive",None,"latest",confirm=True)
        with self.assertRaises(VisualProblem):v.start("external",group,"latest",confirm=True)
        v.start("archive",group,"latest",confirm=True)
        with self.assertRaises(VisualProblem):v.step()
        self.assertEqual(len(v.step(foreground=True)),2)
        v.pause()
        with self.assertRaises(VisualProblem):v.step(foreground=True)
        v.resume(confirm=True);v.stop();self.assertEqual(v.snapshot()["rows"],[])
        v.start("demo",None,"phrase",phrase="prazo",confirm=True);self.assertEqual(len(v.step(foreground=True)),1)
        self.assertTrue(v.snapshot()["simulated"]);self.assertEqual(self.archive.count(),2)

class Vault:
    def __init__(self):self.values={}
    def get_password(self,service,name):return self.values.get((service,name))
    def set_password(self,service,name,value):self.values[service,name]=value
    def delete_password(self,service,name):self.values.pop((service,name),None)

class ProviderTests(unittest.TestCase):
    def test_consent_exact_disclosure_and_validated_selection(self):
        vault=Vault();calls=[]
        def fake(*args):
            calls.append(args)
            if args[-1] is None:return {"id":"gpt-6-luna"}
            return {"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":'{"relevant_ids":[1]}'}]}]}
        c=ProviderClient(vault=lambda:vault,request=fake)
        key="SYNTHETIC-FIXTURE-NOT-REAL";c.save("OpenAI",key)
        self.assertEqual(vault.values[(SERVICE,"OpenAI")],key);self.assertNotIn(key,repr(c.status("OpenAI")))
        rows=[{"id":21,"sender":"PRIVATE METADATA","body":"Example evidence","source":"PRIVATE FILENAME","raw_time":"PRIVATE TIMESTAMP"}]
        preview=c.preview("OpenAI","gpt-6-luna","Which is relevant?",rows)
        self.assertNotIn("PRIVATE",preview["content"]);self.assertFalse(calls)
        for kwargs in ({"enabled":False,"confirmation":True},{"enabled":True,"confirmation":False}):
            with self.assertRaises(ProviderProblem):c.assist("OpenAI","gpt-6-luna","Which?",rows,**kwargs)
        self.assertFalse(calls)
        self.assertTrue(c.check("OpenAI","gpt-6-luna",confirmation=True)["model_metadata_accessible"])
        r=c.assist("OpenAI","gpt-6-luna","Which?",rows,enabled=True,confirmation=True)
        self.assertEqual(r["selected"],rows)
        self.assertNotIn("PRIVATE",str(calls[-1][-1]));self.assertFalse(calls[-1][-1]["store"])
        c.remove("OpenAI");self.assertFalse(c.status("OpenAI")["configured"])
    def test_unsupported_response_never_becomes_claim(self):
        v=Vault();v.set_password(SERVICE,"Anthropic","SYNTHETIC")
        raw={"stop_reason":"end_turn","content":[{"type":"text","text":'{"relevant_ids":[99],"answer":"invented"}'}]}
        c=ProviderClient(vault=lambda:v,request=lambda *a:raw)
        with self.assertRaises(ProviderProblem):c.assist("Anthropic","claude-haiku-5-5","Question",[{"body":"A"}],enabled=True,confirmation=True)
    def test_no_persistence_on_unavailable_vault(self):
        def no():raise RuntimeError("SYNTHETIC")
        c=ProviderClient(vault=no)
        self.assertFalse(c.status("OpenAI")["available"])
        with self.assertRaises(ProviderProblem) as err:c.save("OpenAI","SYNTHETIC")
        self.assertNotIn("SYNTHETIC",str(err.exception))

if __name__=="__main__": unittest.main()
