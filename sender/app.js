// Local, single-session control panel. No network access and no browser storage.
import { Distribution } from './link/distribution.js';
import { isTransportAvailable } from './link/gblink.js';
import { defaultWonderDistributorIdentity } from './events/rfu-identity.js';
import { romId } from './link/mystery-gift.js';
const el = id => document.getElementById(id);
function cartridge(game) {
  const name = {BPRE:'FireRed',BPGE:'LeafGreen'}[game.gameCode];
  return name && game.valid ? name+' 1.'+game.revision+' · '+game.gameCode : romId(game);
}
const log = msg => {
  el('log').textContent += new Date().toLocaleTimeString()+'  '+msg+'\n';
  el('log').scrollTop=el('log').scrollHeight;
};
const status = (title,note='',state='live') => {
  el('title').textContent=title;
  el('note').textContent=note;
  el('panel').dataset.state=state;
  log(title+(note?' · '+note:''));
};
function progress(value,label) {
  el('bar').value=value;
  el('percent').textContent=label;
}
const d = new Distribution({log});
let finished=false, working=false, active=false, lastProgress, timer;
const updateButtons=()=>{
  el('connect').disabled=working||!isTransportAvailable();
  el('connect').textContent=working?'Connecting…':active?'Disconnect GB-Link':'Connect GB-Link';
  el('connect').classList.toggle('secondary',active);
};
const stopWatch=()=>{clearInterval(timer);timer=null;};
function done(result) {
  if(finished)return;
  finished=true;
  stopWatch();
  const id=result.game?romId(result.game):'';
  const failures={
    'unsupported':'Cartridge reported '+id+'. Use English FireRed or LeafGreen 1.0 or 1.1.',
    'no-room':'The game could not reserve the transfer buffer. Restart the GBA and try again.',
    'mismatch':'The cartridge did not confirm the expected bytes. Restart the GBA and reconnect.',
    'lost':'The GBA stopped responding. Check the cable, then restart the GBA and reconnect.',
    'error':result.message || 'The exchange failed. Check the connection and retry.'
  };
  if(result.outcome==='sent') {
    status('FPV transfer confirmed','Kanto 3D FPV sent to '+cartridge(result.game)+'. After the automatic restart, choose Continue. On the map, press R + SELECT to enter first person.','ok');
    progress(100,'100%');
  } else status('FPV transfer stopped',failures[result.outcome]||'Restart the GBA and reconnect.','bad');
}
d.onStatus=({stage,detail,result})=>{
  if(finished)return;
  lastProgress=Date.now();
  if(stage==='open')status('Waiting for game','Choose Wireless Communication on the GBA.');
  if(stage==='joining')status('GBA found','Opening a wireless session…');
  if(stage==='linked'||stage==='checking')status('Checking cartridge','Reading the game code and revision.');
  if(stage==='checked') { el('cart').textContent=cartridge(detail); log('Kanto 3D FPV · v1.2.1 · '+cartridge(detail)); }
  if(stage==='reserving')status('Preparing FPV','Checking for enough free memory on the GBA.');
  if(stage==='sending'){
    const {done,total}=detail;
    const pct=Math.floor(done/total*100);
    progress(pct,pct+'%');
    status('Sending FPV',done.toLocaleString()+' / '+total.toLocaleString()+' bytes confirmed. Keep the tab open.');
  }
  if(stage==='launching')status('Finishing FPV transfer','Waiting for your GBA to confirm the transfer.');
  if(stage==='closing')done(result);
};
d.onResult=done;
d.onDisconnect=()=>{
  active=working=false;
  stopWatch();
  if(!finished)status('Adapter disconnected','Connect the USB adapter and try again.','bad');
  updateButtons();
};
d.onAdapter=({resetLoop})=>{
  if(resetLoop&&!finished)status('Check the link cable','Use a Game Boy Color link cable. The GBA keeps resetting the adapter.','bad');
};
el('connect').onclick=async()=>{
  if(working)return;
  if(active){
    stopWatch();
    await d.disconnect().catch(e=>log(e.message));
    if(!finished)status('Disconnected','Ready for a new FPV transfer.','idle');
    active=false;
    updateButtons();
    return;
  }
  working=true;
  finished=false;
  el('cart').textContent='Waiting for game';
  updateButtons();
  progress(0,'0%');
  try {
    await d.connect(defaultWonderDistributorIdentity(),msg=>status(msg));
    active=true;
    log('GB-Link firmware '+d.firmware);
    timer=setInterval(()=>{
      if(!finished && d.session?.link && Date.now()-lastProgress>30000){
        status('No new acknowledgement','If the GBA shows a communication error, disconnect and retry.','bad');
        lastProgress=Date.now();
      }
    },5000);
  } catch(e) {
    status('Connection stopped',e.name==='NotFoundError'?'Choose your GB-Link in the browser device picker.':e.message,'bad');
  } finally {
    working=false;
    updateButtons();
  }
};
updateButtons();
if(!isTransportAvailable())status('USB access unavailable','Open this file directly in desktop Chrome or Edge.','bad');
