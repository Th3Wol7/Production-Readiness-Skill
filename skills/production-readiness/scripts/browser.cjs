// The caller supplies a browser from the project's own Playwright installation.
const fs = require('node:fs');
const path = require('node:path');

function layout() {
  const visible = [...document.querySelectorAll('body *')].filter(el =>
    el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');
  const controls = visible.filter(el => el.matches(
    'input:not([type=hidden]),select,textarea,button,a[href],[role=button]'));
  const text = document.body.innerText;
  // Report rule names only. A reviewer decides whether the wording belongs to the product.
  const copy = new Set();
  for (const el of visible) {
    if (!el.matches('button,a[href],[role=button],h1,h2,h3,label,[role=status],[role=alert],output,input,textarea')) continue;
    const value = (el.innerText || '').trim();
    const label = el.getAttribute('aria-label') || '';
    const words = [value,label,el.placeholder].filter(Boolean).join(' ');
    if (/\b(?:in order to|due to the fact that|it is important to note|seamlessly|effortlessly|game-changing)\b/i.test(words)) copy.add('filler');
    if (/\b(?:great question|let me know if|hope this helps|happy to help)\b/i.test(words)) copy.add('chat');
    if (/\s(?:--|[-–])\s|—/u.test(words)) copy.add('dash');
    if (/[\p{Extended_Pictographic}←→↑↓]|->|<-/u.test(value)) copy.add('symbol');
    if (el.matches('button,a,[role=button]') && /^(click here|submit|ok|yes|no|go|more)$/i.test(value)) copy.add('vague');
    if (el.matches('[role=alert],[role=status],output') &&
        /^(success|oops|error|something went wrong|operation successful)[.!]?$/i.test(value)) copy.add('feedback');
  }
  return {
    width: innerWidth,
    copy: [...copy].sort(),
    horizontalRegions: visible.filter(el=>el.clientWidth && el.scrollWidth>el.clientWidth+2 &&
      ['scroll','auto'].includes(getComputedStyle(el).overflowX)).length,
    crowded: controls.filter(el => {
      if (!el.matches('input:not([type=checkbox],[type=radio]),select,textarea')) return false;
      const parent=el.closest('form,dialog,fieldset,[role=dialog],main');
      if (!parent) return false;
      const box=el.getBoundingClientRect(), frame=parent.getBoundingClientRect();
      return Math.min(box.left-frame.left,frame.right-box.right)<8;
    }).length,
    overflow: Math.max(document.documentElement.scrollWidth,document.body.scrollWidth) > innerWidth+1,
    clipped: visible.filter(el => el.clientWidth && el.innerText &&
      ['hidden','clip'].includes(getComputedStyle(el).overflowX) &&
      el.scrollWidth > el.clientWidth+2).length,
    small: controls.filter(el => {
      const box = el.getBoundingClientRect();
      return Math.min(box.width,box.height)<24;
    }).length,
    unnamed: controls.filter(el => !el.innerText?.trim() && !el.labels?.length &&
      !el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby') &&
      !el.title && !el.querySelector('img[alt]') && !el.matches('input[type=submit],input[type=button]')).length,
    symbols: controls.filter(el => /[\p{Extended_Pictographic}←→↑↓]|->|<-|=>/u.test(el.innerText)).length,
    longDashes: (text.match(/[—–]|--/g)||[]).length,
    actions: controls.filter(el=>el.matches('button,[role=button]')).length
  };
}

// Inspect what a user sees without causing the browser to reveal it.
async function frame(page, {focus, facts=[]}={}) {
  if (!Array.isArray(facts)) throw Error('Supply a list of CSS selectors');
  const hidden=await page.evaluate(({focus,facts})=>{
    const clear=(el,r)=>r.width>0&&r.height>0&&r.left>=0&&r.top>=0&&
      r.right<=innerWidth&&r.bottom<=innerHeight&&[.12,.5,.88].every(x=>
        [.12,.5,.88].every(y=>el.contains(document.elementFromPoint(r.left+x*r.width,r.top+y*r.height))));
    for(const selector of new Set([...(focus?[focus]:[]),...facts])){
      const matches=document.querySelectorAll(selector);
      if(matches.length!==1)return selector;
      const el=matches[0];
      if(!el.checkVisibility({opacityProperty:true,visibilityProperty:true}))return selector;
      if(selector===focus&&(document.activeElement!==el||!clear(el,el.getBoundingClientRect())))return selector;
      if(facts.includes(selector)){
        const range=document.createRange();
        range.selectNodeContents(el);
        const lines=[...range.getClientRects()].filter(r=>r.width&&r.height);
        if(!el.innerText.trim()||!lines.length||!lines.every(r=>clear(el,r)))return selector;
      }
    }
    return null;
  },{focus,facts});
  if(hidden!==null)throw Error('Missing, unfocused or obscured decision element: '+hidden);
}

module.exports = async function inspect(browser,url,flows) {
  const folder=process.env.READINESS_EVIDENCE;
  const rows=[];
  if (!folder || !Object.keys(flows).length) throw Error('Missing evidence folder or journeys');
  for (const [screen,perform] of Object.entries(flows)) {
    if (!/^[a-z][a-z0-9-]{0,54}$/.test(screen)) throw Error('Invalid journey key');
    for (const mode of ['desktop','phone']) {
      const phone=mode==='phone';
      const viewport=phone ? {width:360,height:800} : {width:1366,height:850};
      const page=await browser.newPage({viewport,hasTouch:phone,reducedMotion:'reduce'});
      page.setDefaultTimeout(6500);
      const errors=[];
      const events=new Set();
      const states=[];
      page.on('pageerror',error=>errors.push(error.name));
      page.on('dialog',async dialog=>{errors.push(dialog.type());await dialog.dismiss();});
      try {
        await page.exposeFunction('__recordInteraction',type=>events.add(type));
        await page.addInitScript(()=>{
          for (const type of ['click','keydown','touchstart','input']) {
            addEventListener(type,event=>{
              if (!event.isTrusted) return;
              if (type==='keydown' && !['Tab','Enter',' ','Escape','ArrowDown','ArrowUp'].includes(event.key)) return;
              window.__recordInteraction(type==='keydown'?event.key:type);
            },true);
          }
        });
        const frames=[];
        const capture=async (options) => {
          await page.evaluate(()=>document.fonts.ready);
          const state=await page.evaluate(layout);
          if (state.overflow) errors.push('page overflows');
          if(options)await frame(page,options);
          const name=screen+'-'+mode+'-'+frames.length+'.png';
          await page.screenshot({path:path.join(folder,name),animations:'disabled'});
          frames.push(name);
          states.push(state);
        };
        const response=await page.goto(url,{waitUntil:'domcontentloaded'});
        if (!response?.ok()) throw Error('Cannot open application');
        await capture();
        const outcome=await perform(page,mode,capture);
        await outcome.waitFor({state:'visible'});
        if (!(await outcome.evaluate(el=>{
          const r=el.getBoundingClientRect();
          return el.checkVisibility({opacityProperty:true,visibilityProperty:true}) &&
            r.top>=0&&r.left>=0&&r.bottom<=innerHeight&&r.right<=innerWidth&&
            el.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
        }))) errors.push('outcome obscured');
        await capture();
        const file=frames.at(-1);
        if (phone) {
          await page.setViewportSize({width:320,height:800});
          await capture();
        }
        if (phone ? !events.has('touchstart') : !events.has('Tab') || !(events.has('Enter')||events.has(' '))) {
          errors.push(phone?'exercise touch':'exercise Tab and keyboard activation');
        }
        if (errors.length) throw Error(screen+' '+mode+' '+errors.join(', '));
        rows.push({screen,mode,file,frames,states,events:[...events]});
      } finally {
        await page.close();
      }
    }
  }
  fs.writeFileSync(path.join(folder,'browser.json'),JSON.stringify(rows));
};

module.exports.frame = frame;

// Read only stable business data. The caller waits for the transition and pending writes.
module.exports.navigation = async function navigation(read, move) {
  const {isDeepStrictEqual} = require('node:util');
  const before = structuredClone(await read());
  if (before == null) throw Error('Navigation requires a state snapshot');
  await move();
  if (!isDeepStrictEqual(before, await read())) throw Error('Navigation changed business state');
};

// Standalone mode uses the same journey module as a delivery probe.
if (require.main===module) {
  (async()=>{
    const [launch,url,flows,folder]=process.argv.slice(2);
    if(!folder||!/^https?:\/\//.test(url))throw Error('Usage: browser launch.cjs URL flows.cjs evidence-directory');
    fs.mkdirSync(folder,{recursive:true});
    process.env.READINESS_EVIDENCE=path.resolve(folder);
    const browser=await require(path.resolve(launch))();
    try {await module.exports(browser,url,require(path.resolve(flows)));}
    finally {await browser.close();}
  })().catch(error=>{console.error(error.message);process.exitCode=1;});
}
