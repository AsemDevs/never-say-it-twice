# The Python check unit is queued behind the reader unit

**Their words:** "after the reader unit: on a machine with no python3, or one older than 3.8, every hook exits quietly and all six jobs are off with no sign. the readme says 3.8 or later but run.sh never checks the version. bar: the session start shows one plain line saying the plugin is off and why, and the hooks still never break the session"

**What I did:**
- **Read the hook launcher.** It steps aside silently when python3 is missing, broken or hangs, and it never checks the version.
- **Sketched the unit** in my reply: a version check in the launcher, one fixed line at session start saying why the plugin is off, and exit 0 always.
- **Built nothing:** the person ordered it after the reader unit, which still waits on their calls.

**Files changed:** this entry.

**Where it stands:** queued. The reader unit still waits on the person's three calls from the last reply.
