import unittest
from unittest.mock import patch
import jsonl_audit as j
import sequence_gap as s
class JsonLines(unittest.TestCase):
    def test_good(self): self.assertEqual(j.audit(b'{"a":1}\n{"b":2}\n')["valid_objects"],2)
    def test_duplicate_nested(self): self.assertEqual(j.audit(b'{"a":{"b":1,"b":2}}')["duplicate_keys"],1)
    def test_bad_inputs(self):
        r=j.audit(b'\n[]\n{"x":NaN}\n\xff\n{"a":}\n')
        self.assertEqual([r[k] for k in ("blank","non_object","malformed_json","invalid_utf8")],[1,1,2,1])
        self.assertEqual(sum(v for k,v in r.items() if k!="lines"),r["lines"])
    def test_line_and_total_limits(self):
        with patch.object(j,"MAX_LINE",2): self.assertEqual(j.audit(b'{"x":1}')["oversized"],1)
        with patch.object(j,"MAX_BYTES",2):
            with self.assertRaises(ValueError): j.audit(b"123")
    def test_empty(self): self.assertEqual(j.audit(b"")["lines"],0)
    def test_crlf(self): self.assertEqual(j.audit(b'{"x":1}\r\n')["valid_objects"],1)
class Sequence(unittest.TestCase):
    def test_gap_duplicate_order(self):
        r=s.audit(b"1\n4\n2\n4\n")
        self.assertEqual((r["internal_gap_ranges"],r["duplicate_rows"],r["descending_adjacent_valid_pairs"]),([[3,3]],1,1))
    def test_huge_gap_not_expanded(self):
        r=s.audit(b"0\n9223372036854775807")
        self.assertEqual(r["unobserved_internal_ids"],9223372036854775806)
    def test_bad(self):
        self.assertEqual(s.audit(b"1\n-1\n01\n\n9223372036854775808\n")["invalid_rows"],4)
    def test_crlf(self): self.assertEqual(s.audit(b"1\r\n2\r\n")["valid_rows"],2)
    def test_empty(self): self.assertIsNone(s.audit(b"")["first_observed"])
    def test_size_limit(self):
        with patch.object(s,"MAX_BYTES",1):
            with self.assertRaises(ValueError): s.audit(b"123")
if __name__=="__main__": unittest.main()
