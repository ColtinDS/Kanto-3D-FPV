// GB-Link transport, with a temporary FireRed/LeafGreen camera session.
// No card, save, news storage, toss prompt or save-on-success commands.
import { LinkServer, CLI, CLIENT_SCRIPTS, MG_LINK, parseGameData, romId, clientScript } from './link/mystery-gift.js';
import { cameras } from './image.js';

const STEP = 992; // header plus data fits four 252-byte parts
const BATCH = 4;
const packet = (offset, bytes, word = bytes.length) => {
  const block = new Uint8Array(16 + bytes.length);
  const fields = new DataView(block.buffer);
  // Enter the installed ARM buffer handler in gDecompressionBuffer.
  [0xe51ff004, 0x0201c400, offset, word].forEach((v,i) => fields.setUint32(4*i,v,true));
  block.set(bytes,16);
  return block;
};

export class CameraServer extends LinkServer {
  async transfer(id, packets) {
    // LOAD_TOSS_RESPONSE sends the client's four-byte param. Here the
    // receiver has set that word to the cumulative byte count.
    const commands = packets.flatMap(() => [[CLI.RECV,id],[CLI.RUN_BUFFER_SCRIPT]]);
    commands.push([CLI.LOAD_TOSS_RESPONSE],[CLI.SEND_LOADED],
                  [CLI.RECV,MG_LINK.CLIENT_SCRIPT],[CLI.COPY_RECV]);
    this.send(MG_LINK.CLIENT_SCRIPT,clientScript(commands));
    for (const part of packets) this.send(id,part);
    const reply = await this.receive(MG_LINK.RESPONSE);
    return reply.length === 4 ? new DataView(reply.buffer,reply.byteOffset,4).getUint32(0,true) : -1;
  }

  async run() {
    this.stage('checking');
    this.send(MG_LINK.CLIENT_SCRIPT,CLIENT_SCRIPTS.sendGameData);
    const game = parseGameData(await this.receive(MG_LINK.GAME_DATA));
    this.stage('checked',game);
    const target = game.valid && cameras.get(romId(game));
    if (!target)
      return this.end('unsupported', CLIENT_SCRIPTS.cantAccept, game);
    const { installer, image } = target;
    this.stage('reserving');
    if (await this.transfer(MG_LINK.RAM_SCRIPT,[installer]) !== 0)
      return this.end('no-room', CLIENT_SCRIPTS.nothingSent, game);

    const total = image.length;
    let done = 0;
    this.stage('sending',{ done, total });
    while (done < total) {
      const batch = [];
      while (batch.length < BATCH && done < total) {
        const bytes = image.subarray(done,done+STEP);
        batch.push(packet(done,bytes));
        done += bytes.length;
      }
      const count = await this.transfer(MG_LINK.NEWS,batch);
      if (count !== done) return this.end('mismatch', CLIENT_SCRIPTS.nothingSent, game);
      this.stage('sending',{ done, total });
    }
    // The GBA sends the final receipt before handing over the display.
    // No normal Mystery Gift completion or post-gift save runs on launch.
    this.stage('launching');
    this.send(MG_LINK.CLIENT_SCRIPT,clientScript([[CLI.RECV,MG_LINK.NEWS],
      [CLI.SEND_READY_END],[CLI.RUN_BUFFER_SCRIPT],[CLI.RETURN,0]]));
    this.send(MG_LINK.NEWS,packet(total,new Uint8Array(),0));
    await this.receive(MG_LINK.READY_END);
    return { outcome:'sent',game };
  }
}
