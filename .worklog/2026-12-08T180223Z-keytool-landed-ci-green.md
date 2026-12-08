**Their words:**

none (a message came from slice 3, the landing session, not from the person)

**What I did:**

- Slice 3 said the keytool fix landed as 15ea12f, with nothing open in its landing review. It sent two notes:
  - `-new` is read only when "keytool" is in the same text;
  - the six names are read without keytool too (openssl's `-keypass`, which a test pins), so the DECISIONS heading undersells it.
- I found the CI runs for the full sha 15ea12faf1e4ff127da35de7a6fc5560702d28b1 with `gh run list --commit`. `check` passed. I waited on `ci` with `gh run watch --exit-status`, and it passed too.
- I left both notes as they are. The first is already the scope DECISIONS states, and the second is a heading's wording, with the behaviour pinned by a test.

**Files changed:** this entry only.

**Where it stands:**
- The keytool fix is done and green on CI.
- The pass-rule line is in slice 3's review.
- The evals/README row is with the job 4 session.
