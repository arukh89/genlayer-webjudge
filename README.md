# GenLayer WebJudge

A GenLayer Intelligent Contract that verifies text claims against a live web
page under validator consensus.

## How consensus is used

`contracts/web_judge.py` fetches the target page inside a non-deterministic
block (`gl.nondet.web.render`) and reduces it to a bitmap: bit *i* is set when
claim *i* appears in the page (case-insensitive). Validators agree on that
bitmap through the strict equality principle (`gl.eq_principle.strict_eq`),
so the agreed value is a consensus fact about the page, not one node's view.
The verdict is then derived deterministically from the bitmap:

- `all` — every claim found
- `any` — at least one claim found
- `majority` — more than half found

`check_claims(url, needles, mode)` takes up to 16 pipe-separated claims and
stores the found count, total, bitmap, mode, and verdict. The original
single-claim `check(url, needle)` is kept for simple lookups. State is limited
to the last check plus a counter, keeping the contract small and auditable.

Use cases: verifying that a page still carries a disclosure, a price, a
deadline, or a set of required statements — with the answer settled by
consensus rather than trusted to a single fetcher.

`contracts/judge_note.py` is the simpler storage contract used for the first
Studionet smoke test.

## Studionet deployment proof

Deployed and exercised on GenLayer Studionet (chain 61999):

- WebJudge contract: `0xd858A65E2FC21BB489622e38303907A377CF9b38`
- Deploy tx: `0x864ea29727de0f3a852a71066bfbb5a2697f3aac8dfca1753c48cf89329e8aae`
- Claims check tx: `0x44173c275a39661b0e71aecdb1d6369f088fee966a9dfb43094b6d2cc0f01fdd`
  (`https://example.org`, claims `iana|example|nonexistent-needle-xyz`, mode `majority`)
- Verified result: `foundCount = 2`, `total = 3`, `bitmap = 3`, `verdict = true`
- Legacy check tx: `0xdd2de634abeb3ace5f7c1a77cc68570d7b4a289296a986b80e9bea3533cf401e`
  (needle `iana`, verified `found = true`, `checks = 2`)

See `webjudge-deployment.json` and `deployment.json` for the recorded runs.

## Run it

```bash
npm install genlayer-js viem
GENLAYER_KEY_FILE=/path/to/testnet-only-key.txt node deploy_webjudge.mjs
```

Use a testnet-only key. Never commit a private key.
