"""Publisher side: only claim() approved, unexpired, unedited drafts."""
import sys; sys.path.insert(0,"..")
from approval_queue import Queue
if __name__=="__main__":
 q=Queue("queue.jsonl")
 for r in q.load():
  if r["status"]=="approved":
   claimed=q.claim(r["id"]); print("would publish to",claimed["destination"],":",claimed["text"])
