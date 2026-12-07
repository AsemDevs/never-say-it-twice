**Their words:**

yes fix the section 9 line. leave the tested section as it is, it gets the final 3 run table when job 4's set is done. then prove and hand over

**What I did:**

- The fix-check stand-in found nothing open in the rebased README lines. Its probe confirmed the new merged-branch limit.
- Main had moved to `f2a0269` (the slice 3 session's spec checkbox update), so the spec part of the patch no longer applied. Rebuilt the patch on a fresh clone of `f2a0269`:
  - README and plugin descriptions, as reviewed;
  - the spec boxes ticked again on the new spec: README parts for jobs 2, 3 and 4, and the scope list's "README for jobs 2 to 5".
- Per the person, corrected the merged-branch known limit in DECISIONS §9, from the fix check's probe results. That line has had no review of its own, and I said so in the hand-over.
- Per the person, left "How it was tested" as it is.
- The fresh clone with the patch passed `./test`, all seven checks.
- Saved the patch to the hand-over folder (`readme-jobs-2-5.patch`) with a README, and removed my superseded earlier patch from it.
- Sent it to the slice 3 session to land.

**Files changed:** this entry only, in this checkout. In the trials folder: `readme-jobs-2-4/readme-jobs-2-5.patch` and `readme-jobs-2-4/README.md`; `readme-jobs-2-4.patch` removed.

**Where it stands:** handed over. The slice 3 session lands it.
