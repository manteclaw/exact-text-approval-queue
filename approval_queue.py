#!/usr/bin/env python3
"""File-based exact-text approval queue for agent-drafted posts/messages."""
import argparse, hashlib, json, sys, uuid
from datetime import datetime, timezone, timedelta

def now(): return datetime.now(timezone.utc)
def digest(text): return hashlib.sha256(text.encode()).hexdigest()
class Queue:
 def __init__(self,path): self.path=path
 def load(self):
  try: return [json.loads(l) for l in open(self.path) if l.strip()]
  except FileNotFoundError: return []
 def save(self,rows):
  with open(self.path,"w") as f:
   for r in rows: f.write(json.dumps(r)+"\n")
 def add(self,text,destination,ttl_hours=72):
  r={"id":uuid.uuid4().hex[:12],"text":text,"destination":destination,"status":"pending","sha256":digest(text),"created_at":now().isoformat(),"expires_at":(now()+timedelta(hours=ttl_hours)).isoformat()}
  rows=self.load(); rows.append(r); self.save(rows); return r
 def _get(self,rows,i):
  for r in rows:
   if r["id"]==i: return r
  raise KeyError(i)
 def approve(self,i):
  rows=self.load(); r=self._get(rows,i); r["status"]="approved"; r["approved_sha256"]=digest(r["text"]); self.save(rows); return r
 def reject(self,i):
  rows=self.load(); r=self._get(rows,i); r["status"]="rejected"; self.save(rows); return r
 def edit(self,i,text):
  rows=self.load(); r=self._get(rows,i); r["text"]=text; r["sha256"]=digest(text)
  if r.get("approved_sha256")!=r["sha256"]: r["status"]="pending"; r.pop("approved_sha256",None)
  self.save(rows); return r
 def claim(self,i):
  rows=self.load(); r=self._get(rows,i)
  if r["status"]!="approved": raise ValueError(f"not approved: {r['status']}")
  if digest(r["text"])!=r.get("approved_sha256"): r["status"]="pending"; self.save(rows); raise ValueError("text changed after approval; back to pending")
  if datetime.fromisoformat(r["expires_at"])<now(): r["status"]="expired"; self.save(rows); raise ValueError("draft expired")
  r["status"]="claimed"; r["claimed_at"]=now().isoformat(); self.save(rows); return r

def main(argv=None):
 a=argparse.ArgumentParser(description=__doc__); a.add_argument("--file",default="queue.jsonl"); s=a.add_subparsers(dest="cmd",required=True)
 p=s.add_parser("add"); p.add_argument("text"); p.add_argument("--destination",required=True)
 s.add_parser("list")
 for c in ("approve","reject","claim"): p=s.add_parser(c); p.add_argument("id")
 p=s.add_parser("edit"); p.add_argument("id"); p.add_argument("text")
 x=a.parse_args(argv); q=Queue(x.file)
 try:
  out=q.load() if x.cmd=="list" else getattr(q,x.cmd)(*([x.text,x.destination] if x.cmd=="add" else [x.id,x.text] if x.cmd=="edit" else [x.id]))
 except (KeyError,ValueError) as e: print(f"error: {e}",file=sys.stderr); return 1
 print(json.dumps(out,indent=2)); return 0
if __name__=="__main__": sys.exit(main())
