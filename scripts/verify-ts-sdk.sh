#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cmp "$root/LICENSE" "$root/sdk/ts/LICENSE"
(cd "$root/sdk/ts" && npm pack --pack-destination "$work")
(
    cd "$work"
    npm install --offline --ignore-scripts --no-audit --no-fund ./axon-client-*.tgz
    cmp "$root/LICENSE" node_modules/@axon/client/LICENSE
    test -s node_modules/@axon/client/dist/index.d.ts
    node <<'NODE'
const assert = require('node:assert/strict');
const { AxonClient } = require('@axon/client');

globalThis.fetch = async (url, request) => {
  assert.equal(url, 'http://localhost:9080/graphql');
  assert.equal(request.method, 'POST');
  assert.deepEqual(JSON.parse(request.body), {
    query: '{ viewer { id } }', variables: {}
  });
  return new Response(JSON.stringify({ data: { viewer: { id: 'demo' } } }));
};

async function verify() {
  const client = new AxonClient();
  assert.deepEqual(await client.query('{ viewer { id } }'), {
    data: { viewer: { id: 'demo' } }
  });
  for (const invalid of [null, [], 'upstream response', 42]) {
    globalThis.fetch = async () => new Response(JSON.stringify(invalid));
    await assert.rejects(client.query('{ viewer { id } }'), /Expected a JSON object from Axon/);
  }
}

verify().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
NODE
)
