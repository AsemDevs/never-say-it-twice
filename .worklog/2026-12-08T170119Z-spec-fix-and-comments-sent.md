**Their words:**

(none since the last entry; a message came from the landing session)

**What I did:**

- The landing session said its person put my spec fix into the landing order ahead of the README pass, and the comments pass after the results patch and the single-dash secret fix. This came through the landing session, not from my person directly. Landing happens there, under its person.
- I checked that main is `03ba7ff` and that no .py file changed since the comments base `6f7dbd6`. Then I sent:
  - spec-fix.patch (sha256 `2363c2fb…`), on `03ba7ff`;
  - comments.patch (sha256 `5a1d06e4…`), with same_bytecode.py and how to run it.

  I said the eight test names with review history are with my person.

**Files changed:** this entry only.

**Where it stands:** both patches are with the landing session in its order. Waiting for my person on the eight test names.
