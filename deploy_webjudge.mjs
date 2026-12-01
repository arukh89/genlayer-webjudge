import fs from 'fs';
import { createClient } from 'genlayer-js';
import { studionet } from 'genlayer-js/chains';
import { privateKeyToAccount } from 'viem/accounts';

const keyFile = process.env.GENLAYER_KEY_FILE;
if (!keyFile) throw new Error('Set GENLAYER_KEY_FILE to a local testnet-only private key file');
const pk = fs.readFileSync(keyFile, 'utf8').trim();
const account = privateKeyToAccount(pk);
const client = createClient({ chain: studionet, account });
const code = fs.readFileSync(new URL('./contracts/web_judge.py', import.meta.url), 'utf8');

const deployFees = await client.estimateTransactionFees();
const deployHash = await client.deployContract({ code, args: [], fees: { distribution: deployFees.distribution, feeValue: deployFees.feeValue } });
const receipt = await client.waitForTransactionReceipt({ hash: deployHash, waitUntil: 'finalized', retries: 80, interval: 5000 });
const address = receipt.data?.contract_address || receipt.contractAddress || receipt.data?.contractAddress;
if (!address) throw new Error('Deployment finalized without a contract address');

const writeFees = await client.estimateTransactionFeesForWrite({ address, functionName: 'check', args: ['https://example.org', 'iana'] });
const writeHash = await client.writeContract({ address, functionName: 'check', args: ['https://example.org', 'iana'], fees: { distribution: writeFees.distribution, feeValue: writeFees.feeValue } });
await client.waitForTransactionReceipt({ hash: writeHash, waitUntil: 'finalized', retries: 80, interval: 5000 });

const found = await client.readContract({ address, functionName: 'get_last_found', args: [] });
const checks = await client.readContract({ address, functionName: 'get_checks', args: [] });
console.log({ account: account.address, contract: address, deployHash, writeHash, found, checks: String(checks) });
