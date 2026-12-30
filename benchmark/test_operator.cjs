const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const http = require('node:http');
const assert = require('node:assert/strict');
const operator = require('../skills/production-readiness/scripts/usability.cjs');

async function test() {
  const browser = await require(path.resolve(process.argv[2]))();
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),'first-use-'));
  const server = http.createServer((req,res)=>{
    res.setHeader('Content-Type','text/html');
    res.setHeader('Content-Security-Policy',"default-src 'self'; script-src 'self' 'nonce-example'");
    res.end(`<html lang="en"><title>Bookings</title><main><h1>Tickets</h1><p id="a">Front $5</p><p id="b">Back $5</p><output id="gap">Same price</output>
<button onclick="localStorage.setItem('book','saved');this.textContent='Reserved'">Reserve</button>
<script nonce="example">document.querySelector('button').onfocus=()=>{localStorage.book='transient';localStorage.removeItem('book')};document.querySelector('button').onclick=function(){localStorage.book='saved';this.textContent='Reserved'};if(localStorage.book)document.querySelector('button').textContent='Reserved'</script></main></html>`);
  });
  try{
    await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
    const tasks=['keyboard','pointer','touch'].map(mode=>({mode,followupLimit:2,effects:mode==='touch'?'oracle':'local:book',contrast:true,compare:true,id:'book',goal:'Reserve a ticket',budget:5}));
    const s=await operator(browser,'http://127.0.0.1:'+server.address().port,{tasks},'guest',path.resolve(process.argv[3]),dir,{
      receipt:()=>({
        target:{selector:'#a',text:'Front $5'},
        choice:{selector:'#b',text:'Back $5'},
        status:{selector:'button',text:'Reserved'}
      }),
      display:()=>({
        winner:{selector:'#a',text:'Front $5'},
        runnerUp:{selector:'#b',text:'Back $5'},
        summary:{selector:'#gap',text:'Same price'}
      }),
      answer:(id,value)=>value===0,
      snapshot:page=>page.evaluate(()=>({book:localStorage.book})),
      before:page=>page.evaluate(()=>localStorage.book||null),
      check:async(page,id,old)=>({saved:old===null&&await page.evaluate(()=>localStorage.book==='saved')})
    });
    for(const t of tasks){
      assert((await s.act([])).tree.includes('Reserve'));
      assert((await s.act([['key','Tab']])).firstNeeded);
      await s.act([['first','Look for a reservation action']]);
      assert((await s.act([['reload']])).compareNeeded);
      assert((await s.act([['compare','bad','Missing']])).error);
      assert(!(await s.act([['compare','visible','Tickets and reservation options shown here',0]])).compareNeeded);
      if(t.mode==='keyboard'){
        assert((await s.act([['text','Reserve']])).error);
        await s.act([['key','Tab'],['key','F2'],['key','F4'],['commit','key','Enter']]);
      } else await s.act([['commit','role','button','Reserve']]);
      const state=await s.act([['reload']]);
      assert(state.afterReload && state.tree.includes('Reserved'));
      await s.act([['finish',true,6,'I saw my reservation after reload']]);
    }
    for(const row of s.result().rows)assert(row.checks.saved && row.audits===4 && row.comparison.audit===2 && !row.errors);
    assert.deepEqual(s.result().rows[0].tabs,[1]);
    for(const row of s.result().rows){
      assert(row.continuity.receipt);
      if(row.mode==='keyboard')assert.deepEqual(row.continuity.focus,[true]);
      assert(row.comparison.displayed && row.comparison.correct && !row.effects.outside);
      assert.deepEqual(row.effects.commits,[row.actions.length]);
      assert.equal(row.effects.changes.at(-1),row.mode==='pointer'?3:1);
    }
    assert.deepEqual(s.result().rows[0].effects.changes,[2,0,0,1]);
    assert.deepEqual(s.result().rows[0].travel,[1,2,3]);
    assert.deepEqual(s.result().rows[0].travelView,[true,true,true]);
    const page=await browser.newPage({viewport:{width:320,height:650}});
    await page.goto('http://127.0.0.1:'+server.address().port);
    const pair={
      winner:{selector:'#a',text:'Front $5'},
      runnerUp:{selector:'#b',text:'Back $5'},
      summary:{selector:'#gap',text:'Same price'}
    };
    assert(await operator.comparison(page,pair));
    assert(!await operator.comparison(page,{...pair,runnerUp:pair.winner}));
    await page.locator('#gap').evaluate(el=>el.textContent='Save $3');
    assert(!await operator.comparison(page,pair));
    await page.locator('#gap').evaluate(el=>el.textContent='Same price');
    await page.evaluate(()=>{
      const cover=document.body.appendChild(document.createElement('div'));
      Object.assign(cover.style,{position:'fixed',inset:'0',background:'white'});
    });
    assert(!await operator.comparison(page,pair));
    await page.evaluate(()=>document.body.lastElementChild.remove());
    await page.locator('#b').evaluate(el=>el.style.marginTop='800px');
    assert(!await operator.comparison(page,pair));
    await page.close();
    console.log('Independent sessions, isolation, keyboard restriction and persistence passed');
  } finally {server.close();await browser.close();fs.rmSync(dir,{recursive:true,force:true});}
}
test().catch(error=>{console.error(error);process.exitCode=1;});
