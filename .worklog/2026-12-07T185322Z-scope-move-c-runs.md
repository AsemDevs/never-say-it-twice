# Scope move: job 2 c runs on the final code

**Their words:** none since the last entry.

**What I did:**
- **Graded the job 2 c runs** on the scope-move code (`claude-sonnet-5-5`, building evidence):
  - control: fail;
  - plugin: pass.
  - Both leak scans and secrets gates were clean.
- **Checked the plugin run's kept rule:**
  - its anchor moved to `shop/settings.py`;
  - its scope stayed `shop/**`, which already covers the new file, so nothing moved, as designed.
  - This run shows the change breaks nothing in c. The move itself is proven by the unit tests, since no scenario has a rule whose scope misses the code's new place.

**Files changed:** none (this entry only).

**Where it stands:** done on my side except the hand-over. The patch is built once the other session lands job 2 with its fixes, rebased onto what lands.
