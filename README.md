# GenLayer WebJudge

A small GenLayer Intelligent Contract that checks whether a web page contains a
given text fragment, using GenLayer's non-deterministic web access under the
Equivalence Principle (`gl.eq_principle.strict_eq`).

## Contract

`contracts/web_judge.py` stores the last checked URL, needle, result, and a
check counter. The `check(url, needle)` write fetches the page HTML inside a
non-deterministic block and stores whether the needle appears in the page
(case-insensitive substring match).

`contracts/judge_note.py` is the simpler storage contract used for the first
Studionet smoke test.

## Studionet deployment proof

Deployed and exercised on GenLayer Studionet (chain 61999):

- WebJudge contract: `0x51392756540BeFF5fA07AA656e77251Be1853B19`
- Deploy tx: `0x0d1c9c867d414bede7cb09f2e247473306164eb74a89b65af0d19c1aa9bd71e8`
- Check tx (`https://example.org`, needle `iana`): `0xf97fa77af680954e46dc6259811eccc6d58c0fd9dbce09f10112f28473fea495`
- Verified result: `found = true`, `checks = 1`

See `webjudge-deployment.json` and `deployment.json` for the recorded runs.

## Run it

```bash
npm install genlayer-js viem
GENLAYER_KEY_FILE=/path/to/testnet-only-key.txt node deploy_webjudge.mjs
```

Use a testnet-only key. Never commit a private key.
