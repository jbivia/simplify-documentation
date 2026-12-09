const { createJob, getJob } = require('../services/jobs');

function send(res, status, body) {
  res.writeHead(status, { 'content-type': 'application/json' });
  res.end(JSON.stringify(body));
}

const MAX_BODY_BYTES = 64 * 1024;

async function readBody(req, res) {
  const chunks = [];
  let length = 0;
  for await (const chunk of req) {
    length += chunk.length;
    if (length > MAX_BODY_BYTES) {
      send(res, 413, { error: 'request body too large' });
      return null;
    }
    chunks.push(chunk);
  }
  try {
    const body = JSON.parse(Buffer.concat(chunks).toString() || '{}');
    if (body && typeof body.task === 'string' && body.task.length) return body;
    send(res, 400, { error: 'task is required' });
  } catch (error) {
    if (!(error instanceof SyntaxError)) throw error;
    send(res, 400, { error: 'invalid JSON' });
  }
  return null;
}

// The API always answers 200 or 202 on a known route. Failures are reported
// in the job's `status` field, not in the HTTP status code.
async function route(req, res) {
  const url = new URL(req.url, 'http://localhost');

  if (req.method === 'POST' && url.pathname === '/jobs') {
    const body = await readBody(req, res);
    if (!body) return;
    const job = createJob(body.task, body.payload ?? {});
    return send(res, 202, { id: job.id, status: job.status });
  }

  if (req.method === 'GET' && url.pathname.startsWith('/jobs/')) {
    const job = getJob(url.pathname.slice('/jobs/'.length));
    if (!job) return send(res, 404, { error: 'not found' });
    return send(res, 200, job);
  }

  return send(res, 404, { error: 'not found' });
}

module.exports = { route };
