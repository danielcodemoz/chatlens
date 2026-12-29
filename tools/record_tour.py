"""Record the actual Qt scene, exclusively with the isolated demo archive."""
from pathlib import Path
from tempfile import TemporaryDirectory
import base64
import subprocess
import sys
import math

import imageio_ffmpeg
import shiboken6
from PySide6.QtCore import Qt, QUrl, QPointF, QBuffer, QIODevice
from PySide6.QtGui import QImage
from PySide6.QtTest import QTest
from PySide6.QtQuick import QQuickItem
from PySide6.QtQml import QQmlComponent
from chatlens.main import create
from chatlens.providers import ProviderClient, ProviderProblem

def disabled():
    raise ProviderProblem("Demo only")

lang = sys.argv[1]
assert lang in ("pt", "en")
dest = Path("dist") / f"tour-{lang}.mp4"
dest.parent.mkdir(exist_ok=True)
fps = 30
W, H = 1280, 800
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
with TemporaryDirectory() as tmp:
    app, engine, c = create(Path(tmp), provider_client=ProviderClient(vault=disabled))
    w = engine.rootObjects()[0]
    w.setMinimumWidth(W)
    w.setMinimumHeight(H)
    w.resize(W, H)
    w.requestActivate()
    QTest.qWait(400)
    w.showNormal()
    w.resize(W, H)
    c.demo_start()
    c.language(lang)
    c.theme("light")
    assert c.demo and c.total > 0 and not c.real_archive.count()
    scene = w.contentItem()
    scene.setTransformOrigin(QQuickItem.TopLeft)
    comp = QQmlComponent(engine)
    comp.setData(b"""import QtQuick
Item {
    z: 100000
    property real wave: 1
    Rectangle {
        width: 22 + parent.wave*66; height: width; radius: width/2
        x: -width/2; y: x; color: "#3330dfcc"; border.width: 3
        border.color: "#06c4ae"; opacity: 1-parent.wave
    }
    Rectangle { width: 36; height:36; x:-18; y:-18; radius:18; color:"#38185af5" }
    Rectangle {
        width: 17; height: 17; x:-8.5; y:-8.5; radius:9
        color:"#174ace"; border.color:"white"; border.width:3
    }
}""", QUrl())
    pointer = comp.create()
    assert pointer, comp.errors()
    pointer.setParentItem(scene)
    origin = QPointF(920, 590)
    pointer.setPosition(origin)
    QTest.qWait(300)
    proc = subprocess.Popen([ffmpeg, "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "pipe:0",
        "-an", "-c:v", "libx264", "-threads", "3", "-preset", "fast",
        "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dest)],
        stdin=subprocess.PIPE)
    frames = 0

    def frame(count=1, preview=False):
        global frames
        app.processEvents()
        assert c.demo and not c.error
        im = w.grabWindow()
        assert (im.width(), im.height()) == (W,H)
        if preview and lang == "pt":
            buf=QBuffer()
            buf.open(QIODevice.WriteOnly)
            im.scaledToWidth(620, Qt.SmoothTransformation).save(buf, "JPEG", 78)
            data=base64.b64encode(buf.data()).decode()
            print("TOURFRAME",frames,flush=True)
            for n in range(0,len(data),3500):
                print("TOURJPG "+data[n:n+3500])
        rgba = im.convertToFormat(QImage.Format_RGBA8888)
        for _ in range(count):
            proc.stdin.write(rgba.constBits())
        frames += count

    def items(item):
        for child in item.childItems():
            if child.isVisible():
                yield child
                yield from items(child)

    def control(name):
        return next(i for i in items(scene) if i.objectName() == name)

    def ease(i,n):
        return .5-.5*math.cos(math.pi*i/n)

    def move(point,n=19):
        start = pointer.position()
        for i in range(1,n+1):
            t = ease(i,n)
            pointer.setPosition(start+(point-start)*t+QPointF(0,-18*math.sin(math.pi*t)))
            frame()

    def click(name):
        button = control(name)
        at = button.mapToScene(QPointF(min(85,button.width()/2),button.height()/2))
        move(at)
        pointer.setProperty("wave",0.0)
        QTest.mousePress(w,Qt.LeftButton,Qt.NoModifier,at.toPoint())
        frame(3)
        QTest.mouseRelease(w,Qt.LeftButton,Qt.NoModifier,at.toPoint())
        QTest.qWait(110)
        for i in range(1,11):
            pointer.setProperty("wave",i/10)
            frame()
        print("Action",name,frames,flush=True)

    def focus(x,y,scale,hold,preview=False):
        for reverse in (False,True):
            for i in range(1,20):
                k=(scale-1)*ease(19-i if reverse else i,19)
                scene.setScale(1+k)
                scene.setPosition(QPointF(-x*k,-y*k))
                frame()
            if not reverse:
                frame(hold,preview)

    def enter(name,query,delay):
        field=control(name)
        assert field.hasActiveFocus()
        move(QPointF(580,pointer.y()+55),11)
        for i in range(1,len(query)+1):
            field.setProperty("text",query[:i])
            frame(delay)
        frame(10)

    try:
        frame(22)
        click("nav_archive")
        assert c.page=="archive"
        frame(39)
        click("nav_search")
        click("searchInput")
        enter("searchInput","prazo",5)
        click("searchGo")
        assert c.total>0 and c.search_text=="prazo"
        move(QPointF(770,603))
        focus(370,640,1.62,55,True)
        click("nav_ask")
        click("questionInput")
        enter("questionInput","Quantas mensagens?" if lang=="pt" else "How many messages?",2)
        click("askGo")
        assert c.report and c.report["intent"]
        move(QPointF(835,578))
        focus(395,610,1.54,54,True)
        click("nav_home")
        move(origin)
        frame(14)
    finally:
        proc.stdin.close()
        assert proc.wait(timeout=80)==0
        w.close()
        shiboken6.delete(engine)
        app.processEvents()
    assert dest.stat().st_size>30000
    print("Recorded",lang,frames,"frames",frames/fps,"seconds",dest.stat().st_size,"bytes")
