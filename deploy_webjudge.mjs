import fs from 'fs';
import { createClient } from 'genlayer-js';
import { studionet } from 'genlayer-js/chains';
import { privateKeyToAccount } from 'viem/accounts';

const keyFile = process.env.GENLAYER_KEY_FILE;
if (!keyFile) { console.error('Set GENLAYER_KEY_FILE to a testnet-only key file'); process.exit(1); }
const pk = fs.readFileSync(keyFile, 'utf8').trim();
const account = privateKeyToAccount(pk);
const client = createClient({ chain: studionet, account });
const code = fs.readFileSync(new URL('./contracts/web_judge.py', import.meta.url), 'utf8');

console.log('account', account.address);
const deployFees = await client.estimateTransactionFees();
const deployHash = await client.deployContract({ code, args: [], fees: { distribution: deployFees.distribution, feeValue: deployFees.feeValue } });
console.log('deploy tx', deployHash);
const receipt = await client.waitForTransactionReceipt({ hash: deployHash, waitUntil: 'finalized', retries: 80, interval: 5000 });
console.log('deploy status', receipt.status, receipt.result);
const address = receipt.data?.contract_address || receipt.contractAddress || receipt.data?.contractAddress;
console.log('contract', address);
if (!address) { console.log(JSON.stringify(receipt, null, 2).slice(0, 4000)); process.exit(1); }

async function write(fn, args) {
  const fees = await client.estimateTransactionFeesForWrite({ address, functionName: fn, args });
  const hash = await client.writeContract({ address, functionName: fn, args, fees: { distribution: fees.distribution, feeValue: fees.feeValue } });
  console.log(fn, 'tx', hash);
  const r = await client.waitForTransactionReceipt({ hash, waitUntil: 'finalized', retries: 80, interval: 5000 });
  console.log(fn, 'status', r.status, r.result);
  return hash;
}

const claimsHash = await write('check_claims', ['https://example.org', 'iana|example|nonexistent-needle-xyz', 'majority']);
const foundCount = await client.readContract({ address, functionName: 'get_last_found_count', args: [] });
const total = await client.readContract({ address, functionName: 'get_last_total', args: [] });
const bitmap = await client.readContract({ address, functionName: 'get_last_bitmap', args: [] });
const verdict = await client.readContract({ address, functionName: 'get_last_verdict', args: [] });
console.log('claims foundCount', String(foundCount), 'total', String(total), 'bitmap', String(bitmap), 'verdict', verdict);

const legacyHash = await write('check', ['https://example.org', 'iana']);
const found = await client.readContract({ address, functionName: 'get_last_found', args: [] });
const checks = await client.readContract({ address, functionName: 'get_checks', args: [] });
console.log('legacy found', found, 'checks', String(checks));

fs.writeFileSync(new URL('./webjudge-deployment.json', import.meta.url), JSON.stringify({
  network: 'studionet', chainId: studionet.id, account: account.address,
  contract: address, deployTx: deployHash, claimsTx: claimsHash, legacyTx: legacyHash,
  claims: { foundCount: String(foundCount), total: String(total), bitmap: String(bitmap), verdict },
  legacy: { found, checks: String(checks) }, at: new Date().toISOString()
}, null, 2));
console.log('saved webjudge-deployment.json');
