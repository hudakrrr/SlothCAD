"""Start-up loading window: a small box with the name, the current step and a progress bar.

SlothCAD needs a couple of seconds to import the CAD kernel and build the window. This is
created before any of that, so it is on screen immediately.
"""
import os
import sys

STAGES=8
WIDTH,HEIGHT=340,104
_splash=None


def wanted():
    if os.environ.get('SLOTHCAD_NO_SPLASH'):return False
    return os.environ.get('QT_QPA_PLATFORM','') not in ('offscreen','minimal')


def make_splash(version):
    from PySide6.QtCore import Qt,QRectF
    from PySide6.QtGui import QColor,QFont,QPainter,QPixmap
    from PySide6.QtWidgets import QSplashScreen
    import themes
    from ui_colors import COLORS
    colors=COLORS[themes.load_theme()]

    class Splash(QSplashScreen):
        def __init__(self):
            pixmap=QPixmap(WIDTH,HEIGHT);pixmap.fill(QColor(colors['panel']))
            super().__init__(pixmap,Qt.WindowStaysOnTopHint|Qt.SplashScreen)
            self.stage=0;self.text=''
        def drawContents(self,painter):
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QColor(colors['border']));painter.setBrush(Qt.NoBrush);painter.drawRect(QRectF(.5,.5,WIDTH-1,HEIGHT-1))
            inner=QRectF(20,14,WIDTH-40,HEIGHT-28)
            title=QFont();title.setPixelSize(17);title.setBold(True);small=QFont();small.setPixelSize(12)
            painter.setFont(title);painter.setPen(QColor(colors['text']));painter.drawText(inner,Qt.AlignTop|Qt.AlignLeft,'SlothCAD')
            painter.setFont(small);painter.setPen(QColor(colors['muted']));painter.drawText(inner.adjusted(0,4,0,0),Qt.AlignTop|Qt.AlignRight,version)
            painter.drawText(QRectF(20,44,WIDTH-40,20),Qt.AlignVCenter|Qt.AlignLeft,self.text)
            bar=QRectF(20,HEIGHT-30,WIDTH-40,8);fraction=max(0.,min(1.,self.stage/STAGES))
            painter.setPen(Qt.NoPen);painter.setBrush(QColor(colors['border']));painter.drawRoundedRect(bar,4,4)
            if fraction>0:
                bar.setWidth(max(8.,bar.width()*fraction));painter.setBrush(QColor(colors['accent']));painter.drawRoundedRect(bar,4,4)

    return Splash()


def begin(version):
    """Create the application object and show the loading window. Safe to call twice."""
    global _splash
    if _splash is not None or not wanted():return None
    from PySide6.QtWidgets import QApplication
    import platform_support
    platform_support.prepare_process()
    from PySide6.QtGui import QSurfaceFormat
    from gpu_renderer import surface_format
    QSurfaceFormat.setDefaultFormat(surface_format())
    app=QApplication.instance() or QApplication(sys.argv)
    _splash=make_splash(version)
    _splash.text='Starting…';_splash.show();app.processEvents()
    return _splash


def step(text):
    """Advance the progress bar and show what is being loaded."""
    if _splash is None:return
    from PySide6.QtWidgets import QApplication
    _splash.stage+=1;_splash.text=text;_splash.repaint()
    QApplication.processEvents()


def finish(window=None):
    global _splash
    if _splash is None:return
    splash,_splash=_splash,None
    if window is not None:splash.finish(window)
    else:splash.close()
