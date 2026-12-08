# Full set 2: causes written; job 3 scope b confirmed, not a plugin fault; nothing built

**Their words:** none since the last entry.

**What I did:**
- **The 6 Sonnet reruns of job 3's scope scenario, variant b, passed 2 of 6.**
  - All four failed reruns kept a folder rule on `books/**`, which also covers `books/analytics/`, where the variant says the rule must not reach.
  - The passing ones used `books/billing/**`, or task cues that match the refund prompt.
  - Across all 9 Sonnet runs, 5 of the 6 fails are that folder choice. One fail is cue words in a form ("refunding") the plugin's start-of-word match can't fit to "refund".
- **The confirmed cause is the model's scope choice, not plugin code.** The only lever on it is the wording that guides scope, which the person ruled out. So I built nothing.
  - A code-side cue-stem match would only touch the one cue-form fail; I offered it to the person rather than building it.
- **Wrote up all three variants under 2 of 3** with evidence. Job 3 moment e and job 4 secret-failure c are scenario limits. I didn't rerun those two, since neither cause is in the plugin and nothing will be touched.
- **Sent slice 3 the result and the table's location.**

**Files changed:** this entry. Outside the repo: a scratch script that prints each scope run's kept rule.

**Where it stands:** done; waiting on the person's calls.
