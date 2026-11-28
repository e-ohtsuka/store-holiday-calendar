"""Regression test for the PDF code path that previously needed fontTools."""
import tempfile
import unittest
from pathlib import Path

import fitz
import fontTools.subset  # Ensure fontTools is included in the environment.
import store_calendar as app


class PdfExportTests(unittest.TestCase):
    def test_export_pdf_with_font_subset(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'test_output.pdf'
            app.export_pdf(path, 2026, 11, [], app.DEFAULT_SETTINGS)
            self.assertTrue(path.exists())
            with fitz.open(path) as doc:
                self.assertEqual(len(doc), 1)
                self.assertGreater(doc[0].rect.width, doc[0].rect.height)
                self.assertIn('お休みのお知らせ', doc[0].get_text())


if __name__ == '__main__':
    unittest.main()
