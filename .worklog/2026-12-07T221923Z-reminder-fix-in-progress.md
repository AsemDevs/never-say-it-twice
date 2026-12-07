**Their words:**

(none since the last entry)

**What I did:**

- The job 5 session reported on the reminder fix, built on `6fbf78c`:
  - every `store.add` refusal is now told back once, on the first stop, except "unusable date", "no source" and "a lesson needs…", which come from the plugin's own note;
  - the after-block branch is unchanged;
  - its eval set is running, and the patch comes after.
- I asked it to cover the after-block case in its README: a refused tag added after the no-tag ask is still only logged, which bears on the person's "nothing i say is lost silently".

**Files changed:** none

**Where it stands:** waiting for the reminder-fix patch.
