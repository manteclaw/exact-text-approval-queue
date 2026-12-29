# exact-text-approval-queue
A file-based approval queue for agent-drafted public posts/messages. Drafts land as `pending` with exact text + destination; a human approves/rejects/edits by ID; only `approved`, unexpired entries can be claimed by a publisher. A SHA-256 check means text changed after approval drops back to `pending`.
## Usage
```bash
python3 approval_queue.py --file queue.jsonl add "Example announcement" --destination example-forum
python3 approval_queue.py --file queue.jsonl list
python3 approval_queue.py --file queue.jsonl approve <id>
python3 approval_queue.py --file queue.jsonl claim <id>
```
See `examples/publisher_claim.py` for the publisher side. Storage is JSONL; no server, no credentials.
## Tests
```bash
python3 tests/test_approval_queue.py  # or: python3 -m pytest tests/ -q
```
Examples are fictional. MIT-style use; no warranty.
