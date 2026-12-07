**Their words:** none since the last entry.

**What I did:**
- The third fix check on Basics passed the short Secrets section and the spec item.
- It found one bug: the new Known limits line says a passphrase "loses only its first word". When that first word is under 8 characters (`password: correct horse battery staple`), the whole passphrase is kept. The spec item hands the same wrong description to the session that will fix it.
- Nits:
  - the `:=`/`==`/`=>` line overstates, since some such values are dropped;
  - DECISIONS §15 doesn't name these two gaps, though the README points there.
- These are more rounds on the same README secrets text, so I stopped, as CLAUDE.md says, and made no edits. I proposed loose wording ("can be kept, whole or in part") for both places.
- I noticed the patch folder's README has changed: it now lists quoted keys and secret-name parts as fixed. I'm still waiting for the person's "patch updated" before landing it.

**Files changed:** none

**Where it stands:** blocked: waiting for the person's yes on the wording fix.
