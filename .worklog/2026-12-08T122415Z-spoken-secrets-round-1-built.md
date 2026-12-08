**Their words:**

yes shell check as proposed. one thing: when no tool is named on the rule, don't tell claude to undo blindly, a generated file must not get deleted. order: spoken secrets fixes, then the shell check, then colon passphrases, then the readme. spoken secrets: fix bugs, list the hard shapes. and when my words mention a password, token, key or secret, don't quote them in the said line at all, keep who and when

**What I did:**

- Spoken-secrets fix round 1. I worked in my scratchpad clone, with the spoken-secrets patch applied on main 01db7de. Tests came first: they check the exact output, and all the new ones failed before the fix.
- I fixed the bugs from slice 3's review:
  - names and references are kept: `$DEPLOY_TOKEN`, `${DB_PASSWORD}`, an `ALL_CAPS_NAME`, paths, `users:v2`, `Ctrl+Shift+P`, `ed25519`, a code word in backticks;
  - possessives and plurals no longer read as "is";
  - a value is cut whole, with a symbol or bracket inside it, a `!` at its end, two spaces between words, and no six-word cap;
  - two shapes now go: `is:`, and a name joined by `_` (`DB_PASSWORD`).
- The person's call is to list the harder shapes as known limits, in DECISIONS and README.
- The person's new call on the said line: it reads `said: [not quoted: it mentions a secret] (who, date)`, and an `end` tag's retired why does the same.
- The blind check now counts a passphrase as kept when any word of it is left. On that count the old second set had one more miss.
- A general-purpose helper wrote a third, fresh blind set. Before its fixes: 5 of 60 kept, 1 of 80 changed. After fixing the causes: 0 and 0 on the second and third sets. Set 3 is in a spoken-blind folder in the shared trials folder, sha-256 2a8fbafad37410b1e843131aad463d9a7f9d740f8893bbcd493ad317b962064b.
- I answered slice 3's status request.
- The shell-check note ("don't tell claude to undo blindly") is kept for that unit.

**Files changed:** none in this checkout except this entry. In the clone: solution/hooks/nsit/scrub.py, store.py, main.py, DECISIONS.md, README.md, tests/test_plugin_scrub.py, test_plugin_store.py, test_plugin_hooks.py, test_plugin_ending.py, test_plugin_spoken_blind.py.

**Where it stands:** not finished. The full ./test is running in the clone, then the reviewer, then the patch goes to slice 3. After that come the shell check, then colon passphrases, then the README.
