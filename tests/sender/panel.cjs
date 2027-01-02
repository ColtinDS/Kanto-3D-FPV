// Local UI tests with simulated status events. Nothing is sent to a device.
const {
  chromium
} = require('playwright');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {
  pathToFileURL
} = require('node:url');
(async () => {
  const browser = await chromium.launch({
    channel: 'chrome',
    headless: true,
    args: ['--disable-background-networking']
  });
  try {
    const page = await browser.newPage({
      viewport: {
        width: 1050,
        height: 845
      }
    });
    page.setDefaultTimeout(4000);
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    const html = fs.readFileSync('dist/Kanto-3D-FPV.html', 'utf8');
    for (const [gameCode, name] of [
        ['BPRE', 'FireRed'],
        ['BPGE', 'LeafGreen']
      ])
      for (const revision of [0, 1]) {
        await page.goto('about:blank');
        await page.setContent(html.replace('d.onResult=done;',
        'window.testSession=d;d.onResult=done;'));
        await page.evaluate(game => {
          const send = window.testSession.onStatus;
          send({
            stage: 'checked',
            detail: game
          });
          send({
            stage: 'reserving'
          });
          const title = () => document.getElementById('title').textContent;
          if (title() !== 'Preparing FPV') throw Error('preparation label');
          send({
            stage: 'sending',
            detail: {
              done: 10,
              total: 20
            }
          });
          if (document.getElementById('bar').value !== 50) throw Error('progress mismatch');
          if (title() !== 'Sending FPV') throw Error('sending label');
          send({
            stage: 'launching'
          });
          if (title() !== 'Finishing FPV transfer') throw Error('receipt label');
          send({
            stage: 'closing',
            result: {
              game,
              outcome: 'sent'
            }
          });
        }, {
          gameCode,
          revision,
          valid: true
        });
        const label = name + ' 1.' + revision + ' · ' + gameCode;
        assert.equal(await page.textContent('#cart'), label);
        assert.equal(await page.textContent('#title'), 'FPV transfer confirmed');
        assert.ok((await page.textContent('#note')).includes(label));
        assert.equal(await page.textContent('#percent'), '100%');
        assert.ok((await page.textContent('#note')).includes('R + SELECT'));
        assert.ok((await page.title()).includes('Kanto 3D FPV'));
        assert.ok((await page.locator('body').innerText()).includes(
          'Tested and verified on English releases only.'));
        assert.doesNotMatch(await page.locator('body').innerText(), /camera|flyover|drone|tilt/i);
        assert.doesNotMatch(await page.textContent('#log'), /camera|flyover|drone|tilt/i);
        console.log('Displayed', label);
      }
    for (const width of [1050, 390]) {
      await page.setViewportSize({
        width,
        height: 845
      });
      await page.goto(pathToFileURL('dist/Cartridge-tests.html').href);
      const tabs = page.locator('#tabs button');
      const checks = page.locator('#checks select');
      assert.equal(await tabs.count(), 4);
      assert.equal(await checks.count(), 75);
      for (let i = 0; i < 4; i++) {
        await tabs.nth(i).click();
        await checks.nth(i).selectOption(i === 2 ? 'Issue' : 'Pass');
        await page.fill('#notes', 'Observations ' + i);
        assert.equal(await page.textContent('#progress'), '1 of 75 checked');
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      }
      await tabs.first().click();
      assert.equal(await page.inputValue('#notes'), 'Observations 0');
      assert.equal(await checks.nth(2).inputValue(), 'Untested');
      const [file] = await Promise.all([page.waitForEvent('download'), page.click('#download')]);
      const md = fs.readFileSync(await file.path(), 'utf8');
      assert.equal(md, await page.inputValue('#report'));
      assert.ok(md.includes('Kanto 3D FPV · v1.5.0 · Physical cartridge tests'));
      assert.equal(file.suggestedFilename(), 'Kanto3D-v1.5.0-hardware.md');
      for (const item of ['Center seating', 'Pewter Museum entrance', 'Other waiting areas', 'Burgled house', 'Back exits', 'Chairs and stools', 'Cinnabar shoreline', 'Safari Zone plants', 'Silph Co. 2F and 3F', 'Icefall Cave 1F', 'Pallet Town bedroom', 'Viridian Pokémon Center',
          'Pokémon Mansion 3F', 'Cinnabar shops', 'Quick turns', 'Cave thresholds', 'Cinnabar from Route 20', 'Seven Island approach', 'Five Island approach',
          'Cinnabar lab', 'S.S. Anne furniture', 'West wall and windows', 'Cycling Road', 'Cerulean officer', 'Open air',
          'Vermilion ferry canopy', 'Mansion drops and debris', 'Gate openings', 'Museum and Silph lobby', 'Island cliffs', 'Coastal approaches', 'Pokémon Center PC', 'Escalators and stairs', 'Poké Mart', 'Furniture and corners', 'Route 12', 'Forest paths',
          'Cave exits', 'Route 23', 'Gyms', 'Rails and cliffs', 'S.S. Anne', 'Island ferries', 'Island landmarks',
          'Indigo Plateau steps', 'Pokémon Center counters', 'Other service desks', 'Houses and fences', 'Bicycle Shop', 'Power Plant',
          'Trainer Tower posts', 'Celadon Game Corner']) {
        assert.ok(md.includes(item + ' — '));
      }
      assert.equal(md.match(/Observations /g).length, 4);
      assert.equal(md.match(/ — Issue/g).length, 1);
      assert.equal(md.match(/ — Pass/g).length, 3);
      assert.equal(md.match(/ — Untested/g).length, 4 * (75 - 1));
      console.log('Sheet and export verified at width', width);
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close()
  }
})().catch(e => {
  console.error(e);
  process.exitCode = 1
});
