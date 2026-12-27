/* V15 public seeded challenges without fake accounts, backend or global leaderboards. */
(function(){
'use strict';
const $=id=>document.getElementById(id);
const validSeed=n=>Number.isSafeInteger(n)&&n>=0&&n<=2147483647;
/* The rivalry AI changes the result, so a link says when it is off (i:0). */
const aiOn=()=>!$('v26-ai')||$('v26-ai').checked;
function make(override){
 const selected=override||opts.selected;
 if(selected.length<2||selected.length>12||new Set(selected).size!==selected.length)return null;
 if(selected.some(id=>!opts.profiles.has(id)))return null;
 const seed=Number($('seed').value);
 if(!validSeed(seed))return null;
 const payload={v:1,s:seed,a:$('arena').value,m:$('mode').value,r:selected};
 if(!aiOn())payload.i=0;
 return payload;
}
function encode(p){return encodeURIComponent(JSON.stringify(p));}
function decode(str){
 if(!str||str.length>2500)return null;
 try{
  const p=JSON.parse(decodeURIComponent(str));
  if(!p||p.v!==1||!validSeed(p.s)||!['WILDERNESS','CITY','RUINS','FROZEN'].includes(p.a)||!['BALANCED','REALISTIC','CHAOS'].includes(p.m)||![undefined,0,1].includes(p.i))return null;
  if(!Array.isArray(p.r)||p.r.length<2||p.r.length>12||new Set(p.r).size!==p.r.length||p.r.some(id=>typeof id!=='string'||!opts.profiles.has(id)))return null;
  return p;
 }catch(e){return null;}
}
function challengeURL(p){
 const url=new URL(location.href);url.hash='/play?llchallenge='+encode(p);url.search='';return url.toString();
}
function apply(p){
 if(!p||!window.LastLegendWebsite)return false;
 $('random-map').checked=false;$('seed').value=String(p.s);$('arena').value=p.a;$('mode').value=p.m;
 if($('v26-ai'))$('v26-ai').checked=p.i!==0;
 $('match-size').value=String(p.r.length);$('match-size').dispatchEvent(new Event('change',{bubbles:true}));
 opts.selected=p.r.slice();
 renderSlots();renderGrid();
 window.LastLegendWebsite.goto('play');
 const s=$('size-status');if(s)s.textContent='Shared seeded challenge loaded. This exact lineup, arena, mode and seed can be replayed.';
 return true;
}
function announce(t){const r=$('site-live-region');if(r)r.textContent=t;}
/* The live region is for screen readers only: say it on the page too. */
let note=null;
function answer(button,t){
 announce(t);
 if(!note){note=document.createElement('p');note.id='v15-share-note';note.style.cssText='margin:10px 0 0;overflow-wrap:anywhere';}
 note.textContent=t;button.parentElement.after(note);
}
async function copy(text){
 try{if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(text);return true;}}catch(e){}
 const input=document.createElement('textarea');input.value=text;input.setAttribute('readonly','');
 input.style.cssText='position:fixed;left:8px;top:8px;z-index:9999';document.body.appendChild(input);input.select();
 let ok=false;try{ok=document.execCommand('copy');}catch(e){}input.remove();return ok;
}
async function share(button,fromWinner){
 const p=make(fromWinner&&opts.match?opts.match.roster.slice():undefined);
 if(!p){answer(button,'Share challenges require 2–12 selected legends and a valid seed.');return;}
 if(p.r.some(id=>id.startsWith('custom-')||id.startsWith('roster-'))){answer(button,'This lineup has a character that exists only on this device, so a link would not work for anyone else.');return;}
 if(fromWinner&&opts.match){p.s=opts.match.seed;p.a=opts.match.arena;p.m=opts.match.mode;delete p.i;if(opts.match.advancedAI===false)p.i=0;}
 const link=challengeURL(p),ok=await copy(link);
 answer(button,ok?'Challenge link copied.':'Copy unavailable. Link: '+link);
}
function init(){
 const action=document.querySelector('#draft-view .draft-actions');
 if(action&&!$('v15-share'))action.insertAdjacentHTML('beforeend','<button type="button" id="v15-share" class="btn btn-secondary" title="Copy a link containing the draft, arena, mode, and seed">SHARE SEEDED CHALLENGE ↗</button>');
 function readChallenge(){
  const query=location.hash.match(/[?&]llchallenge=([^&]+)/);
  if(!query)return;
  const p=decode(query[1]);
  if(p){apply(p);return;}
  // Current team players arrive after the page: read the link again then, before calling it invalid.
  const text=opts.rostersReady?'Challenge link was invalid or referred to unavailable competitors.':'Loading the current team rosters for this challenge…';
  announce(text);if($('size-status'))$('size-status').textContent=text;
 }
 // Also support opening a challenge from the same tab: hash-only navigation
 // does not reload the document and never fires load a second time.
 window.addEventListener('hashchange',readChallenge);
 window.addEventListener('lastlegend:rosters',readChallenge);
 readChallenge();
 document.addEventListener('click',function(e){
  const draft=e.target.closest('#v15-share'),finished=e.target.closest('#v15-share-finished');
  if(draft||finished){e.preventDefault();share(draft||finished,!!finished);}
 });
}
window.LastLegendChallenges=Object.freeze({make,encode,decode,apply,challengeURL});
window.addEventListener('load',init);
})();