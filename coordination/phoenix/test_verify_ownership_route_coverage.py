"""Offline tests for the read-only route coverage verifier."""
import copy, unittest
from verify_ownership_route_coverage import verify
M={"status":"DRAFT_REVIEW_ONLY","routes":[
 {"role":"PHX-CORE","target":"Pisowifi/runtime/","kind":"selective-review"},
 {"role":"PHX-RELEASE","target":".github/workflows/build.yml","kind":"reimplementation-review"},
 {"role":"PHX-RENTAL","target":"Rental/","kind":"manual-file-mapping-required","copy_permitted":False},
 {"role":"PHX-MASTER","target":None,"kind":"coordination-only"}]}
class Tests(unittest.TestCase):
 def test_prefix(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"]); self.assertEqual(e,[]); self.assertEqual(s["covered_count"],1)
 def test_exact_file(self):
  s,e=verify(copy.deepcopy(M),[".github/workflows/build.yml"]); self.assertEqual(e,[]); self.assertEqual(s["covered_count"],1)
 def test_prefix_boundary(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime-old/a"]); self.assertEqual(e,[]); self.assertEqual(s["uncovered_count"],1)
 def test_manual_route_excluded(self):
  s,e=verify(copy.deepcopy(M),["Rental/openwrt/a"]); self.assertEqual(e,[]); self.assertEqual(s["uncovered_count"],1)
 def test_null_target_excluded(self):
  s,e=verify(copy.deepcopy(M),["coordination/phoenix/INDEX.md"]); self.assertEqual(e,[]); self.assertEqual(s["uncovered_count"],1)
 def test_overlap(self):
  m=copy.deepcopy(M); m["routes"].append({"role":"PHX-QA","target":"Pisowifi/","kind":"selective-review"})
  s,e=verify(m,["Pisowifi/runtime/a"]); self.assertEqual(s["ambiguous_count"],1); self.assertTrue(any("multiple" in x for x in e))
 def test_traversal(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/../secret"]); self.assertTrue(e); self.assertEqual(s["changed_path_count"],0)
 def test_duplicate(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a","Pisowifi/runtime/a"]); self.assertTrue(e); self.assertEqual(s["changed_path_count"],1)
 def test_not_authorized(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"]); self.assertEqual(e,[]); self.assertFalse(s["migration_authorized"])
 def test_manifest_status_is_reported(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"]); self.assertEqual(e,[]); self.assertEqual(s["manifest_status"],"DRAFT_REVIEW_ONLY")
if __name__=="__main__": unittest.main()
