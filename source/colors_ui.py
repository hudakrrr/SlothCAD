"""Settings > Appearance: the theme and a colour picker for every interface colour."""
from PySide6.QtCore import Qt,QSize
from PySide6.QtGui import QColor,QIcon,QPainter,QPen,QPixmap
from PySide6.QtWidgets import (QColorDialog,QComboBox,QDialog,QDialogButtonBox,QGridLayout,QGroupBox,QLabel,
                               QPushButton,QScrollArea,QToolButton,QVBoxLayout,QWidget)
import themes
import ui_colors
from i18n import tr


def swatch(value):
    pixmap=QPixmap(44,22);pixmap.fill(Qt.transparent);painter=QPainter(pixmap);painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(QPen(QColor(128,128,128),1));painter.setBrush(QColor(value));painter.drawRoundedRect(1,1,42,20,4,4);painter.end()
    return QIcon(pixmap)


class AppearanceDialog(QDialog):
    """Changes show at once in the whole window; Cancel puts everything back."""
    def __init__(self,window):
        super().__init__(window);self.window_=window;self.setWindowTitle(tr('Settings · Appearance'))
        self.before=(window.theme,ui_colors.overrides());self.rows={}
        layout=QVBoxLayout(self);layout.setContentsMargins(24,24,24,24);layout.setSpacing(14)
        layout.addWidget(QLabel(tr('SLOTHCAD  /  APPEARANCE')))
        self.choice=QComboBox();self.choice.addItem(tr('Light'),'light');self.choice.addItem(tr('Dark'),'dark')
        self.choice.setCurrentIndex(max(0,self.choice.findData(window.theme)));layout.addWidget(self.choice)
        note=QLabel(tr('Click a colour to change it. Each theme has its own colours, remembered for every project and the next launch.'))
        note.setWordWrap(True);layout.addWidget(note)
        content=QWidget();column=QVBoxLayout(content);column.setContentsMargins(0,0,8,0);groups={}
        for key,group,label,*_ in ui_colors.PALETTE:
            if group not in groups:
                box=QGroupBox(tr(group));grid=QGridLayout(box);grid.setColumnStretch(0,1);column.addWidget(box);groups[group]=grid
            grid=groups[group];row=grid.rowCount();name=QLabel(tr(label));name.setWordWrap(True)
            pick=QPushButton();pick.setIconSize(QSize(44,22));pick.setMinimumWidth(140);pick.setAccessibleName(tr(label));pick.setAutoDefault(False)
            reset=QToolButton();reset.setText('↺');reset.setToolTip(tr('Default colour'));reset.setAccessibleName(tr('Default colour')+': '+tr(label))
            pick.clicked.connect(lambda checked=False,k=key:self.pick(k));reset.clicked.connect(lambda checked=False,k=key:self.set_color(k,None))
            grid.addWidget(name,row,0);grid.addWidget(pick,row,1);grid.addWidget(reset,row,2);self.rows[key]=(pick,reset)
        column.addStretch();scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(content)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff);layout.addWidget(scroll,1)
        buttons=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel);layout.addWidget(buttons)
        self.reset_all=buttons.addButton(tr('Default colours'),QDialogButtonBox.ResetRole);self.reset_all.setAutoDefault(False)
        buttons.button(QDialogButtonBox.Save).setText(tr('Save'));buttons.button(QDialogButtonBox.Cancel).setText(tr('Cancel'))
        buttons.accepted.connect(self.accept);buttons.rejected.connect(self.reject);self.reset_all.clicked.connect(self.reset_theme)
        self.choice.currentIndexChanged.connect(lambda _:self.show_look());self.refresh()
        self.resize(500,min(720,self.screen().availableGeometry().height()-80))

    def theme(self):return self.choice.currentData()

    def refresh(self):
        colors=ui_colors.COLORS[self.theme()];defaults=ui_colors.DEFAULTS[self.theme()]
        for key,(pick,reset) in self.rows.items():
            pick.setText(colors[key]);pick.setIcon(swatch(colors[key]));reset.setEnabled(colors[key]!=defaults[key])
        self.reset_all.setEnabled(any(reset.isEnabled() for _,reset in self.rows.values()))

    def show_look(self):self.refresh();self.window_.apply_look(self.theme())

    def set_color(self,key,value):ui_colors.set_color(self.theme(),key,value);self.show_look()

    def pick(self,key):
        label=next(entry[2] for entry in ui_colors.PALETTE if entry[0]==key)
        value=QColorDialog.getColor(QColor(ui_colors.COLORS[self.theme()][key]),self,tr(label))
        if value.isValid():self.set_color(key,value.name())

    def reset_theme(self):
        values=ui_colors.overrides();values[self.theme()]={};ui_colors.set_overrides(values);self.show_look()

    def accept(self):
        themes.save_colors();self.window_.change_theme(self.theme());super().accept()

    def reject(self):
        theme,values=self.before
        if self.theme()!=theme or ui_colors.overrides()!=values:
            ui_colors.set_overrides(values);self.window_.apply_look(theme)
        super().reject()
