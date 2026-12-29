"""Regression coverage for packaging, import, search and controller bugs."""
from __future__ import annotations
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import unittest
import zipfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")

from chatlens.archive import Archive
from chatlens.controller import Controller, Job
from chatlens.importers import ImportProblem, import_file, telegram, teams_csv
from chatlens.main import create


WA = "13/12/2026, 18:05 - Ana: Relatório de teste.\n13/12/2026, 18:06 - Rui: Confirmado.\n"


class RegressionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.archive = Archive(self.root / "a.sqlite3")

    def file(self, name, data):
        path = self.root / name
        path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        return path

    def test_missing_file_is_import_problem(self):
        with self.assertRaises(ImportProblem):
            import_file(self.root / "missing.txt", "WhatsApp")

    def test_teams_csv_accepts_spaced_headers(self):
        rows, _ = teams_csv("chat, sender, timestamp, text, message_id\nEquipa,Ana,2026-12-13T18:05:00+02:00,Olá,7\n")
        self.assertEqual(rows[0].sender, "Ana")
        self.assertEqual(rows[0].text, "Olá")
        self.assertEqual(rows[0].external_id, "7")

    def test_telegram_millisecond_unix_time(self):
        events, _ = telegram({"name": "Demo", "id": 1, "messages": [
            {"id": 1, "date_unixtime": "1797157350000", "from": "Ana", "text": "Pronto"}
        ]})
        self.assertTrue(events[0].time_utc.startswith("2026-12-13T"))

    def test_zip_expanded_size_is_checked_after_read(self):
        path = self.root / "chat.zip"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("chat.txt", WA)
        batch = import_file(path, "WhatsApp", date_order="DMY", zone="UTC")
        self.assertEqual(len(batch.records), 2)

    def test_activity_and_platform_filter(self):
        self.archive.import_batch(import_file(self.file("g.txt", WA), "WhatsApp", title="Equipa", zone="+02:00"))
        days = self.archive.activity()
        self.assertEqual(days[0]["day"], "2026-12-13")
        self.assertEqual(days[0]["count"], 2)
        self.assertEqual(self.archive.count(platform="WhatsApp"), 2)
        self.assertEqual(self.archive.count(platform="Telegram"), 0)
        oldest = self.archive.search(ascending=True)
        self.assertEqual(oldest[0]["sender"], "Ana")

    def test_home_recent_is_not_search_filtered(self):
        controller = Controller(self.root / "data")
        path = self.file("chat.txt", WA)
        controller.import_path(str(path), "WhatsApp", "Equipa", "DMY", "+02:00")
        self._wait(controller)
        controller.find("relatorio", "", "", "")
        self.assertEqual(controller.view["resultTotal"], 1)
        controller.set_page("home")
        self.assertEqual(len(controller.view["recent"]), 2)
        self.assertEqual(controller.view["resultTotal"], 1)

    def test_job_keeps_python_ownership(self):
        job = Job(lambda: 1)
        self.assertFalse(job.autoDelete())

    def test_qml_loads_with_new_home_and_search(self):
        app, engine, controller = create(self.root / "qml-data")
        window = engine.rootObjects()[0]
        self.assertIsNotNone(window)
        controller.demo_start()
        self.assertGreaterEqual(len(controller.view["insights"].get("days") or []), 1)
        controller.set_page("search")
        controller.find_filtered("prazo", "", "", "", "WhatsApp", False)
        self.assertGreaterEqual(controller.view["resultTotal"], 1)
        controller.set_page("ask")
        controller.ask("Quantas mensagens?", "", "", "")
        controller.language("en")
        self.assertEqual(controller.view["language"], "en")
        self.assertEqual(controller.view["answer"]["intent"], "count")
        window.close()
        app.processEvents()

    def _wait(self, controller):
        from PySide6.QtCore import QEventLoop, QTimer
        if not controller.busy:
            return
        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        controller.finished.connect(loop.quit)
        timer.start(5000)
        loop.exec()
        timer.stop()
        controller.finished.disconnect(loop.quit)
        self.assertFalse(controller.busy)
        self.assertFalse(controller.error)
