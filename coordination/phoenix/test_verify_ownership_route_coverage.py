"""Offline tests for the read-only route coverage verifier."""
import copy, unittest
from verify_ownership_route_coverage import verify
M={"status":"DRAFT_REVIEW_ONLY","source_ref":"a"*40,"destination_candidate_sha":"b"*40,"routes":[
 {"role":"PHX-CORE","source":"src/Pisowifi/runtime/","target":"Pisowifi/runtime/","kind":"selective-review"},
 {"role":"PHX-RELEASE","source":".github/workflows/build.yml","target":".github/workflows/build.yml","kind":"reimplementation-review"},
 {"role":"PHX-RENTAL","source":"src/Rental/","target":"Rental/","kind":"manual-file-mapping-required","copy_permitted":False},
 {"role":"PHX-MASTER","source":"coordination/phoenix/","target":None,"kind":"coordination-only"}]}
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
  m=copy.deepcopy(M); m["routes"].append({"role":"PHX-QA","source":"qa/tests/","target":"Pisowifi/","kind":"selective-review"})
  s,e=verify(m,["Pisowifi/runtime/a"]); self.assertEqual(s["ambiguous_count"],1); self.assertTrue(any("multiple" in x for x in e))
 def test_traversal(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/../secret"]); self.assertTrue(e); self.assertEqual(s["changed_path_count"],0)
 def test_duplicate(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a","Pisowifi/runtime/a"]); self.assertTrue(e); self.assertEqual(s["changed_path_count"],1)
 def test_not_authorized(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"]); self.assertEqual(e,[]); self.assertFalse(s["migration_authorized"])
 def test_manifest_status_is_reported(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"]); self.assertEqual(e,[]); self.assertEqual(s["manifest_status"],"DRAFT_REVIEW_ONLY")
 def test_pin_checks_opt_in(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"]); self.assertEqual(e,[]); self.assertEqual(s["source_head_status"],"NOT_CHECKED"); self.assertEqual(s["destination_head_status"],"NOT_CHECKED")
 def test_matching_live_pins_pass(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"],source_head="a"*40,destination_head="b"*40)
  self.assertEqual(e,[]); self.assertEqual(s["source_head_status"],"MATCH"); self.assertEqual(s["destination_head_status"],"MATCH")
 def test_source_pin_differs_from_live_head(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"],source_head="c"*40)
  self.assertEqual(s["source_head_status"],"DIFFERS"); self.assertTrue(any("differs from live source head" in x for x in e))
 def test_destination_pin_differs_from_live_head(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"],destination_head="c"*40)
  self.assertEqual(s["destination_head_status"],"DIFFERS"); self.assertTrue(any("differs from live destination PR head" in x for x in e))
 def test_invalid_live_pin_is_rejected(self):
  s,e=verify(copy.deepcopy(M),["Pisowifi/runtime/a"],source_head="not-a-sha")
  self.assertEqual(s["source_head_status"],"INVALID_INPUT"); self.assertTrue(any("source_head must" in x for x in e))
 def test_unknown_role_is_rejected_and_cannot_cover(self):
  m=copy.deepcopy(M); m["routes"].append({"role":"PHX-UNKNOWN","target":"Unknown/","kind":"selective-review"})
  s,e=verify(m,["Unknown/file"]); self.assertEqual(s["uncovered_count"],1); self.assertEqual(s["covered_count"],0)
  self.assertTrue(any("registered Phoenix role" in x for x in e)); self.assertFalse(s["migration_authorized"])
 def test_all_is_not_an_owner_route(self):
  m=copy.deepcopy(M); m["routes"].append({"role":"ALL","target":"Shared/","kind":"selective-review"})
  s,e=verify(m,["Shared/file"]); self.assertEqual(s["uncovered_count"],1); self.assertEqual(s["covered_count"],0)
  self.assertTrue(any("registered Phoenix role" in x for x in e)); self.assertFalse(s["migration_authorized"])
 def test_unsafe_source_traversal_is_rejected_and_cannot_cover(self):
  m=copy.deepcopy(M); m["routes"].append({"role":"PHX-CORE","source":"../outside/","target":"External/","kind":"selective-review"})
  s,e=verify(m,["External/file"]); self.assertEqual(s["uncovered_count"],1); self.assertEqual(s["covered_count"],0)
  self.assertTrue(any("source unsafe" in x for x in e)); self.assertFalse(s["migration_authorized"])
 def test_absolute_source_is_rejected_and_cannot_cover(self):
  m=copy.deepcopy(M); m["routes"].append({"role":"PHX-CORE","source":"/outside/","target":"External/","kind":"selective-review"})
  s,e=verify(m,["External/file"]); self.assertEqual(s["uncovered_count"],1); self.assertEqual(s["covered_count"],0)
  self.assertTrue(any("source unsafe" in x for x in e))
 def test_missing_source_is_rejected_and_cannot_cover(self):
  m=copy.deepcopy(M); m["routes"][0].pop("source")
  s,e=verify(m,["Pisowifi/runtime/a"]); self.assertEqual(s["uncovered_count"],1); self.assertEqual(s["covered_count"],0)
  self.assertTrue(any("source is missing" in x for x in e))
 def test_target_traversal_is_rejected_and_cannot_cover(self):
  m=copy.deepcopy(M); m["routes"].append({"role":"PHX-CORE","source":"safe/source/","target":"../outside/","kind":"selective-review"})
  s,e=verify(m,["outside/file"]); self.assertEqual(s["uncovered_count"],1); self.assertEqual(s["covered_count"],0)
  self.assertTrue(any("target unsafe" in x for x in e)); self.assertFalse(s["migration_authorized"])
 def test_absolute_target_is_rejected_and_cannot_cover(self):
  m=copy.deepcopy(M); m["routes"].append({"role":"PHX-CORE","source":"safe/source/","target":"/outside/","kind":"selective-review"})
  s,e=verify(m,["outside/file"]); self.assertEqual(s["uncovered_count"],1); self.assertEqual(s["covered_count"],0)
  self.assertTrue(any("target unsafe" in x for x in e))
 def test_target_with_backslash_is_rejected_and_cannot_cover(self):
  m=copy.deepcopy(M); m["routes"].append({"role":"PHX-CORE","source":"safe/source/","target":"outside\\nested/","kind":"selective-review"})
  s,e=verify(m,["outside/nested/file"]); self.assertEqual(s["uncovered_count"],1); self.assertEqual(s["covered_count"],0)
  self.assertTrue(any("target unsafe" in x for x in e))
if __name__=="__main__": unittest.main()
