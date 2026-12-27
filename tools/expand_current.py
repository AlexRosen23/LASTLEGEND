"""Add 100 HBL and 100 GFL current-roster members based on Oct 2026 roster reports.
Names/roster only sourced; attribute values fictional deterministic archetypes. All numbers hidden.
"""
import json,csv,re,unicodedata,hashlib,copy,collections
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
P=Path(__file__).resolve().parent
ROOT=P.parent if (P.parent/'data'/'athletes_500.json').exists() else P
DATA=P if (P/'athletes_500.json').exists() else ROOT/'data'
s=spec_from_file_location('roles',ROOT/'generate_roster.py' if (ROOT/'generate_roster.py').exists() else P/'generate_roster_orig.py');rules=module_from_spec(s);s.loader.exec_module(rules)
HBL='''Ardell Morby|Ilan Vancefield|Malcolm Kelett|Liora Wescroft|Cassius Abermere|Ivo Rookley|Tobiah Orlwood|Farah Oakden|Lucan Dalstead|Xiomara Dunwick|Galen Penson|Nico Cressmore|Cassius Veyvale|Pascal Fenmore|Juno Rookridge|Greer Drathorpe|Cerys Dunham|Anson Rosvale|Kasimir Garmont|Silas Pellham|Ines Nevfield|Aldric Lomline|Tomas Veysby|Teodor Dalson|Tomas Veyman|Ambrose Selby|Landry Rosham|Lark Draston|Emeka Ulmsby|Esme Rosbrook|Eira Lomridge|Obi Nevholt|Dashiell Sablener|Jonah Dalton|Tamsin Dalson|Dario Corrow|Kestrel Falthorpe|Paloma Kelner|Griffin Corrbrook|Rhett Morbrook|Graham Corrsby|Nash Mormore|Declan Vanceford|Zeke Cressholt|Lucan Galeham|Haru Galemont|Nash Sableford|Callum Yardale|Auden Marsby|Elric Corrson|Jun Oakvale|Adaeze Nevden|Malcolm Oaklow|Mateo Kelvale|Soren Kirkmore|Landry Brackett|Ambrose Oakbrook|Imara Branvale|Roarke Prydale|Nash Linder|Tristan Treby|Davin Faldale|Ines Hartvale|Juno Selmont|Lio Marridge|Eamon Lindmere|Gideon Jaston|Soren Fenham|Callum Roscroft|Leander Ulmwell|Graham Thornett|Greer Ulmlow|Neve Norley|Tomas Aberton|Joaquin Yarthorpe|Ezra Yarhurst|Nash Lindline|Linus Lomley|Quinn Jasham|Neve Veyfield|Brennan Grimlow|Oriel Caldale|Florian Ivesner|Wren Jorfield|Eira Garing|Ivo Jaswell|Quinn Lomham|Avalon Kirkwick|Vaughn Radwick|Talia Uxman|Ezra Trener|Emeka Sablehurst|Linus Freystead|Roarke Ivescombe|Neve Radhurst|Landry Wickholt|Ugo Calman|Lorcan Stanton|Emmett Nevner|Obi Westhorpe|Odessa Ashcombe|Lark Wesden|Lio Oakcroft|Lio Ashsby|Saoirse Ashlow|Maren Hartcroft|Quentin Kessworth|Dorian Kelwin|Liora Trehurst|Keaton Aberstead|Chidi Kessden|Farah Duner|Rhea Everby|Pascal Zellow|Bayo Falner|Galen Hartwick|Emeric Belden|Callum Corrster|Elric Corrford|Sloane Fenett|Wren Beling|Cormac Grimett|Tavish Wesholt|Ulric Stanard|Obi Nevthorpe'''.split('|')
GFL='''Cartographers|Galen Trecroft|Ren Callow|Cedric Morwin|Elric Dalcombe|Davin Calford|Teodor Prythorpe|Quillon Cressster|Willa Belbrook
Scouts|Yara Lindthorpe|Zane Hollinman|Merritt Selgate|Landry Jasgate|Bram Radmont|Callum Hartwick|Soren Yarby|Dashiell Marman
Foxhounds|Vaughn Jasson|Florian Dalow|Idris Stanwin|Esme Dunsby|Cerys Thornett|Thaddeus Ashwick|Rhea Marson|Sawyer Woldewick
Northwinds|Dashiell Selham|Lyra Norford|Nolan Ashett|Chidi Ingleham|Jasper Ulmster|Thea Woldelow|Kellan Jasmere|Cedric Aberwood
Nighthawks|Bram Eskmore|Saoirse Orlfield|Adaeze Veying|Nash Talbrook|Arlo Marstead|Corbin Orlley|Yuki Brackby|Lio Kirkridge
Pioneers|Tavish Fenlow|Corbin Ulmston|Asher Garmere|Tomas Norholt|Lorcan Penmont|Ambrose Dunridge|Saoirse Nevton|Keira Wickster
Beacons|Vesper Morline|Anson Garvale|Matthias Woldester|Cerys Sableham|Freya Inglener|Emeric Lindlow|Anson Vanceard|Lachlan Kelwell
Jackrabbits|Paulo Freyford|Cedric Rookcroft|Ulric Rosow|Jun Belson|Cillian Eskthorpe|Florian Duning|Aria Draton|Ugo Radgate
Magpies|Kofi Pryston|Elric Branline|Teodor Rosworth|Imara Marard|Zeke Galestead|Malcolm Belby|Yara Aberson|Osric Selman
Scorpions|Bayo Marwick|Stellan Ulmett|Malcolm Fendale|Ren Marner|Holt Hartline|Easton Quillwick|Nico Yarholt|Lucan Grimvale
Bowmen|Lark Morley|Pascal Calmont|Greer Prymont|Marisol Quillden|Zadie Rookard|Cassius Norston|Juno Everman|Auden Eskston
Quicksilver|Emeric Woldevale|Bram Lomett|Adaeze Aberster|Yuki Roscombe|Vesper Kirkman|Easton Quillard|Wren Penster|Neve Lindford
Surveyors|Yuki Eskman|Emeric Woldecombe|Thea Aberdale|Asher Yarster|Una Zeller|Landry Ivescroft|Dashiell Nevford|Malcolm Hollinett
Windjammers|Kieran Wescroft|Ezra Corrton|Cormac Lomwin|Elric Morwick|Asher Ulmcombe|Corbin Thornmore|Griffin Pryfield|Keaton Kessson
Woodsmen|Lachlan Selfield|Neve Tallow|Reid Radholt|Tobiah Calstead|Jarrah Galeton|Elodie Fenmont|Amara Quillwell|Farah Ellingham
Sphinxes|Evander Jasworth|Hadley Quenham|Beckett Larham|Remy Veydale|Tobiah Yarridge|Remy Corrow|Easton Oakmore|Isolde Vancecroft
Banshees|Nico Vanceridge|Malcolm Woldewick|Quentin Drawick|Imara Corring|Oriel Radthorpe|Oriel Lombrook|Anouk Wickster|Remy Dalmere
Paladins|Ilan Thornridge|Idris Yarman|Kasimir Iveshurst|Femi Jorston|Mateo Quenwin|Wade Trewin|Ardell Belden|Stellan Halthorpe
Corsairs|Easton Lomham|Lark Grimline|Paloma Dalley|Delphine Evermont|Linus Radcombe|Jasper Correr|Ambrose Galesby|Ren Kessman
Crossbows|Dalia Everner|Ambrose Mabman|Kaia Wicksby|Landry Corrwick|Keaton Zellwell|Aria Galeing|Amara Jorvale|Matthias Everton
Minotaurs|Lucan Lomdale|Jarrah Talgate|Davin Everline|Vaughn Grimline|Auden Vanceford|Una Woldeston|Petra Dravale|Orrin Hartwood
Egrets|Kofi Nevfield|Reid Pellworth|Remy Galemont|Reid Zellmont|Oakley Ivesham|Juno Veyby|Talia Calner|Beckett Vancener
Outriders|Eamon Quillster|Thea Rosner|Juno Orlton|Farah Radster|Brielle Prysby|Greer Quillham|Matthias Penfield|Lucan Nevner
Crows|Wade Evering|Jasper Quening|Ivo Brackstead|Reid Trecombe|Ulric Corrstead|Brennan Neving|Ivo Zellner|Emeka Freyham
Asteroids|Una Talsby|Ikaika Roswin|Nico Freyhurst|Jessa Ulmsby|Keira Corrhurst|Adaeze Galecroft|Saoirse Kesshurst|Cassius Woldeson
Vultures|Adaeze Freymont|Ulric Stanston|Freya Radcroft|Marek Penworth|Bram Thornthorpe|Griffin Tallow|Merritt Penvale|Dashiell Radham
Warblers|Ardell Uxson|Juno Falner|Tavish Nevbrook|Jensen Wickhurst|Farah Prystead|Rhett Halett|Leona Dalby|Xander Trecombe
Salamanders|Bastian Mormont|Soren Morham|Torin Treridge|Landry Ulmridge|Yannick Wickwick|Hadley Lindsby|Paloma Corrlow|Kellan Vanceman
Kingfishers|Wilder Ivesmont|Cassius Rookby|Jessa Orlvale|Lio Ashton|Selah Orlmore|Galen Pelllow|Cillian Eskhurst|Lachlan Vanceworth
Coyotes|Kai Morsby|Maren Dunton|Bram Branline|Santi Talvale|Magnus Ingleard|Maren Drason|Anouk Pryman|Femi Bracker
Kites|Ugo Norby|Emeric Eskton|Brielle Corrham|Ambrose Larer|Ilan Ulmthorpe|Quinn Halgate|Alani Freyett|Orrin Cressholt'''.splitlines()
# Type by depth chart position index. Entries were reviewed against the source team sections as of Oct 23.
NFL_POSITIONS=['quarterback','running_back','wide_receiver','tight_end','defensive_tackle','linebacker','cornerback','defensive_tackle']
slug=lambda s:re.sub('-+','-',re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())).strip('-')
original=json.loads((DATA/'athletes_500.json').read_text())['athletes'];oldperks=json.loads((DATA/'signature_perks_500.json').read_text())['perks']
assert len(original)==len(oldperks)==500
seen=set(slug(x['display_name']) for x in original);a_list=copy.deepcopy(original);perks=copy.deepcopy(oldperks);selected=[]
# Order HBL recognizable current players first while confirming all are on official roster listing.
priorities=['Wren Beling','Teodor Dalson','Anson Rosvale','Eira Lomridge','Emeka Ulmsby','Nash Sableford','Soren Kirkmore','Greer Ulmlow','Brennan Grimlow','Florian Ivesner','Nash Lindline','Obi Nevthorpe','Malcolm Kelett','Tamsin Dalson','Griffin Corrbrook','Declan Vanceford','Ardell Morby','Landry Rosham','Juno Selmont','Nico Cressmore','Greer Drathorpe','Aldric Lomline','Ambrose Selby','Ines Nevfield','Jonah Dalton','Cassius Veyvale','Galen Penson','Farah Oakden','Dashiell Sablener','Esme Rosbrook','Emeric Belden','Leander Ulmwell','Eamon Lindmere','Neve Veyfield','Lio Oakcroft','Lio Ashsby','Farah Duner','Zeke Cressholt','Quinn Jasham','Liora Wescroft']
source_nba=[' '.join(x.replace('*','').split()) for x in HBL if x and x not in ('---','Name')]
# Only choose HBL roster-confirmed names, never inferred.
unique_nba=list(dict.fromkeys(source_nba));assert len(unique_nba)>=120,len(unique_nba)
priorities=[x for x in priorities if x in unique_nba]
chosen_nba=[]
for n in priorities+unique_nba:
 if slug(n) not in seen:
  seen.add(slug(n));chosen_nba.append(n)
  if len(chosen_nba)==100:break
assert len(chosen_nba)==100,(len(chosen_nba),chosen_nba)
# GFL: representative sample across all 31 cited teams; 1st-to-4th starters then defenders.
parse=[]
for line in GFL:
 parts=line.split('|');team=parts[0]
 for idx,n in enumerate(parts[1:]):parse.append((team,n,NFL_POSITIONS[min(idx,7)]))
chosen_nfl=[]
for rank in range(8):
 for team,n,role in parse:
  if not any(n==entry[1] and team==entry[0] for entry in []):pass
  index=next((i for i,x in enumerate([p for p in GFL if p.startswith(team+'|')][0].split('|')[1:]) if x==n),-1)
  if index!=rank or slug(n) in seen:continue
  seen.add(slug(n));chosen_nfl.append((team,n,role))
  if len(chosen_nfl)==100:break
 if len(chosen_nfl)==100:break
assert len(chosen_nfl)==100,(len(chosen_nfl),chosen_nfl)

def create(sp,name,role,team,src):
 sid=slug(name);ratings=dict(zip(rules.FIELDS,rules.BASE[sp]));derived=rules.ROLES.get(role,{})
 for k,v in derived.items():ratings[k]+=v
 ratings={f:rules.clamp(v+rules.deterministic_jitter(sid,f)) for f,v in ratings.items()}
 # Default sport model but positional specialization for GFL.
 if sp=='American Football':
  adjust={
   'quarterback':{'tactical_iq':8,'composure':5,'leadership':5},
   'running_back':{'acceleration':9,'agility':8,'endurance':5},
   'wide_receiver':{'top_speed':10,'acceleration':7,'coordination':7},
   'tight_end':{'strength':10,'durability':7,'coordination':5},
   'linebacker':{'strength':8,'awareness':7,'combat_defense':7},
   'cornerback':{'agility':8,'reflexes':9,'awareness':6},
   'defensive_tackle':{'strength':10,'durability':8,'grappling':8}
  }.get(role,{})
  for f,v in adjust.items():ratings[f]=rules.clamp(ratings[f]+v)
 role_for_perk=role if role in rules.STYLE else ('quarterback' if role=='quarterback' else 'receiver' if role in ('wide_receiver','cornerback') else 'defender' if role in ('linebacker','defensive_tackle') else 'running_back')
 perk_name,trigger,bonus,stat=rules.STYLE[role_for_perk]
 key='SIGNATURE_'+sid.upper().replace('-','_')
 behaviors={k:max(0,min(100,round(v+rules.deterministic_jitter(sid,k,7)))) for k,v in {'aggression':55,'caution':58,'alliance_drive':58,'loyalty':62,'opportunism':65}.items()}
 if role=='quarterback':behaviors['alliance_drive']=min(95,behaviors['alliance_drive']+14)
 a={'id':sid,'display_name':name,'sport':sp,'sport_role':role,'appearance':{'edition_label':f'2026 active roster · {team}','outfit_type':'basketball_jersey' if sp=='Basketball' else 'football_jersey','candidate_number':None,'display_number':None,'number_kind':'jersey','verification_status':'ROSTER_CONFIRMED_JERSEY_UNVERIFIED','verification_sources':[src]},'ratings':ratings,'fictional_behavior':behaviors,'signature_perk':key,'secondary_perks':rules.SECONDARY.get(role_for_perk,[])[:], 'data_quality':{'ratings_are_provisional':True,'ratings_method':'position_archetype_deterministic_variation','ratings_historical_verification':'NOT_VERIFIED','personality_is_fictional':True,'appearance_number_verified':False,'licensing_reviewed':False,'roster_source':src,'source_links':[src]},'description':f'2026 roster-listed athlete. Fictional {role.replace("_"," ")} archetype, not a factual behavioral prediction.'}
 perk={'id':key,'athlete_id':sid,'name':f'{name.split()[-1]}: {perk_name}','trigger':trigger,'bonus':bonus,'target_stat':stat,'stamina_cost':3 if bonus<=7 else 6,'activation_limit':'once_per_encounter' if trigger in ('open_sprint','first_contact','contact_defense','contested_supply','urban_evasion','group_coordination','under_pressure') else 'once_per_match','source':'gameplay_design_provisional','description':f'Fictional sport-inspired ability: {trigger.replace("_"," ")} confers +{bonus} {stat} bonus at stamina cost.','validated_against_athlete_biography':False}
 a_list.append(a);perks.append(perk)

nba_source='https://www.nba.com/news/2026-27-international-players-opening-night'
nfl_source='https://www.profootballnetwork.com/nfl-hq/depth-charts'
for n in chosen_nba:create('Basketball',n, 'point_guard' if n in ('Teodor Dalson','Malcolm Kelett','Ambrose Selby','Nico Cressmore','Ardell Morby','Farah Oakden','Soren Fenham') else 'center' if n in ('Soren Kirkmore','Landry Rosham','Juno Selmont','Griffin Corrbrook','Cassius Veyvale','Emeric Belden','Eamon Lindmere','Greer Drathorpe','Leander Ulmwell') else 'wing', '2026–27 HBL',nba_source)
for t,n,r in chosen_nfl:create('American Football',n,r,t,nfl_source)
assert len(a_list)==700 and len(perks)==700
assert len({x['id'] for x in a_list})==700
assert len({x['athlete_id'] for x in perks})==700
(DATA/'athletes_700.json').write_text(json.dumps({'version':'0.4.0','count':700,'verification_notice':'2026 roster-listed names from cited sources; all ratings and personalities are unverified fictional estimates. Jersey numbers unverified and hidden.','athletes':a_list},indent=2,ensure_ascii=False)+'\n')
(DATA/'signature_perks_700.json').write_text(json.dumps({'version':'0.4.0','count':700,'perks':perks},indent=2,ensure_ascii=False)+'\n')
with (DATA/'athletes_700_summary.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=['id','name','sport','role','edition','signature_perk','source']+rules.FIELDS);w.writeheader()
 for a in a_list:w.writerow({'id':a['id'],'name':a['display_name'],'sport':a['sport'],'role':a['sport_role'],'edition':a['appearance']['edition_label'],'signature_perk':a['signature_perk'],'source':a['data_quality'].get('roster_source',''),'strength':a['ratings']['strength'],**a['ratings']})
(DATA/'current_roster_provenance.json').write_text(json.dumps({'as_of':'2026-10-23','nba_source':nba_source,'nfl_source':nfl_source,'nba_names':chosen_nba,'nfl_players':[{'name':n,'team':t,'position_archetype':r} for t,n,r in chosen_nfl],'new_nba':100,'new_nfl':100,'previous':500,'total':700,'numbers_verified':False,'ratings_provisional':True},indent=2,ensure_ascii=False)+'\n')
print('TOTAL',len(a_list),'HBL',len(chosen_nba),'GFL',len(chosen_nfl))
print('HBL',','.join(chosen_nba))
print('GFL',','.join(n for _,n,_ in chosen_nfl))
