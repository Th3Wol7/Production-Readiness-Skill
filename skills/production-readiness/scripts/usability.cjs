// A coordinator launches an isolated browser. The operator receives only a local invitation.
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const {randomBytes} = require('node:crypto');
const read = file => JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''));
const write = (file,value) => fs.writeFileSync(file,JSON.stringify(value,null,2));

// A second origin-matched page observes local writes, including writes undone in one action.
async function watch(page,task,oracle) {
  if(task.effects==='oracle'){
    if(typeof oracle?.snapshot!=='function')throw Error('Missing business state reader');
    const read=async()=>{
      const value=await oracle.snapshot(page,task.id);
      if(value==null)throw Error('Empty state snapshot');
      return structuredClone(value);
    };
    let previous=await read();
    return async()=>{
      const next=await read();
      const count=Number(!require('node:util').isDeepStrictEqual(previous,next));
      previous=next;
      return count;
    };
  }
  if(!task.effects?.startsWith('local:')||!task.effects.slice(6).trim())
    throw Error('Name the watched local storage key or use oracle');
  const peer=await page.context().newPage();
  const origin=new URL(page.url()).origin;
  const blank=origin+'/.readiness-observer-'+randomBytes(12).toString('hex');
  await peer.route(blank,r=>r.fulfill({contentType:'text/html',body:'<!doctype html>'}));
  await peer.goto(blank);
  await peer.evaluate(key=>{
    let count=0;
    addEventListener('storage',e=>{
      if(e.storageArea===localStorage&&(e.key===key||e.key===null))count++;
    });
    window.takeChanges=()=>{const n=count;count=0;return n;};
  },task.effects.slice(6));
  await page.bringToFront();
  return ()=>peer.evaluate(()=>window.takeChanges());
}

// Check exact text in small, stable evidence elements without scrolling them into view.
async function visibleFacts(page, facts, required) {
  return page.evaluate(({facts,required})=>{
    const nodes=new Set();
    const normalize=s=>s.replace(/\s+/g,' ').trim();
    if(!facts||!required.every(key=>Object.hasOwn(facts,key)))return false;
    return Object.keys(facts).every(key=>{
      const fact=facts?.[key];
      if(!fact?.selector||typeof fact.text!=='string'||!normalize(fact.text))return false;
      const matches=document.querySelectorAll(fact.selector);
      if(matches.length!==1)return false;
      const el=matches[0];
      if(nodes.has(el)||normalize(el.innerText||'')!==normalize(fact.text))return false;
      nodes.add(el);
      for(let parent=el;parent;parent=parent.parentElement){
        const style=getComputedStyle(parent);
        if(style.visibility!=='visible'||Number(style.opacity)===0)return false;
      }
      const range=document.createRange();
      range.selectNodeContents(el);
      const rects=[...range.getClientRects()].filter(r=>r.width&&r.height);
      return rects.length>0 && rects.every(r=>
        r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight&&
        [0.05,0.5,0.95].every(f=>el.contains(document.elementFromPoint(r.x+r.width*f,r.y+r.height/2))));
    });
  },{facts,required});
}

async function comparison(page,facts){
  return visibleFacts(page,facts,['winner','runnerUp','summary']);
}

async function session(browser, url, packet, reviewer, axe, dir, oracle) {
  const rows=[];
  let page,task,row,frozen=false,done=false,before,changes;
  const inside=()=>new URL(page.url()).origin===new URL(url).origin;
  const file=name=>path.join(dir,name);
  async function audit() {
    if (!inside()) throw Error('Unexpected origin');
    if (!await page.evaluate(()=>!!window.axe)) throw Error('Accessibility audit unavailable');
    const result=await page.evaluate(async()=>{
      const report=await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
      return {overflow:document.documentElement.scrollWidth>innerWidth+1,
        rules:report.violations.map(v=>[v.id,v.impact||'unknown',v.nodes.map(n=>n.target)])};
    });
    row.audits++;
    row.overflow ||= result.overflow;
    for(const [id,impact,targets] of result.rules) {
      row.issues[id]=impact;
      row.targets[id]=targets;
    }
    await page.screenshot({path:file(rows.length+'-'+row.audits+'.png'),animations:'disabled'});
  }
  async function start() {
    task=packet.tasks[rows.length];
    frozen=false;
    row={id:task.id,mode:task.mode,errors:0,actions:[],tabs:[],travel:[],travelView:[],audits:0,issues:{},targets:{},dialogs:0,overflow:false};
    const touch=task.mode==='touch';
    const context=await browser.newContext({viewport:touch?{width:360,height:780}:{width:1280,height:800},hasTouch:touch,reducedMotion:'reduce'});
    page=await context.newPage();
    const current=row;
    page.on('dialog',async d=>{current.dialogs++;await d.dismiss();});
    page.setDefaultTimeout(2500);
    await page.addInitScript({path:axe});
    const response=await page.goto(url,{timeout:20000});
    if(!response?.ok())throw Error('Application did not start');
    changes=await watch(page,task,oracle);
    row.effects={source:task.effects,commits:[],changes:[],outside:0};
    if(task.contrast&&(typeof oracle?.answer!=='function'||typeof oracle.display!=='function'))
      throw Error('Comparison needs answer and display judges');
    if(task.followupLimit!==undefined){
      if(typeof oracle?.receipt!=='function')throw Error('Supply visible receipt facts');
      row.continuity={focus:[],receipt:false};
    }
    if(oracle)before=await oracle.before(page,task.id);
    await audit();
  }
  async function state(error) {
    if(done)return {finished:true};
    const tree=await page.locator('body').ariaSnapshot();
    const focus=await page.evaluate(()=>{
      const el=document.activeElement;
      if(!el||el===document.body)return 'document';
      return [el.tagName,el.getAttribute('aria-label'),el.labels?.[0]?.innerText,el.innerText?.slice(0,100),el.getAttribute('placeholder')].filter(Boolean).join(' ');
    });
    await page.screenshot({path:file('view.png'),animations:'disabled'});
    return {answerNeeded:!!task.contrast&&!row.comparison,compareNeeded:!!task.compare&&!row.comparison,goal:task.goal,mode:task.mode,left:task.budget-row.actions.length,firstNeeded:!row.first,afterReload:frozen,error,focus,tree};
  }
  async function act(list) {
    if(!Array.isArray(list))throw Error('Use a list of actions');
    for(const cmd of list) {
      if(!Array.isArray(cmd))throw Error('Invalid action');
      const commit=cmd[0]==='commit';
      const [op,a,b,c]=commit?cmd.slice(1):cmd;
      if(commit&&(!['role','at','text','type','select','key'].includes(op)||
         (op==='key'&&['Tab','Shift+Tab'].includes(a))))return state('Invalid commit action');
      if(commit&&task.compare&&!row.comparison)return state('Record comparison before committing');
      if(op==='first' && !row.first && typeof a==='string' && a.trim().length>=8) {
        row.first=a;continue;
      }
      if (!row.first)return state('Describe your first choice before acting');
      if(op==='audit'){await audit();continue;}
      if(op==='compare' && task.compare && !frozen && !row.comparison) {
        if(!['visible','scroll','separate','unknown'].includes(a)||typeof b!=='string'||b.trim().length<12)
          return state('Describe where the relevant differences were visible');
        await audit();
        if(task.contrast&&c!==null&&!Number.isSafeInteger(c))return state('Supply an integer answer or null');
        row.comparison={layout:a,reason:b,audit:row.audits,beforeCommit:!row.effects.commits.length};
        if(task.contrast){
          const facts=await oracle.display(page,task.id,before);
          row.comparison.displayed=await comparison(page,facts);
          row.comparison.answer=c;
          row.comparison.correct=c!==null&&await oracle.answer(task.id,c,before)===true;
        }
        continue;
      }
      if(op==='reload'&&!frozen) {
        if(task.compare&&!row.comparison)return state('Record how you compared alternatives before reload');
        await audit();
        await page.reload({timeout:20000});
        frozen=true;
        if(row.continuity){
          const facts=await oracle.receipt(page,task.id,before);
          row.continuity.receipt=await visibleFacts(page,facts,['target','choice','status']);
        }
        await audit();
        return state();
      }
      if(op==='finish' && frozen && typeof a==='boolean' && Number.isInteger(b) && b>=1 && b<=7 && typeof c==='string' && c.trim().length>=8) {
        row.claimed=a;row.ease=b;row.note=c;
        row.checks=oracle?await oracle.check(page,task.id,before):{observedAfterReload:a};
        row.effects.outside+=await changes();
        rows.push(row);
        await page.context().close();
        if(rows.length===packet.tasks.length)done=true;
        else await start();
        return state();
      }
      if(frozen)return state('Finish with success, ease from 1 to 7, and an observation');
      if(row.actions.length>=task.budget)return state('Budget exhausted. Reload then finish');
      const keyboard=task.mode==='keyboard';
      const click=['role','text','at'].includes(op);
      if(!['key','type','scroll','select'].includes(op)&&!click)return state('Unsupported command');
      if(keyboard && (click||op==='select'||op==='scroll'))return state('Keyboard only');
      row.effects.outside+=await changes();
      row.actions.push(click?'click':op);
      if(commit)row.effects.commits.push(row.actions.length);
      try {
        if(!inside())throw Error('Outside application');
        if(click) {
          const touch=task.mode==='touch';
          if(op==='at') {
            if(touch)await page.touchscreen.tap(a,b);
            else await page.mouse.click(a,b);
          } else {
            const locator=op==='role'?page.getByRole(a,{name:b,exact:true}):page.getByText(a,{exact:true});
            const target=locator.filter({visible:true}).nth(op==='role'?(c??0):(b??0));
            if(touch)await target.tap();
            else await target.click();
          }
        } else if(op==='key') {
          if(!/^(?:Tab|Shift\+Tab|Control\+a|Enter|Space|Backspace|Delete|Escape|Arrow(?:Up|Down|Left|Right)|Home|End|PageDown|PageUp|F2|F4|[a-zA-Z0-9\/])$/.test(a))throw Error('Invalid key');
          if(a==='Tab'||a==='Shift+Tab')row.tabs.push(row.actions.length);
          if(/^(Tab|Shift\+Tab|Arrow\w+|Home|End|PageUp|PageDown|F2|F4)$/.test(a))
            row.travel.push(row.actions.length);
          await page.keyboard.press(a);
        } else if(op==='type') {
          if(typeof a!=='string'||a.length>500||/[\r\n\t]/.test(a))throw Error('Type one field');
          await page.keyboard.insertText(a);
        } else if(op==='scroll')await page.mouse.wheel(0,a);
        else await page.getByRole('combobox',{name:a,exact:true}).selectOption({label:b});
        await page.waitForTimeout(150);
        row.overflow ||= await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
      } catch {
        row.errors++;
        return state('Could not perform '+op+'. Remaining actions skipped');
      } finally {
        row.effects.changes.push(await changes());
        if(keyboard&&row.travel.at(-1)===row.actions.length){
          row.travelView.push(await page.evaluate(key=>{
            const el=document.activeElement;
            if(!el||el===document.body)return ['PageDown','PageUp','Home','End'].includes(key);
            const target=el.getAttribute('aria-activedescendant');
            const item=target?document.getElementById(target):el;
            if(!item?.checkVisibility({opacityProperty:true,visibilityProperty:true}))return false;
            const r=item.getBoundingClientRect();
            return r.width>0&&r.height>0&&r.top>=0&&r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight&&
              [.12,.5,.88].every(y=>item.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height*y)));
          },a));
        }
        if(commit&&row.continuity&&keyboard){
          row.continuity.focus.push(await page.evaluate(()=>{
            const el=document.activeElement;
            if(!el||el===document.body||el.disabled||el.closest('[inert]'))return false;
            const r=el.getBoundingClientRect();
            return el.checkVisibility({opacityProperty:true,visibilityProperty:true}) &&
              r.bottom>0&&r.right>0&&r.top<innerHeight&&r.left<innerWidth &&
              el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
          }));
        }
      }
    }
    return state();
  }
  await start();
  return {act,result:()=>done?{reviewer,rows,report:packet.report,artifact:packet.artifact,nonce:packet.nonce}:null};
}

async function host([invitation,url,artifact,reviewer,launch,axe,dir,judge]) {
  const packet=read(invitation);
  if(packet.artifact!==artifact||reviewer.trim().toLowerCase()===packet.author.trim().toLowerCase())throw Error('Wrong artifact or reviewer');
  if(!['http:','https:'].includes(new URL(url).protocol))throw Error('Use a test site');
  fs.mkdirSync(dir,{recursive:true});
  const browser=await require(path.resolve(launch))();
  try {
    const operator=await session(browser,url,packet,reviewer,path.resolve(axe),dir,judge?require(path.resolve(judge)):null);
    const token=randomBytes(24).toString('hex');
    let busy=false;
    const server=http.createServer(async(req,res)=>{
      if(req.method!=='POST'||req.headers.authorization!==token||req.headers.origin||busy){res.writeHead(403).end();return;}
      busy=true;
      try {
        let body='';
        req.setEncoding('utf8');
        for await(const chunk of req){body+=chunk;if(body.length>32000)throw Error('Too large');}
        const state=await operator.act(JSON.parse(body));
        if(operator.result())write(path.join(dir,'usability.json'),operator.result());
        res.writeHead(200,{'Content-Type':'application/json'}).end(JSON.stringify(state));
        if(state.finished)server.close();
      } catch(error){console.error(error);res.writeHead(500).end('Session error');}
      finally{busy=false;}
    });
    await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
    const invite=path.join(dir,'invite.json');
    const timer=setTimeout(()=>server.close(),30*60*1000);
    timer.unref();
    try {
      write(invite,{port:server.address().port,token});
      await new Promise(resolve=>server.once('close',resolve));
      if(!operator.result())throw Error('Incomplete evaluation');
    } finally {fs.rmSync(invite,{force:true});server.close();}
  } finally {await browser.close();}
}

async function main() {
  const [action,...args]=process.argv.slice(2);
  if(action==='host')return host(args);
  if(action!=='act')throw Error('Use host or act');
  const {port,token}=read(args[0]);
  const response=await fetch('http://127.0.0.1:'+port,{method:'POST',headers:{authorization:token},body:args[1]||'[]'});
  if(!response.ok)throw Error('Session unavailable');
  const {tree,...meta}=await response.json();
  console.log(JSON.stringify(meta),tree||'');
}
if(require.main===module)main().catch(error=>{console.error(error);process.exitCode=1;});
module.exports=session;
module.exports.comparison=comparison;
