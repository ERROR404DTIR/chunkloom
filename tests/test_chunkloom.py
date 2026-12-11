import tempfile, unittest
from pathlib import Path
from main import split, verify, join

class Tests(unittest.TestCase):
 def test_roundtrip_and_corruption(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d); src=r/'in.bin'; src.write_bytes(bytes(range(256))*8)
   parts=r/'parts'; split(src,parts,301); self.assertEqual(verify(parts)['source_size'],src.stat().st_size)
   dst=r/'out.bin'; join(parts,dst); self.assertEqual(src.read_bytes(),dst.read_bytes())
   (parts/'part-00001.bin').write_bytes(b'bad')
   with self.assertRaises(ValueError): verify(parts)
 def test_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d); src=r/'in'; src.write_bytes(b'abc'); parts=r/'parts'; split(src,parts,2)
   dst=r/'out'; dst.write_bytes(b'keep')
   with self.assertRaises(FileExistsError): join(parts,dst)
   self.assertEqual(dst.read_bytes(),b'keep')
if __name__=='__main__': unittest.main()
