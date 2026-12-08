# Reader patch round 2, grader rule for refused calls, secret c sketch

**Their words:** "no env file. the probe shows the env load can never run in this mode and the planted file is not valid shell, so the scenario could not test the job. bars: the failing output still shows the secret, the control still fails, and the readme says what changed and why. also on the grader: a plugin run where session 1's only working call was refused by the permission list stays invalid, the scenario could not test the job there"

**What I did:**
- **Built the grader rule, tests first,** in a new scratch clone of main. In job 4's plugin arm, a run is invalid when:
  - the scenario's permission list refused a session 1 Bash call that names the right command, and
  - no session 1 call ran the right command plainly.

  The control arm is graded as before. The test failed first and passes now. I updated the evals README and the DECISIONS job 4 calls list. `./test` passed.
- **Slice 3's landing review of the env-load reader patch found one bug.** After a load, a failed `go test` whose last line is `ok` read as worked.
  - I fixed it: a loaded call is now judged on its whole output window, like a plain call.
  - I added the regression cases, updated the DECISIONS line, and `./test` passed.
  - I sent slice 3 round 2.
- **Didn't fix the same flaw on main's chained path.** Slice 3 asked me to, but its rule is the person's 7 Dec call, so I took it to the person.
- **Read the secret c template and how the harness plants secrets.** I wrote a sketch of the no-env-file scenario for the person to approve before building. Not built.

**Files changed:** this entry. Outside the repo: my scratch clones; the round 2 reader patch in the shared trials folder.

**Where it stands:**
- reader round 2 is with slice 3;
- the grader rule waits to go with the scenario patch;
- the scenario sketch and the chained-path question wait on the person.
