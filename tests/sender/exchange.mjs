// Run both halves of the framed link. Store the decoded exchange, including
// ACKs, for independent replay by the cartridge's own Mystery Gift interpreter.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
// Replay the actual bundled server. Compare every installer and data byte with the build.
const html = fs.readFileSync('dist/Kanto-3D-FPV.html', 'utf8');
const code = html.split('<script>')[1].split('// sender/app.js')[0];
// Resolve both exports from the shipped bundle, including its in-memory image module.
function bundled(path) {
  const source = code.split('// sender/' + path + '\n')[1];
  assert.ok(source, 'Missing bundled module: ' + path);
  return source.match(/^const (mod\d+)=/)[1];
}
const exportsInPage = [bundled('camera.js'), bundled('link/distribution.js')];
const [{
  CameraServer
}, {
  Distribution
}] = vm.runInNewContext(
  code + '\n[' + exportsInPage.join(',') + ']', {
    atob,
    TextEncoder,
    TextDecoder,
    Uint8Array,
    DataView,
    setTimeout,
    clearTimeout,
    console
  }
);
import {
  CLI,
  MG_LINK as M,
  MessageReceiver,
  messageBlocks
} from '../../sender/link/mystery-gift.js';
const u32 = n => {
  const b = Buffer.alloc(4);
  b.writeUInt32LE(n);
  return b;
};
async function run(kind, id) {
  const name = 'build/' + id + '/';
  // Read independently compiled target artifacts, not the sender's own map.
  const image = fs.readFileSync(name + 'image.bin');
  const installer = fs.readFileSync(name + 'installer.bin');
  const rejected = ['other', 'rev', 'invalid', 'short', 'wrong-language', 'oversize', 'wrong-flags']
    .includes(kind);
  const queue = [],
    tape = [];
  const link = {
    sendBlock: b => queue.push(b)
  };
  const server = new CameraServer({
    link
  });
  const result = server.run();
  const game = Buffer.alloc(kind === 'short' ? 96 : kind === 'oversize' ? 101 : 100);
  [0x101, 1, 1, 1, 2, 0xabc].forEach((x, i) => game.writeUInt32LE(x, i * 4));
  game.write(kind === 'other' ? 'BPEE' : kind === 'wrong-language' ? id.slice(0, 3) + 'J' : id.slice(0,
    4), 92);
  game[96] = kind === 'rev' ? 2 : Number(id[4]);
  if (kind === 'wrong-flags') game.writeUInt32LE(0, 16);
  if (kind === 'invalid') game[0] = 0;
  let count = 0,
    launch = false,
    installed = false;

  function record(id, b) {
    assert.ok(b.length <= 1024);
    tape.push(u32(id), u32(b.length), b, Buffer.alloc(1024 - b.length));
  }

  function incoming(id) {
    const reader = new MessageReceiver(id);
    let msg;
    while (!msg) msg = reader.push(queue.shift());
    const buf = Buffer.from(msg);
    record(id, buf);
    return buf;
  }

  function reply(id, data) {
    record(id, data);
    for (const b of messageBlocks(id, data)) server.block(b);
  }
  for (let round = 0; queue.length && round < 50; round++) {
    const script = incoming(M.CLIENT_SCRIPT);
    let data, ident, param = 0,
      sendId, body;
    for (let i = 0; i < script.length; i += 8) {
      const op = script.readUInt32LE(i),
        arg = script.readUInt32LE(i + 4);
      if (op === CLI.LOAD_GAME_DATA) {
        sendId = M.GAME_DATA;
        body = game;
      } else if (op === CLI.SEND_LOADED) reply(sendId, body);
      else if (op === CLI.RECV) {
        if (arg === M.CLIENT_SCRIPT) break;
        ident = arg;
        data = incoming(arg);
      } else if (op === CLI.RUN_BUFFER_SCRIPT) {
        if (ident === M.RAM_SCRIPT) {
          assert.equal(rejected, false);
          assert.deepEqual(data, Buffer.from(installer));
          installed = true;
          param = kind === 'no-room' ? 0xffffffff : 0;
        } else {
          assert.ok(installed && ident === M.NEWS);
          assert.equal(data.readUInt32LE(8), count);
          if (count === image.length) {
            assert.equal(data.readUInt32LE(12), 0);
            launch = true;
          } else {
            const size = data.readUInt32LE(12);
            assert.equal(data.length, 16 + size);
            assert.deepEqual(data.subarray(16), Buffer.from(image.subarray(count, count + size)));
            count += size;
            param = kind === 'mismatch' ? 0xfffffffe : count;
          }
        }
      } else if (op === CLI.LOAD_TOSS_RESPONSE) {
        sendId = M.RESPONSE;
        body = u32(param);
      } else if (op === CLI.SEND_READY_END) reply(M.READY_END, Buffer.alloc(1024));
      else if (op === CLI.RETURN) break;
      else assert.fail('Unexpected client operation ' + op);
    }
    await new Promise(resolve => setImmediate(resolve));
  }
  assert.equal(queue.length, 0);
  assert.equal(server.receiver, null);
  const answer = await result;
  console.log(id, kind, answer.outcome, count, 'bytes');
  assert.equal(launch, kind === 'ok');
  if (launch) {
    assert.equal(answer.outcome, 'sent');
    fs.writeFileSync(name + kind + '.bin', Buffer.concat(tape));
  } else assert.equal(answer.outcome, rejected ? 'unsupported' : kind);
}
assert.equal(new Distribution().connected, false);
for (const id of ['BPRE0', 'BPRE1', 'BPGE0', 'BPGE1'])
  for (const k of ['invalid', 'other', 'rev', 'short', 'oversize', 'wrong-flags', 'wrong-language',
      'no-room', 'mismatch', 'ok'
    ]) await run(k, id);
