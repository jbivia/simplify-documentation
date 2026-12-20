const test = require('node:test');
const assert = require('node:assert/strict');
const { Readable } = require('node:stream');

// Record only the handoff to SQLite. These tests exercise HTTP parsing in isolation.
const jobs = require.resolve('../src/services/jobs');
const submitted = [];
require.cache[jobs] = {
  loaded: true,
  exports: {
    createJob(task, payload) {
      submitted.push({ task, payload });
      return { id: 'job_test', status: 'pending' };
    },
  },
};
const { route } = require('../src/api/routes');
delete require.cache[jobs];

async function submit(...chunks) {
  const request = Readable.from(chunks.map((chunk) => Buffer.from(chunk)));
  request.method = 'POST';
  request.url = '/jobs';
  const response = {
    writeHead(status) { this.status = status; },
    end(data) { this.body = JSON.parse(data); },
  };
  await route(request, response);
  return response.status;
}

test('invalid submissions never reach the queue', async () => {
  submitted.length = 0;
  for (const body of ['{', 'null', '{}', '{"task":42}', '{"task":"  "}']) {
    assert.equal(await submit(body), 400);
  }
  assert.equal(await submit(' '.repeat(64 * 1024), 'x'), 413);
  assert.deepEqual(submitted, []);
});

test('accepts a valid request of exactly 64 KiB across chunks', async () => {
  submitted.length = 0;
  const job = JSON.stringify({ task: 'echo', payload: { text: 'été' } });
  assert.equal(await submit(' '.repeat(64 * 1024 - Buffer.byteLength(job)), job), 202);
  assert.deepEqual(submitted, [JSON.parse(job)]);
});
