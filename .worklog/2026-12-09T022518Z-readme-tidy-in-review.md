**Their words:**
code patches landed. with the test comments, also tidy the readme: open with a three line before and after and the video link right under the title, then one headline line that every scored variant passes and the control runs repeat the mistake. one line per row in the jobs and extensions tables, detail stays in how it works. cut the check paragraph under repo layout. known limits one sentence each. stay under 130 lines, nothing new claimed

**What I did:**
- Worked in a fresh clone of main (64f9ecb) in my scratchpad, as before; nothing changed in this checkout but this entry.
- README:
  - put the video placeholder under the title, then a three-line before and after built from the job 1 correction and its recorded control and plugin runs, then a headline line;
  - the headline names the jobs that have control runs (1, 3, 4, 5 and 6), because job 2 has none;
  - made the jobs and extensions rows short, one sentence each, and the known limits one sentence each;
  - dropped the separate Video section and the `./check` paragraph, and moved that paragraph into DECISIONS ("The plan after job 6", `./check`) so the fact still has a home;
  - the README is now 126 lines.
- Before cutting, I checked that every dropped detail already lives in docs/how-it-works.md or DECISIONS.
- Test comments: reworded about 50 comments and docstrings in 25 test files that cited eval variants ("job 3 b", "job 2 a", a named long run and its sha) or dates ("9 Dec"), and pointed two stale README citations at DECISIONS §15 and §16. The tests diff changes only comments and docstrings, and I filtered it to check.
- Left alone: test_evals_* and test_plugin_nominate_scenarios.py, since evals are what they test; dates in fixture data; and undated mentions such as "review, round 1".
- ./test in the clone passed everything except the git hooks check, which fails in any fresh clone.
- Wrote the patch to the shared trials folder (readme-tidy) and checked that it applies to main. Started a stand-in reviewer agent; its result isn't in yet.

**Files changed:** none here except this entry; in the clone, README.md, DECISIONS.md and 25 files under tests/.

**Where it stands:** in review. The patch goes to slice 3 once the review has nothing open.
