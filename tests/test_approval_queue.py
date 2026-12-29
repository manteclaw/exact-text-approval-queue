import sys,pathlib,tempfile
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]))
from approval_queue import Queue
def raises(fn):
 try: fn()
 except ValueError: return
 raise AssertionError("expected ValueError")
def test_flow():
 with tempfile.TemporaryDirectory() as d:
  q=Queue(f"{d}/q.jsonl"); r=q.add("hello world","example-forum")
  raises(lambda:q.claim(r["id"])); q.approve(r["id"])
  assert q.claim(r["id"])["status"]=="claimed"; raises(lambda:q.claim(r["id"]))
def test_edit_invalidates():
 with tempfile.TemporaryDirectory() as d:
  q=Queue(f"{d}/q.jsonl"); r=q.add("v1","example"); q.approve(r["id"]); q.edit(r["id"],"v2")
  assert q.load()[0]["status"]=="pending"; raises(lambda:q.claim(r["id"]))
def test_expired():
 with tempfile.TemporaryDirectory() as d:
  q=Queue(f"{d}/q.jsonl"); r=q.add("old","example",ttl_hours=-1); q.approve(r["id"]); raises(lambda:q.claim(r["id"]))
if __name__=="__main__":
 test_flow(); test_edit_invalidates(); test_expired(); print("3 passed")
