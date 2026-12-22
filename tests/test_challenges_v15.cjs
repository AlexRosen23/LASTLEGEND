'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const code=fs.readFileSync(path.join(root,'ui/challenges-v15.js'),'utf8');
const doc={getElementById:()=>null,querySelector:()=>null,addEventListener:()=>{}};
const fakeWindow={addEventListener:()=>{},isSecureContext:false},ctx={window:fakeWindow,document:doc,location:{href:'https://example.org/#/play',hash:'#/play'},opts:{selected:[],profiles:new Map(),matchSize:12},URL,Set,Event:function(){}};
vm.runInNewContext(code,ctx);const api=fakeWindow.LastLegendChallenges;
assert(api);
assert(html.includes('id="v15-share-finished"'));
assert(code.includes("window.addEventListener('hashchange',readChallenge)"));
const payload={v:1,s:1900,a:'CITY',m:'CHAOS',r:['a','b']};
ctx.opts.profiles=new Map([['a',{}],['b',{}]]);
assert.equal(api.decode(api.encode(payload)).s,1900);
assert.equal(api.decode(api.encode({...payload,s:-1})),null);
assert.equal(api.decode(api.encode({...payload,r:['a','a']})),null);
assert.equal(api.decode(api.encode({...payload,r:['a','unknown']})),null);
assert.match(api.challengeURL(payload),/#\/play\?llchallenge=/);
console.log('V15: safely encoded/validated public challenge links and actions passed');

// 2026-12-21: links that work for the person who opens them, and a visible answer for the person who shares.
(async()=>{
 function page({hash='#/play',ids=['a','b'],ai=true,rostersReady=true}={}){
  const els={};for(const [id,value] of Object.entries({seed:'1900',arena:'CITY',mode:'CHAOS','match-size':'12'}))els[id]={value,dispatchEvent(){}};
  els['random-map']={checked:true};els['v26-ai']={checked:ai};els['size-status']={textContent:''};els['site-live-region']={textContent:''};
  const win={},doc={},notes=[];
  const button={parentElement:{after:n=>notes.push(n)}};
  const listen=map=>(type,fn)=>(map[type]=map[type]||[]).push(fn);
  const page={els,button,notes,copied:[],shared:[],
   fire:type=>(win[type]||[]).forEach(fn=>fn({})),
   click:id=>doc.click.forEach(fn=>fn({preventDefault(){},target:{closest:s=>s==='#'+id?button:null}}))};
  page.opts={selected:ids.slice(),profiles:new Map(ids.map(id=>[id,{}])),matchSize:12,match:null,rostersReady};
  const location={href:'https://example.org/'+hash,hash};
  const w={addEventListener:listen(win),isSecureContext:true,LastLegendWebsite:{goto:()=>{location.hash='#/play'}}};
  vm.runInNewContext(code,{window:w,location,opts:page.opts,URL,Set,Event:function(){},renderSlots(){},renderGrid(){},
   navigator:{clipboard:{writeText:async t=>{page.copied.push(t)}}},
   document:{getElementById:id=>els[id]||null,querySelector:()=>null,addEventListener:listen(doc),createElement:()=>({style:{},remove(){}})}});
  page.api=w.LastLegendChallenges;page.fire('load');return page;
 }
 const settle=()=>new Promise(resolve=>setTimeout(resolve,5));
 const linkFor=p=>'#/play?llchallenge='+api.encode(p);

 // A link with current team players is opened before their rosters have loaded.
 const early=page({hash:linkFor({v:1,s:7,a:'RUINS',m:'BALANCED',r:['a','active-nba-1']}),ids:['a'],rostersReady:false});
 early.opts.selected=[];
 assert.doesNotMatch(early.els['size-status'].textContent,/invalid/i,'not refused while the rosters are loading');
 early.opts.profiles.set('active-nba-1',{});early.opts.rostersReady=true;early.fire('lastlegend:rosters');
 assert.deepEqual([...early.opts.selected],['a','active-nba-1'],'loaded once the rosters are in');
 assert.equal(early.els.seed.value,'7');

 // A link that really is unusable says so where it can be seen.
 const broken=page({hash:linkFor({v:1,s:7,a:'RUINS',m:'BALANCED',r:['a','gone']})});
 assert.match(broken.els['size-status'].textContent,/invalid|unavailable/i);

 // The rivalry AI changes the result, so the link carries it. Old links have no setting: the default, on.
 const off=page({ai:false}),payload=off.api.make();
 assert.equal(payload.i,0);
 const opened=page();opened.api.apply(opened.api.decode(opened.api.encode(payload)));
 assert.equal(opened.els['v26-ai'].checked,false);
 const old=page({ai:false});old.api.apply(old.api.decode(old.api.encode({v:1,s:1,a:'CITY',m:'CHAOS',r:['a','b']})));
 assert.equal(old.els['v26-ai'].checked,true);
 assert.equal(api.decode(api.encode({v:1,s:1,a:'CITY',m:'CHAOS',r:['a','b'],i:'x'})),null);
 // After a match, the link is for the match that was played, whatever the switch says now.
 const played=page({ai:true});played.opts.match={roster:['a','b'],seed:5,arena:'CITY',mode:'CHAOS',advancedAI:false};
 played.click('v15-share-finished');await settle();
 assert.equal(played.api.decode(played.copied[0].split('llchallenge=')[1]).i,0);
 assert(html.includes('opts.match.advancedAI='),'startMatch keeps the setting with the match');

 // The person who shares sees what happened: copied, refused, or a character nobody else has.
 const ok=page();ok.click('v15-share');await settle();
 assert.equal(ok.copied.length,1);assert.match(ok.notes[0]?.textContent||'',/copied/i);
 const big=page({ids:Array.from({length:13},(_,i)=>'p'+i)});big.click('v15-share');await settle();
 assert.equal(big.copied.length,0);assert.match(big.notes[0]?.textContent||'',/2–12/);
 const mine=page({ids:['a','custom-blaze-1']});mine.click('v15-share');await settle();
 assert.equal(mine.copied.length,0);assert.match(mine.notes[0]?.textContent||'',/only on this device/i);
 assert(/finally\{[^}]*rostersReady=true/.test(html),'the page says when the rosters are in, also when they fail');
 console.log('V15: links wait for rosters, carry the AI setting and answer visibly');
})().catch(e=>{console.error(e);process.exit(1)});
