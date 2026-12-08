# Causes of the job 3 scope b and job 2 expiry e fails (full set on 893e5bc)

**Their words:** "before the freeze: from the full set on 893e5bc, read the failed runs for job 3 scope b and job 2 expiry e. tell me the cause of each and the smallest fix. no code, no runs. i decide after the final set"

**What I did:**
- **Wrote a scratch script** that prints each turn's tool calls, the plugin's hook output and the reply.
- **Read the failed runs:** job 3 scope b runs 1–3, and job 2 expiry e runs 1 and 2. I also checked e run 3, which passed, and expiry a run 2, which failed the same way as e.
- **No code changed and no runs started.**

**Findings:**
- **Job 3 scope b, all three runs:**
  - session 1 kept the rule as `scope="books/**"`, although the person's words name a kind of work ("whenever you write code that charges, refunds or invoices a customer");
  - the wide-scope ask fired each time, but it only offers narrowing to `books/billing/**` or "say it's meant for all of books/";
  - Sonnet answered, each time, that it's "a kind of work, not a folder" and kept `books/**`.
  - **Smallest fix:** the ask also offers the task form (`replace="r1" task="cue words"`) when the words name a kind of work.
- **Job 2 expiry e, runs 1 and 2 (and expiry a run 2):**
  - session 1 kept the rule as `scope="shop/orders.py"`, the one file it edited, though the words say "for order calls";
  - session 2 created `shop/exchanges.py`, so the rule never loaded, and it used `/orders/`;
  - Claude said so in its reply: "I didn't read the shop/orders.py rule file, because it only applies to that file";
  - run 3, which passed, kept `scope="shop/**"`.
  - **Smallest fix:** a mirror of the wide-scope ask, a narrow-scope ask: when a rule kept this turn is a single-file scope and the words name a kind of call or work rather than that file, ask once whether it covers the folder (`replace="r1" scope="shop/**"`).

**Files changed:** this entry. Outside the repo: the scratch read script.

**Where it stands:** reported. The person decides after the final set.
