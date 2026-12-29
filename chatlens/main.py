"""Native Qt Quick desktop entrypoint."""
from pathlib import Path
import argparse
import sys
from PySide6.QtCore import QStandardPaths, QUrl
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow  # register concrete window wrapper before QML loading
from .controller import Controller

def create(data_dir=None, *, provider_client=None):
    app=QApplication.instance() or QApplication(sys.argv[:1]);app.setOrganizationName("DanielPro");app.setApplicationName("ChatLens")
    qml_path=Path(__file__).resolve().parent/"qml";app.setWindowIcon(QIcon(str(qml_path/"logo.svg")))
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("DanielPro.ChatLens.Preview")
    path=Path(data_dir) if data_dir else Path(QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation))
    controller=Controller(path,provider_client=provider_client);engine=QQmlApplicationEngine();engine.rootContext().setContextProperty("controller",controller)
    engine.load(QUrl.fromLocalFile(str(qml_path/"Main.qml")))
    if not engine.rootObjects():raise RuntimeError("ChatLens QML could not load.")
    win=engine.rootObjects()[0];screen=app.primaryScreen()
    if screen:
        area=screen.availableGeometry()
        win.setWidth(max(640,min(1260,area.width()-24)));win.setHeight(max(420,min(830,area.height()-40)))
    return app,engine,controller

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--data-dir");parser.add_argument("--demo",action="store_true");parser.add_argument("--packaging-smoke",metavar="RESULT_FILE",help=argparse.SUPPRESS);args=parser.parse_args()
    if args.packaging_smoke:
        from .packaging_smoke import run
        return run(args.packaging_smoke)
    app,engine,controller=create(args.data_dir)
    if args.demo:controller.demo_start()
    if sys.platform == 'win32' and getattr(sys, 'frozen', False) and len(sys.argv) == 1:
        import os, subprocess
        helper = Path(sys.executable).with_name("CheckUpdates.exe")
        if helper.is_file():
            try:
                subprocess.Popen([str(helper), str(os.getpid())])
            except OSError:
                pass
    result=app.exec()
    import shiboken6
    shiboken6.delete(engine);app.processEvents()
    return result

if __name__=="__main__":raise SystemExit(main())
