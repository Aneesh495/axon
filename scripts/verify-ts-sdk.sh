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

new AxonClient().query('{ viewer { id } }').then(
  (result) => assert.deepEqual(result, { data: { viewer: { id: 'demo' } } })
).catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
NODE
)
