const http = require('node:http');
const { route } = require('./routes');
const { log } = require('../utils/logger');

const PORT = Number(process.env.PORT || 3000);

const server = http.createServer((req, res) => {
  route(req, res).catch((err) => {
    log('error', err.message);
    res.writeHead(500, { 'content-type': 'application/json' });
    res.end(JSON.stringify({ error: 'internal' }));
  });
});

server.listen(PORT, '127.0.0.1', () => log('info', `api listening on 127.0.0.1:${PORT}`));

module.exports = { server };
