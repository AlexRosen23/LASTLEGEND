/* V22 historically grounded career-edition catalog. Game ratings intentionally inherit originals. */
(function(){
'use strict';
const eras=[
 ['xiomara-garmere','Glenmont Snowhawks','1994-95',32],
 ['xiomara-garmere','Greenhaven Canyoneers','2005-06',32],
 ['ren-inglevale','Brooklake Gryphons','2016-17',35],
 ['ren-inglevale','Elmmarsh Palominos','2021-22',7],
 ['ren-inglevale','Fernmouth Lumberjacks','2023-24',35],
 ['stellan-galegate','Clayhaven Athletic','2007-08',7],
 ['stellan-galegate','Redlake Harriers','2018-19',7],
 ['sawyer-corrfield','Dunmere Redwoods','1992-93',99],
 ['dario-brackster','Cedarland Wranglers','2002-03',23],
 ['ardell-uxson','Redmere Asteroids','2023',8],
 ['teodor-dracombe','Sunwood Nightjars','1996',3],
 ['evander-jasworth','Redford Sphinxes','2019',15]
];
function install(){
 if(typeof opts==='undefined'||!opts.profiles||!opts.perks)return 0;let count=0;
 for(const [parent,team,era,number] of eras){
  const base=opts.profiles.get(parent),id=parent+'-'+team.toLowerCase().replace(/[^a-z0-9]+/g,'-')+'-'+era.replace(/[^0-9]/g,'');
  if(!base||opts.profiles.has(id))continue;
  const sig=opts.perks.signatures.find(p=>p.athlete_id===parent);
  if(!sig)continue;
  const edition={...base,id,team,era:team+' '+era,number,edition_of:parent,verification_status:'PROVISIONAL',
    ratings:{...base.ratings},behavior:{...base.behavior},secondary:[...base.secondary],perk:sig.id+'__'+id,
    source_url:null,source_note:'Historical team/era; edition ratings cloned from base fictional game profile'};
  opts.athletes.push(edition);opts.profiles.set(id,edition);opts.perks.signatures.push({...sig,id:edition.perk,athlete_id:id});
  count++;
 }
 if(count){window.LastLegendSpectator?.refreshTeamOptions?.();renderGrid();window.LastLegendWebsite?.renderLegends?.();window.LastLegendWebsite?.renderLobby?.();}
 return count;
}
window.LastLegendErasV22=Object.freeze({eras,install});
document.addEventListener('DOMContentLoaded',()=>{if(opts?.profiles)install();else window.addEventListener('load',install,{once:true});});
})();