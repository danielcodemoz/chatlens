"""Verify the desktop flow and capture the real UI with isolated demo data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shiboken6
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt
from chatlens.main import create
from chatlens.providers import ProviderClient, ProviderProblem

def unavailable():
    raise ProviderProblem("Demo only")

output = Path("dist/gallery")
output.mkdir(parents=True, exist_ok=True)
with TemporaryDirectory() as tmp:
    app, engine, c = create(Path(tmp), provider_client=ProviderClient(vault=unavailable))
    window = engine.rootObjects()[0]
    window.resize(1440, 900)
    window.requestActivate()
    c.demo_start()
    c.language("pt")

    def capture(page, theme="light", suffix=""):
        c.theme(theme)
        c.set_page(page)
        QTest.qWait(350)
        image = window.grabWindow()
        assert not image.isNull() and not c.error, page
        assert image.save(str(output / f"{page}-{theme}{suffix}.webp"), "WEBP", 93)

    capture("home")
    capture("home", "dark")
    capture("archive")
    QTest.keyClick(window, Qt.Key_F, Qt.ControlModifier)
    QTest.qWait(250)
    field = window.activeFocusItem()
    assert field and field.objectName() == "searchInput", "Ctrl+F failed"
    field.setProperty("text", "prazo")
    QTest.keyClick(window, Qt.Key_Return)
    QTest.qWait(150)
    assert c.search_text == "prazo" and c.total > 0, "Enter search failed"
    capture("search")
    capture("visual")
    capture("import")
    c.language("en")
    c.ask("What are the deadlines?", "", "", "")
    capture("ask","dark","-en")
    c.demo_stop()
    assert not c.demo and not c.total
    window.close()
    shiboken6.delete(engine)
    app.processEvents()
print("Verified keyboard search and captured 7 demo screens")
