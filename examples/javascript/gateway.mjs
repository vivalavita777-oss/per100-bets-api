import { env } from 'node:process';

const root = new URL(env.PER100_GATEWAY_ORIGIN || 'https://bets.per100.pro:8443');
const key = env.PER100_BETS_KEY;
if (!key) throw new Error('Set PER100_BETS_KEY in your process environment.');

async function ask(method, filters) {
  const endpoint = new URL('/api/ai/v2/' + method, root);
  const response = await fetch(endpoint, {
    method: 'POST',
    headers: {
      Authorization: 'Bearer ' + key,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(filters),
    signal: AbortSignal.timeout(20000),
    redirect: 'error',
  });
  if (!response.ok) throw new Error(`${method} returned HTTP ${response.status}`);
  return response.json();
}

const team = process.argv[2] || 'San Antonio';
const date = process.argv[3] || new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Moscow' }).format(new Date());
const result = await ask('games-search', { league: 'nba', team, date_from: date, timezone: 'Europe/Moscow' });
if (result.status !== 'OK' || result.data.length !== 1) {
  console.log(JSON.stringify(result, null, 2));
} else {
  const report = await ask('game-analysis', { url: result.data[0].url, mode: 'prematch' });
  console.log(JSON.stringify(report, null, 2));
}
