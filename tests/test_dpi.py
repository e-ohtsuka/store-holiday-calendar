"""DPI helper tests without a physical Windows display."""
import sys
import unittest
from types import SimpleNamespace
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import store_calendar as app


class FakeWindow:
    def __init__(self, w=3840, h=2160, dpi=144):
        self.w, self.h, self.dpi = w, h, dpi
        self.actual_geometry = None
        self.minimum = None

    def winfo_screenwidth(self):
        return self.w

    def winfo_screenheight(self):
        return self.h

    def winfo_fpixels(self, value):
        if value != '1i':
            raise ValueError(value)
        return self.dpi

    def geometry(self, size):
        self.actual_geometry = size

    def minsize(self, a, b):
        self.minimum = (a, b)


class DpiTests(unittest.TestCase):
    def test_non_windows_does_not_change_awareness(self):
        with mock.patch.object(app.sys, 'platform', 'linux'):
            self.assertFalse(app.enable_windows_dpi_awareness())
            self.assertEqual(app.window_dpi_factor(FakeWindow()), 1.0)

    def test_windows_system_awareness_call(self):
        dpi_api = mock.Mock(return_value=0)
        windll = SimpleNamespace(shcore=SimpleNamespace(SetProcessDpiAwareness=dpi_api))
        with mock.patch.object(app.sys, 'platform', 'win32'), \
             mock.patch('ctypes.windll', windll, create=True):
            self.assertTrue(app.enable_windows_dpi_awareness())
        dpi_api.assert_called_once_with(1)

    def test_manifest_awareness_is_not_overridden(self):
        dpi_api = mock.Mock(return_value=-2147024891)
        legacy_api = mock.Mock()
        windll = SimpleNamespace(shcore=SimpleNamespace(SetProcessDpiAwareness=dpi_api),
                                 user32=SimpleNamespace(SetProcessDPIAware=legacy_api))
        with mock.patch.object(app.sys, 'platform', 'win32'), \
             mock.patch('ctypes.windll', windll, create=True):
            self.assertTrue(app.enable_windows_dpi_awareness())
        legacy_api.assert_not_called()

    def test_nominal_window_at_150percent(self):
        win = FakeWindow()
        with mock.patch.object(app.sys, 'platform', 'win32'):
            factor = app.set_dpi_aware_window_size(win, 930, 790, 590, 470, 90, 110)
        self.assertEqual(factor, 1.5)
        self.assertEqual(win.actual_geometry, '1395x1185')
        self.assertEqual(win.minimum, (885, 705))

    def test_small_monitor_does_not_exceed_screen(self):
        win = FakeWindow(1280, 720, 144)
        with mock.patch.object(app.sys, 'platform', 'win32'):
            app.set_dpi_aware_window_size(win, 930, 790, 590, 470, 90, 110)
        self.assertEqual(win.actual_geometry, '1145x555')
        self.assertEqual(win.minimum, (885, 555))


if __name__ == '__main__':
    unittest.main()
