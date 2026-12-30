// Run with the module path of an installed browser launcher as argument two.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const assert = require('node:assert/strict');
const http = require('node:http');
const inspect = require('../skills/production-readiness/scripts/browser.cjs');

async function test() {
  const browser = await require(path.resolve(process.argv[2]))();
  const folder = fs.mkdtempSync(path.join(os.tmpdir(),'journey-'));
  process.env.READINESS_EVIDENCE = folder;
  let defect = '';
  const server = http.createServer((req, res) => {
    res.setHeader('Content-Type','text/html; charset=utf-8');
    res.end('<!doctype html><meta name="viewport" content="width=device-width"><title>Reservations</title><h1>Great question! In order to browse \u2014 choose \u2192</h1>' +
      '<button onclick="document.querySelector(\'output\').textContent=\'Saved\';'+defect+'">Book</button><output></output>');
  });
  try {
    await new Promise(resolve => server.listen(0,'127.0.0.1',resolve));
    const url = 'http://127.0.0.1:'+server.address().port;
    const page = await browser.newPage();
    await page.goto(url);
    const read = () => page.evaluate(() => ({saved: localStorage.saved}));
    await inspect.navigation(read, () => page.keyboard.press('Tab'));
    await page.evaluate(() => document.querySelector('button').addEventListener(
      'click', () => { localStorage.saved = 'unexpected'; }
    ));
    await assert.rejects(inspect.navigation(read, () => page.keyboard.press('Enter')),
      /Navigation changed business state/);
    await assert.rejects(inspect.navigation(() => undefined, () => {}), /snapshot/);
    await page.setContent('<button>Choose</button><p id="facts">Cost 12</p>');
    await page.keyboard.press('Tab');
    const decision={focus:'button',facts:['#facts']};
    await inspect.frame(page,decision);
    await page.locator('#facts').evaluate(el=>el.style.marginTop='120vh');
    await assert.rejects(inspect.frame(page,decision),/obscured/);
    assert.equal(await page.evaluate(()=>scrollY),0);
    await page.locator('#facts').evaluate(el=>el.style.marginTop='0px');
    await page.addStyleTag({content:'body:before{content:"";position:fixed;inset:0 0 auto;height:16px;background:white;z-index:1}'});
    await assert.rejects(inspect.frame(page,decision),/obscured/);
    await page.close();
    const book = async (page,mode) => {
      if (mode==='phone') await page.getByRole('button').tap();
      else {
        await page.keyboard.press('Tab');
        await page.keyboard.press('Enter');
      }
      return page.getByText('Saved');
    };
    const run = () => inspect(browser,url,{book});
    await run();
    const flows = path.join(folder,'flows.cjs');
    fs.writeFileSync(flows, `module.exports={book:${book}}`);
    const output = path.join(folder,'standalone');
    const execute = require('node:util').promisify(require('node:child_process').execFile);
    await execute(process.execPath,[require.resolve('../skills/production-readiness/scripts/browser.cjs'),
      path.resolve(process.argv[2]),url,flows,output]);
    assert.equal(JSON.parse(fs.readFileSync(path.join(output,'browser.json'))).length,2);
    const rows=JSON.parse(fs.readFileSync(path.join(folder,'browser.json')));
    assert.equal(rows.length,2);
    assert.deepEqual(rows.map(r=>r.frames.length),[2,3]);
    for(const row of rows)for(const f of row.frames)assert(fs.existsSync(path.join(folder,f)));
    assert.deepEqual(rows[0].states[0].copy,['chat','dash','filler','symbol']);
    for (const row of rows) assert.ok(fs.statSync(path.join(folder,row.file)).size>100);
    for (defect of ["alert('bad')","document.body.style.width='1800px'"]) await assert.rejects(run());
    await assert.rejects(inspect(browser,url,{idle:async page=>page.getByText('Book')}));
    console.log('Live keyboard, touch, overflow, dialog and passive-visit controls passed');
  } finally {
    server.close();
    await browser.close();
    fs.rmSync(folder,{recursive:true,force:true});
  }
}
test().catch(error=>{console.error(error);process.exitCode=1;});
