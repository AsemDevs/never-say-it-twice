**Their words:**

(none since the last entry)

**What I did:**

- The Stop hook asked for `./test` in this checkout. I declined, because a run here would stamp the slice 3 session's tree, and pointed to the clone's passing run.
- The review stand-in checked the rebased lines against main at `0bc5458` and found one wrong limit, shown with probes. The Known limits line said a branch cut from another one has no commit of its own, but such a branch ends by itself. A lower branch also keeps its proof if the plugin saw it with its own work earlier. Everything else held: no conflict markers, the merged-branch bullets, stale-line proposals, the file rows, the lock list, "Never touched", and the plugin description.
- Fix round 1:
  - reworded the limit as "a branch the plugin never saw with a commit of its own";
  - took two of its notes: "Left alone" moved back under the session-start checks, and "no main or master" became "no main to check".
- Left for the person: DECISIONS §9's known limits has the same wrong wording, and that file isn't in this patch.
- The clone's `./test` passed all seven checks.
- Started a fresh fix-check stand-in on those lines. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `README.md`.

**Where it stands:** waiting for the fix check.
