"""Qt Quick entry-point integration, synthetic only."""
import os
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
os.environ.setdefault("QT_QUICK_BACKEND","software")
import tempfile
from pathlib import Path
import unittest
from PySide6.QtCore import QObject,QPoint,QPointF,Qt,QEventLoop,QTimer
from PySide6.QtTest import QTest,QSignalSpy
from PySide6.QtQuick import QQuickItem
from PySide6.QtWidgets import QFileDialog,QLineEdit
from chatlens.main import create

class QtTest(unittest.TestCase):
    def test_window_actual_controls_and_local_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            app,engine,c=create(tmp);w=engine.rootObjects()[0];w.setWidth(1260);w.setHeight(830)
            QTest.qWait(150)
            def find(name):
                obj=w.findChild(QObject,name)
                if obj is None:
                    def walk(item):
                        if item.objectName()==name:return item
                        for child in item.childItems():
                            found=walk(child)
                            if found is not None:return found
                    obj=walk(w.contentItem())
                self.assertIsNotNone(obj,name)
                return obj
            def click(name):
                obj=find(name)
                p=obj.mapToScene(QPointF(obj.width()/2,obj.height()/2))
                QTest.mouseClick(w,Qt.LeftButton,Qt.NoModifier,QPoint(round(p.x()),round(p.y())))
                QTest.qWait(70)
            # Test a real imported file before entering the isolated demonstration.
            export=Path(tmp)/"synthetic.txt"
            export.write_text("13/12/2026, 10:05 - Ana: Prazo de teste.\n",encoding="utf-8")
            def dialog():
                d=QFileDialog();d.setOption(QFileDialog.DontUseNativeDialog,True)
                def accept():
                    d.setDirectory(str(export.parent));d.findChild(QLineEdit,"fileNameEdit").setText(str(export));d.accept()
                QTimer.singleShot(100,accept);QTimer.singleShot(2000,d.reject)
                return d
            c.dialog_factory=dialog
            click("nav_import");self.assertEqual(c.view["page"],"import")
            click("importGo")
            if c.busy:
                loop=QEventLoop();timer=QTimer();timer.setSingleShot(True);timer.timeout.connect(loop.quit)
                c.finished.connect(loop.quit);timer.start(5000);loop.exec();timer.stop();c.finished.disconnect(loop.quit)
            self.assertFalse(c.busy)
            self.assertEqual(c.view["stats"]["count"],1)
            click("nav_home")
            click("demoStart");self.assertTrue(c.view["demo"]);self.assertEqual(c.view["stats"]["count"],9)
            click("nav_search");self.assertEqual(c.view["page"],"search")
            find("searchInput").setProperty("text","relatório")
            click("searchGo");self.assertEqual(c.view["resultTotal"],1)
            self.assertIn("relatório",c.view["results"][0]["body"])
            click("nav_ask");self.assertEqual(c.view["page"],"ask")
            find("questionInput").setProperty("text","Quantas mensagens?")
            click("askGo");self.assertEqual(c.view["answer"]["intent"],"count")
            self.assertIn("9",c.view["answer"]["answer"])
            c.select_chat(c.view["chats"][0]["id"]);click("nav_visual");c.foreground(True)
            c.visual_start("archive","latest","","","",True);self.assertEqual(c.view["visual"]["state"],"active")
            click("visualStep");self.assertGreater(len(c.view["visual"]["rows"]),0)
            # Simulate loss of focus; stepping stops until explicit resume.
            c.foreground(False);self.assertEqual(c.view["visual"]["state"],"paused")
            steps=c.view["visual"]["steps"];c.visual_step();self.assertEqual(c.view["visual"]["steps"],steps)
            c.visual_stop();self.assertEqual(c.view["visual"]["rows"],[])
            c.demo_stop();self.assertFalse(c.view["demo"]);self.assertEqual(c.view["stats"]["count"],1)
            c.language("en");c.theme("dark");click("nav_settings")
            self.assertEqual(c.view["language"],"en");self.assertEqual(c.view["theme"],"dark")
            w.setWidth(640);w.setHeight(420);QTest.qWait(120)
            self.assertEqual((w.width(),w.height()),(640,420))
            self.assertFalse(w.grabWindow().isNull())
            w.close();app.processEvents()

if __name__=="__main__":unittest.main()
