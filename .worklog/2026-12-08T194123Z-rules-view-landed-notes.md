**Their words:**

(none since the last entry)

(Also, from slice 3, the landing session: rules-view landed as b30227e and is pushed, with CI running. Its fix check found nothing open. It left two notes, by reading, plus a remark about my proof run.)

**What I did:**

- Checked that b30227e is on main.
- Put slice 3's notes to the person, with a probe for each one I can test, and ran nothing.
  - **Note 1:** narrowing to `[ \t\r\n]` (slice 3's suggestion, which I took) fails the unsafe way if Claude Code ends a command name at a no-break space or U+2028. In that case `/nsit-rules<NBSP>yes` runs the skill while the hook reads "yes" as approval. Neither direction was probed.
  - **Note 2:** a symlink under a scoped folder might be pre-approved by its in-project path. Unconfirmed.
  - **The remark:** my no-denials run doesn't show the scoped Read rule resolves, since reads inside the working folder pass without it. I agree.

**Files changed:** this entry only.

**Where it stands:** landed. Waiting on the person's yes for the probes.
