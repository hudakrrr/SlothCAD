"""Named interface colours: defaults, the user's changes, storage and the settings dialog."""
import os,tempfile,unittest
from unittest.mock import patch
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication
import i18n,splash,themes,ui_colors
from app import Window
from colors_ui import AppearanceDialog


class UiColorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'SLOTHCAD_CONFIG_DIR':self.folder.name});self.env.start()
        ui_colors.set_overrides({});self.w=Window();self.w.change_theme('dark')
    def tearDown(self):
        ui_colors.set_overrides({});self.w.deleteLater();self.app.processEvents();self.env.stop();self.folder.cleanup()

    def test_defaults_are_valid_and_translated(self):
        for key,group,label,light,dark in ui_colors.PALETTE:
            self.assertTrue(ui_colors.valid(light) and ui_colors.valid(dark),key)
            self.assertIn(group,i18n.HU);self.assertIn(label,i18n.HU)
        self.assertEqual(len(set(ui_colors.KEYS)),len(ui_colors.PALETTE))

    def test_changes_are_stored_and_loaded_per_theme(self):
        ui_colors.set_color('dark','accent','#123456');themes.save_colors();ui_colors.set_overrides({})
        themes.load_theme()
        self.assertEqual(ui_colors.COLORS['dark']['accent'],'#123456')
        self.assertEqual(ui_colors.COLORS['light']['accent'],ui_colors.DEFAULTS['light']['accent'])

    def test_broken_settings_fall_back_to_the_defaults(self):
        settings=themes.app_settings();settings.setValue('appearance/colors','{"dark":{"accent":"red;}","nope":"#ffffff","text":5}}');settings.sync()
        themes.load_theme();self.assertEqual(ui_colors.overrides(),{'light':{},'dark':{}})
        settings.setValue('appearance/colors','not json');settings.sync();themes.load_theme();self.assertEqual(ui_colors.overrides(),{'light':{},'dark':{}})

    def test_body_colour_follows_the_setting_unless_the_body_has_its_own(self):
        ui_colors.set_color('dark','body','#00aa00');self.w.apply_look('dark')
        np_rgb=list(self.w.workspace.body_material(0)[0]);self.assertEqual(np_rgb,[0,170,0])
        self.assertAlmostEqual(self.w.doc.body_color(0)[1],170/255)
        self.w.doc.display['materials']={'0':{'color':'#ff0000','finish':'matte'}}
        self.assertEqual(self.w.doc.body_color(0),(1.,0.,0.))

    def test_cancel_restores_and_save_keeps(self):
        dialog=AppearanceDialog(self.w)
        with patch('colors_ui.QColorDialog.getColor',return_value=QColor('#112233')):dialog.rows['accent'][0].click()
        self.assertIn('#112233',self.app.styleSheet());dialog.choice.setCurrentIndex(0);self.assertEqual(self.w.theme,'light')
        dialog.reject();self.assertEqual(self.w.theme,'dark');self.assertNotIn('#112233',self.app.styleSheet())
        dialog=AppearanceDialog(self.w);dialog.set_color('accent','#112233');dialog.accept();ui_colors.set_overrides({})
        themes.load_theme();self.assertEqual(ui_colors.color('accent'),'#112233')
        dialog=AppearanceDialog(self.w);dialog.reset_all.click();dialog.accept();self.assertEqual(ui_colors.overrides()['dark'],{})

    def test_loading_window_is_small(self):
        window=splash.make_splash('1.0');self.assertLess(window.width(),400);self.assertLess(window.height(),150);window.deleteLater()


if __name__=='__main__':unittest.main()
