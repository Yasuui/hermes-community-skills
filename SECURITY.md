# Security

## Report a problem

Do not open a public issue for a malicious skill, a leaked credential or a way to forge a verified badge. Use **Report a vulnerability** on the repository's Security tab. If that button is missing, open an issue that says only "security contact needed", with no details.

## What the build checks

`scripts/build_catalog.py` rejects a skill that contains:

- a string shaped like a private key, API credential or wallet address
- a personal home path such as one under `/Users`
- a download piped straight into a shell
- a symlink, a binary file, or a reference to a file that is not there

## What it does not check

- It does not run skills or judge what their instructions do.
- It cannot spot a well-written malicious prompt. That needs a person to read it.
- The patterns catch common shapes. They are not a full secret scanner.
- An unverified skill is not proven bad. A verified skill is not proven safe.

Read a skill before you install it, and try it in a separate Hermes profile first.
