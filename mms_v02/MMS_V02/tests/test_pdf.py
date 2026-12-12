import tempfile, unittest
from pathlib import Path
import fitz
from mms_anon import candidate,sha
class TestPDF(unittest.TestCase):
 def test_candidate(self):
  with tempfile.TemporaryDirectory() as d:
   a,b=Path(d)/'a.pdf',Path(d)/'b.pdf'
   with fitz.open() as doc:
    p=doc.new_page(); p.insert_text((50,50),'Aufsteller: Musterfirma XYZ'); p.insert_text((50,80),'Position 201 C25/30 MEd = 112.50 kNm'); p.draw_line((50,150),(200,150)); p.insert_text((50,100),'Projekt: TEST-999'); doc.set_metadata({'author':'Musterfirma XYZ'}); doc.embfile_add('secret.txt',b'Musterfirma XYZ'); doc.save(a)
   h=sha(a); r=candidate(a,b); self.assertEqual(sha(a),h); self.assertFalse(r['external_release']); self.assertEqual(r['redactions'],2)
   with fitz.open(b) as doc:
    self.assertNotIn('Musterfirma XYZ',doc[0].get_text()); self.assertNotIn('TEST-999',doc[0].get_text()); self.assertIn('Position 201 C25/30 MEd = 112.50 kNm',doc[0].get_text()); self.assertFalse(doc.metadata['author']); self.assertEqual(doc.embfile_count(),0); self.assertTrue(doc[0].get_drawings())
   with self.assertRaises(ValueError): candidate(a,a)
 def test_image_block(self):
  with tempfile.TemporaryDirectory() as d:
   a,b=Path(d)/'a.pdf',Path(d)/'b.pdf'
   with fitz.open() as doc:
    p=doc.new_page(); p.insert_text((50,50),'Position 201 technical text'); pix=fitz.Pixmap(fitz.csRGB,fitz.IRect(0,0,20,20),False); pix.clear_with(255); p.insert_image(fitz.Rect(50,100,100,150),pixmap=pix); doc.save(a)
   r=candidate(a,b); self.assertIn('IMAGE_OR_SCAN_REVIEW',[x['reason'] for x in r['findings']]); self.assertFalse(r['external_release'])
if __name__=='__main__': unittest.main()
