# Three Haiku runs of job 4 b started, to see if the ask is ignored again

**Their words:**
> no builds from you yet. A is already being built by the job 5 session, and B goes to it too since it is the same text. C is yours after that fix lands, i will say when. for D run job4 failure b three more times on haiku first and show me if the ask is ignored again, build nothing

**What I did:**
- **Noted the calls:** A and B are with the job 5 session; C is mine once that fix lands, on the person's word; nothing is built.
- **Started three Haiku smoke runs of job4-failure b** side by side, from the fresh clone of main at `0bc5458`. My first attempt used `$?`, which the no-variables hook refused, so none of those ran; I started them again without it.

**Files changed:** this entry.

**Where it stands:** the three runs are running.
