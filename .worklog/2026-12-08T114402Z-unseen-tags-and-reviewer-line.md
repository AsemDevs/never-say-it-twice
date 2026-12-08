**Their words:**

(none since the last entry)

**What I did:**

- The finishing session sent two patches; both checksums match.
  - unseen-tags.patch (sha 8ea3e273…, on `bb4a9c4`) replaces the held no-add-tag patch, which I dropped. By that session's account, every `<nsit` tag is either kept when clear or told back once with the right form. I queued it after walk-budget.
  - reviewer-line-shell.patch (sha bbacf401…) widens reviewer.md's "bypassed or misfire" clause: for code that reads shell commands or paths, check what reaches it from outside the text (working folder, earlier calls, stdin, heredocs, patterns with no fixed prefix). That session's person's yes reached me through the peer, so I'm asking the person.
- That session confirmed the smaller shell-block will keep main's own-files deny as it is.

**Files changed:** none new. Uncommitted: notes/spec.md (under review).

**Where it stands:** waiting for the spec-boxes reviewer, and for the person on the reviewer line and the env-load reader.
