**Their words:**

(none since the last entry)

**What I did:**

- The job 5 session sent spoken-secrets.patch (sha 22c42bc4…, on `70165b5`, 8 files); the checksum matches. By its account, the scrubber now drops a secret said in plain words ("the staging password is …", "set the token to …") and keeps ordinary sentences whole ("the primary key is uuid"). It was measured on two blind sets.
- That session's person's two calls reached me through the peer, so I'm asking the person to confirm them. I queued the patch after the env-load reader.
- That session will send a README pass to land last, once the queue is empty.

**Files changed:** none new. Uncommitted: notes/spec.md, README.md (spec boxes, in its fix check).

**Where it stands:** waiting for the spec-boxes fix check, and for the person on the reviewer line and spoken-secrets.
