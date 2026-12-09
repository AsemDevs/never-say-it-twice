**Their words:** (none since the last entry)

**What I did:** The light reviewer on the folder fix finished with nothing open on its four checks, but audit's bug (an absolute `cd` written into rule files) holds the patch. I unstaged it by restoring its five changed files from HEAD and removing its two new test files. I didn't use a plain reset, which would have deleted staged work-log entries. The tree now equals main (6ec3fab) apart from the work-log entries, which stay as they are and go in with the next commit.

**Files changed:** none in the repo; the folder fix's files are back to main.

**Where it stands:** waiting for job 4's fixed folder patch with a clean audit review. If it can't land in time, the person's rule is to ship without it and add it to known limits.
