import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from csv_inventory_reconcile import reconcile, read_inventory

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.a, self.b = (Path(self.tmp.name)/x for x in ("a.csv","b.csv"))
    def pair(self,a,b):
        self.a.write_bytes(a.encode()); self.b.write_bytes(b.encode())
    def test_counts(self):
        self.pair("id,status\n1,ok\n2,old\n3,ok\n","id,status\n2,new\n3,ok\n4,ok\n")
        r = reconcile(self.a,self.b,"id",True)
        self.assertEqual([r[k] for k in ("records_added","records_removed","records_changed_on_shared_columns","records_unchanged_on_shared_columns")],[1,1,1,1])
        self.assertEqual(r["record_keys"]["changed"], {"2":["status"]})
    def test_schema(self):
        self.pair("id,a,b\n1,x,y\n","c,id,a\nz,1,x\n")
        r = reconcile(self.a,self.b,"id")
        self.assertEqual((r["columns_added"],r["columns_removed"],r["schema_matches"]),(["c"],["b"],False))
        self.assertNotIn("record_keys",r)
    def test_bom_and_newlines(self):
        self.pair('\ufeffid,text\r\n1,"a\nb"\r\n','text,id\r\n"a\nb",1\r\n')
        self.assertEqual(reconcile(self.a,self.b,"id")["records_unchanged_on_shared_columns"],1)
    def test_exact_strings(self):
        self.pair("id,v\n01, x\n","id,v\n01,x\n")
        self.assertEqual(reconcile(self.a,self.b,"id")["records_changed_on_shared_columns"],1)
    def test_duplicate_key(self):
        self.pair("id,v\n1,a\n1,b\n","id,v\n")
        with self.assertRaises(ValueError): read_inventory(self.a,"id")
    def test_blank_key(self):
        self.pair("id,v\n,a\n","id,v\n")
        with self.assertRaises(ValueError): read_inventory(self.a,"id")
    def test_duplicate_header(self):
        self.pair("id,id\n1,2\n","id,v\n")
        with self.assertRaises(ValueError): read_inventory(self.a,"id")
    def test_row_width(self):
        self.pair("id,v\n1\n","id,v\n")
        with self.assertRaises(ValueError): read_inventory(self.a,"id")
    def test_invalid_utf8(self):
        self.a.write_bytes(b"id,v\n1,\xff\n")
        with self.assertRaises(UnicodeError): read_inventory(self.a,"id")
    def test_byte_cap(self):
        self.pair("id,v\n1,abc\n","id,v\n")
        with patch("csv_inventory_reconcile.MAX_BYTES", 5):
            with self.assertRaises(ValueError): read_inventory(self.a,"id")
    def test_row_cap(self):
        self.pair("id,v\n1,a\n2,b\n","id,v\n")
        with patch("csv_inventory_reconcile.MAX_ROWS", 1):
            with self.assertRaises(ValueError): read_inventory(self.a,"id")
    def test_symlink(self):
        self.pair("id,v\n1,a\n","id,v\n")
        link = self.a.with_name("link.csv")
        link.symlink_to(self.a)
        with self.assertRaises(ValueError): read_inventory(link,"id")

if __name__ == "__main__":
    unittest.main()
