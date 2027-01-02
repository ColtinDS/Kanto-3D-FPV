// Optional Playwright smoke test. All adapter calls are simulated.
const {
  chromium
} = require('playwright');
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
        height: 850
      }
    });
    page.on('pageerror', e => {
      console.error(e.message);
      process.exitCode = 1
    });
    page.on('console', m => console.log(m.text().slice(0, 100)));
    await page.addInitScript(() => {
      const q = {};
      window.sent = 0;
      const device = {
        configuration: {
          interfaces: [{
            interfaceNumber: 0,
            alternates: [{
              interfaceClass: 255,
              endpoints: [1, 2].flatMap(endpointNumber => ['in', 'out'].map(direction =>
            ({
                endpointNumber,
                direction
              })))
            }]
          }]
        },
        async open() {},
        async close() {},
        async claimInterface() {},
        transferIn(n) {
          return new Promise(resolve => q[n] = b => resolve({
            status: 'ok',
            data: new DataView(new Uint8Array(b).buffer)
          }));
        },
        async transferOut(n, bytes) {
          if (n === 1 && bytes[0] === 0x0f) q[2]([15, window.fw, 0, 0]);
          if (n === 1 && bytes[0] === 0) q[1]([2, 255]);
          if (n === 2) window.sent++;
          return {
            status: 'ok'
          };
        }
      };
      window.fw = 2;
      Object.defineProperty(navigator, 'usb', {
        value: Object.assign(new EventTarget(), {
          requestDevice: async () => device
        })
      });
    });
    await page.goto(require('url').pathToFileURL(require('path').resolve('dist/Kanto-3D-FPV.html'))
      .href);
    require("assert").ok((await page.title()).includes("· v1.4.3 ·"));
    require("assert").match(await page.locator('.hero .label').innerText(), /v1\.4\.3 \(final\)$/i);
    require("assert").equal(await page.locator('h1').innerText(), 'Kanto 3D FPV');
    console.log(await page.locator('#title').innerText(), await page.locator('#connect').isEnabled());
    await page.click('#connect');
    await page.waitForFunction(() => document.querySelector('#title').innerText.includes(
      'Connection stopped'), null, {
      timeout: 3000
    });
    console.log(await page.locator('#note').innerText());
    await page.evaluate(() => window.fw = 3);
    await page.click('#connect');
    await page.waitForFunction(() => window.sent > 0, null, {
      timeout: 3000
    });
    console.log('Beacon sent:', await page.locator('#title').innerText(), await page.locator('#connect')
      .innerText());
    await page.click('#connect');
    await page.waitForFunction(() => document.querySelector('#title').innerText.includes(
      'Disconnected'), null, {
        timeout: 3000
      });
    console.log(await page.locator('#title').innerText());
  } finally {
    await browser.close()
  }
})().catch(e => {
  console.error(e.message);
  process.exitCode = 1
})
