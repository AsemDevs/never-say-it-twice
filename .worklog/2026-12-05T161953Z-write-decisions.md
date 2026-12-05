**Their words:**

> now write DECISIONS.md with everything we settled, including what you decided yourself: options, choice and why for each, with doc links or test results. include the hook language, i'm thinking python standard library behind a small sh launcher that checks python3 and steps aside if it's missing, argue if you see better. and decide whether the plugin itself ever calls a model or the network, because the submission form asks and the readme has to match. don't build anything yet, i'll review it first.

**What I did:**

- I asked the advisor model how to shape the document. It said to mark who decided each point and how strong the evidence is, to make the no-model/no-network answer honest about the extra context and turns the plugin causes, and to settle a few gaps: how a broken rule is detected, where the override grant lives, loose vs exact typed acceptance, and scope written in only one place.
- I checked this machine's python3: Homebrew 3.14 and the system 3.9.6. Starting Python with the modules we need takes 0.02 to 0.05 seconds.
- I wrote DECISIONS.md at the top of the repo, covering 20 decisions. Each one gives options, the choice, why, and doc links or test results, and says who decided it: agreed together, decided by me, or deferred. It also has a six-jobs overview, five build checks, three questions for the hackathon Slack, and a deferred list.
- I kept their Python plan with conditions: the launcher must show a visible notice when Python is missing, must handle the macOS python3 stub (from memory, not tested), and a crash must never block.
- I decided the plugin makes no model or network calls of its own, and wrote text for the submission form and README that says so and mentions the extra context and the occasional extra turn it causes.
- I ran `./check`. The secret and privacy checks pass.

**Files changed:** DECISIONS.md (new)

**Where it stands:** Waiting for them to review DECISIONS.md. Nothing is built.
