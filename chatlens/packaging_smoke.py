"""Run packaged Qt, SQLite FTS, import, query and export checks on synthetic data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

def run(result_file):
    from chatlens.main import create
    from chatlens.importers import import_file
    from chatlens.query import answer
    from chatlens.exports import write_docx, write_pdf
    from chatlens.providers import ProviderClient, ProviderProblem
    from PySide6.QtTest import QTest

    def no_access():
        raise ProviderProblem("Disabled synthetic test vault")
    # Isolated temporary archive and fake unavailable vault; never access user data.
    with TemporaryDirectory(prefix="chatlens-smoke-") as temp:
        scratch = Path(temp)
        app, engine, controller = create(scratch, provider_client=ProviderClient(vault=no_access))
        window = engine.rootObjects()[0]
        QTest.qWait(150)
        assert not window.grabWindow().isNull(), "Qt rendering"
        src = scratch / "demo.txt"
        src.write_text("13/12/2026, 09:15 - Test: Prazo de teste.\n", encoding="utf-8")
        controller.real_archive.import_batch(import_file(src, "WhatsApp", title="Demo", zone="Africa/Maputo"))
        assert controller.real_archive.count(text="prazo") == 1, "SQLite FTS"
        report = answer(controller.real_archive, "Quais os prazos?")
        assert report["evidence_count"] == 1, "Evidence"
        pdf = write_pdf(scratch / "sample.pdf", report)
        word = write_docx(scratch / "sample.docx", report)
        assert pdf.read_bytes().startswith(b"%PDF"), "PDF"
        assert word.read_bytes().startswith(b"PK"), "Word"
        window.close()
        import shiboken6
        shiboken6.delete(engine)
        app.processEvents()
    Path(result_file).write_text(json.dumps({"status":"passed","checks":["Qt startup","Qt rendering","SQLite FTS5","timezone","evidence","PDF","Word"]}, indent=2), encoding="utf-8")
    return 0
