// Optional supplementary probe for a deployed entry screen.
const path = require('node:path');
const fs = require('node:fs');
async function run() {
  const [launch,url,out] = process.argv.slice(2);
  const browser = await require(path.resolve(launch))();
  const rows=[];
  try {
    for(const width of [1280,320]){
      const page=await browser.newPage({viewport:{width,height:760},reducedMotion:'reduce'});
      const response=await page.goto(url);
      if(!response.ok())throw Error('Entry screen unavailable');
      await page.evaluate(()=>document.fonts.ready);
      const layout=await page.evaluate(()=>{
        const controls=[...document.querySelectorAll('button,a[href],input,select,textarea,[role=button]')]
          .filter(el=>el.getClientRects().length && getComputedStyle(el).visibility!=='hidden'&&!el.matches(':disabled'));
        return {
          overflow:document.documentElement.scrollWidth>innerWidth+1,
          small:controls.filter(el=>{const r=el.getBoundingClientRect();return Math.min(r.width,r.height)<24}).length,
          controls:controls.length
        };
      });
      await page.screenshot({path:out+'/'+width+'.png'});
      const seen=new Set(),obstructed=[];
      for(let i=0;i<80;i++){
        await page.keyboard.press('Tab');
        await page.waitForTimeout(65);
        const focus=await page.evaluate(()=>{
          const el=document.activeElement;
          if(!el||el===document.body)return null;
          const box=el.getBoundingClientRect();
          const center=document.elementFromPoint(box.x+box.width/2,box.y+box.height/2);
          return {index:[...document.querySelectorAll('*')].indexOf(el),visible:!!center && el.contains(center),
            name:(el.getAttribute('aria-label')||el.innerText||el.tagName).slice(0,65)};
        });
        if(!focus)break;
        if(seen.has(focus.index))continue;
        seen.add(focus.index);
        if(!focus.visible){
          obstructed.push(focus);
          if(obstructed.length===1)await page.screenshot({path:out+'/'+width+'-obstructed.png'});
        }
      }
      rows.push({width,...layout,tabStops:seen.size,obstructed});
      await page.close();
    }
    fs.writeFileSync(out+'/reflow.json',JSON.stringify(rows,null,2));
  } finally {await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
