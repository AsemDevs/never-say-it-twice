# Spec fix: one false sentence, back for round 1

**Their words:** none since the last entry.

**What I did:**
- The `reviewer` on the spec fix found one false claim. The new sentence "A refused tag draws one ask in any turn" holds only for a tag the parser refuses when no other tag is read. Guard tags in a turn that forbids nothing, store-refused duplicates, and refused tags outside the closing block are only logged. It also contradicts the bullet above it. The other two corrections checked out.
- I took the patch out (the tree is main 03ba7ff, clean) and sent the finding to the finishing session for round 1.
- The job 5 session reported README round 2 done in its clone (job 4 shapes now as examples from the tests; §17 records keep -S with its real cost), waiting for the spec fix's sha to rebase. It also said the single dash secret fix is parked: its fix round left two bypasses (keytool `-NEW`, PowerShell `-Password (ConvertTo-SecureString …)`) and cut ordinary values. It's out of the order until a new patch arrives.

**Files changed:** this entry.

**Where it stands:** waiting for spec fix round 1. Then the README round 2 (rebased), results, comments pass, kept list command.
