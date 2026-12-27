'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const modules=['rosters-v18','abilities-v19','cinema-v20','worlds-v21','eras-v22','tournaments-v23','daily-v24','replay-v25','rival-ai-v26','creator-v27','data-v28','broadcast-v29','polish-v30'];
for(const name of modules){const file=path.join(root,'ui',name+'.js'),js=fs.readFileSync(file,'utf8');
 assert(html.includes('src="ui/'+name+'.js"'),name+' not loaded');
 assert.doesNotThrow(()=>new vm.Script(js,{filename:name+'.js'}),name+' syntax');}
for(const name of ['v18-v22','v23-v25','v26-v28','v29-v30'])assert(html.includes('ui/future-'+name+'.css'));
assert(html.includes('advancedAI:!!document.getElementById'));
assert(html.includes('this.rivalries=new Map()'));
assert(html.includes('id="victory-home"'));
console.log('V18–V30: module syntax, boot references, AI opt-in and V17 continuity passed');


// 2026-12-21: the daily draw is the same for everyone, so it uses only what every visitor has.
{
 const base=Array.from({length:40},(_,i)=>({id:'base-'+i,sport:'Basketball',edition_of:null}));
 const load=athletes=>{const window={};vm.runInNewContext(fs.readFileSync(path.join(root,'ui/daily-v24.js'),'utf8'),{window,opts:{athletes},document:{addEventListener(){},getElementById:()=>null}});return window.LastLegendDaily;};
 const custom=Array.from({length:20},(_,i)=>({id:'custom-mine-'+i,sport:'Basketball',edition_of:null,verification_status:'CUSTOM',collection_tags:['CUSTOM']}));
 const active=Array.from({length:400},(_,i)=>({id:'active-nba-'+i,sport:'Basketball',edition_of:null,collection_tags:['ACTIVE_LEAGUES_V24','ACTIVE_NBA_V24']}));
 const expected=JSON.stringify(load(base).daily('2026-12-21'));
 assert.equal(JSON.stringify(load([...base,...custom]).daily('2026-12-21')),expected,'own custom characters change nothing');
 assert.equal(JSON.stringify(load([...base,...active]).daily('2026-12-21')),expected,'the roster snapshot changes nothing');
 console.log('V24: the daily draw is the same with and without custom characters or the roster snapshot');
}
