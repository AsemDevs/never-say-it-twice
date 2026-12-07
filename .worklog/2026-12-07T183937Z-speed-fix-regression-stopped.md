**Their words:**

(none since the last entry)

**What I did:**

- The fix-check stand-in on the speed fix timed 40 adversarial shapes at 100 KB and 200 KB with probes. It reported every pass linear: 0.085 s at most at 200 KB.
- It reported one bypass that my speed fix introduced, reproduced on the clone. A secret flag followed straight by another flag now hides the second flag's value: `ansible-playbook site.yml --ask-pass --become-password hunter2x` and `tool --token --password hunter2x` keep the password. The "word read" mark covered the next flag, so its match was skipped. curl's `-u --user admin:pw` has the same cause. Its controls without the first flag still drop the value.
- This is the third failed check on the flag and curl passes, so per the two-round rule I stopped, made no edits, and asked the person.
- Proposed fix, not built: when the text right after a flag starts with `-`, skip it without reading a word or moving the mark, so the next flag is matched as before. I checked by reading that this stays linear on glued shapes like `-u-a'b'-u-a'b'…`, because no word starting with `-` is read at all. Test first with the stand-in's four leak cases and its controls, then one fix check.

**Files changed:** this entry only. Nothing changed in the clone since the fix check.

**Where it stands:** blocked on the person: "yes flag mark fix", or another call.
