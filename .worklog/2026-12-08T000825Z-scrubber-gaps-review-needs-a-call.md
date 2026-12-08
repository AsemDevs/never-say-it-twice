**Their words:**

(none since the last entry)

**What I did:**

- The review stand-in reported two bugs and three notes, each reproduced against main's `scrub.py`.
  - It found nothing that main dropped and the change keeps. Speed is fine, and `./test` and `./check` pass.
  - **Bug 1, a leak:** the passphrase run stops at any character outside a short list, so the last word is kept, or the whole passphrase when only one word is left before it. Cases: inside backticks, a digit glued on (`Dishwasher7!`, `purple monkey7`), CRLF line ends, and a closing `"`, `}` or `]`.
  - **Bug 2, against the person's requirement:** ordinary "Name: description" rules now lose their text. `Password: minimum twelve characters` → `Password: [redacted]`, and `token: expires hourly`, `Session: cookies expire nightly` and `OTP: six digits…` go the same way. Main kept all of these.
  - **Notes:**
    - `=>`, `==`, `===` and `!=` now drop code identifiers (`token => token.trim()`), and a redacted anchor literal stops working as an anchor;
    - gaps left: `!==`, `||=`, `??=`, PHP `$config['db_password'] = …`, an anchor literal after a secret-named path;
    - double spaces, non-ASCII words, or a number in the middle keep part or all of a passphrase.
- The two bugs pull in opposite directions. Text can't tell `password: purple monkey dishwasher` from `Password: minimum twelve characters`, so fixing bug 1 drops more prose and makes bug 2 worse. Which way to go is the person's call, so I stopped before the fix round and asked.

**Files changed:** this entry only, in this checkout.

**Where it stands:** blocked: waiting for the person's choice of design.
