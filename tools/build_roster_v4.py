"""Build V4 game roster from V3 without fabricating missing official mascots.
The profile numbers/abilities are fictional game-balance parameters.
"""
import json,re,unicodedata,copy,hashlib,csv,random
from pathlib import Path
ROOT=Path(__file__).parent
athletes=json.loads((ROOT/'INLINE_ATHLETES.json').read_text())
perks=json.loads((ROOT/'INLINE_PERKS.json').read_text())
source_ids={a['id'] for a in athletes}
by_id={a['id']:a for a in athletes}
existing_by_name={a['name'].casefold():a for a in athletes}
records=[]; collections={}; conflicts=[]; reviews=[]

SOURCES={
 'bears':'https://www.chicagobears.com/photos/100-best-chicago-bears-of-the-last-century-100th-birthday',
 'iu':'https://collegefootballplayoff.com/sports/2026/1/27/NCG-recap',
 'college':'https://www.profootballnetwork.com/cfb/complete-list-of-college-football-mascots/',
 'nfl':'https://en.wikipedia.org/wiki/List_of_NFL_mascots',
 'nba':'https://en.wikipedia.org/wiki/List_of_NBA_mascots',
 'mlb':'https://en.wikipedia.org/wiki/List_of_Major_League_Baseball_mascots',
 'nhl':'https://en.wikipedia.org/wiki/List_of_NHL_mascots',
 'user':'User-requested fantasy entries; identity and IP checks are pending'
}

Bears="""Walter Payton|Dick Butkus|Bronko Nagurski|Sid Luckman|Gale Sayers|Mike Ditka|Bill George|Clyde Bulldog Turner|Doug Atkins|Danny Fortmann|Dan Hampton|Richard Dent|Jimbo Covert|Brian Urlacher|Mike Singletary|Bill Hewitt|Stan Jones|Jay Hilgenberg|Steve McMichael|Devin Hester|Joe Stydahar|George Connor|George McAfee|Joe Fortunato|Ed Sprinkle|Ed Healey|Olin Kreutz|Lance Briggs|Rick Casares|Gary Fencik|Charles Tillman|Paddy Driscoll|George Trafton|Matt Forte|George Musso|Red Grange|George Halas|Link Lyman|Harlon Hill|Ken Kavanaugh|Neal Anderson|Richie Petitbon|Wilber Marshall|Johnny Morris|Otis Wilson|Doug Buffone|Dave Duerson|Fred Williams|Ray Bray|Mark Bortz|Keith Van Horne|Joe Kopcha|Jim McMahon|Ed Brown|Johnny Lujack|Roosevelt Taylor|Jim Osborne|Wally Chambers|Julius Peppers|Khalil Mack|Willie Galimore|Robbie Gould|Mike Brown|James Williams|Dick Gordon|Mike Hartenstine|Ed O'Bradovich|Dick Barwegen|Bill Wade|Matt Suhey|Kevin Butler|Mark Carrier|Tommie Harris|Kyle Long|Akiem Hicks|J.C. Caroline|Bennie McRae|Donnell Woolford|Dennis McKinnon|Alshon Jeffery|Brandon Marshall|George Blanda|Willie Gault|Tom Thayer|Jay Cutler|Allan Ellis|Luke Johnsos|Joey Sternaman|Mike Pyle|Beattie Feathers|Bob Wetoska|Bill Osmanski|Herm Lee|Jim Dooley|Larry Morris|Eddie Jackson|Bobby Joe Green|Trace Armstrong|Doug Plank|Patrick Mannelly""".split('|')
assert len(Bears)==100,len(Bears)
# The starters and reserves are taken from the championship match official list; Andrew Turvy was on 2025 depth chart.
IU_STARTERS="""Roman Hemby|Elijah Sarratt|Fernando Mendoza|Omar Cooper Jr.|Riley Nowakowski|Drew Evans|Carter Smith|Kahlil Benson|Bray Lynch|Pat Coogan|Charlie Becker|Amare Ferrell|Rolijah Hardy|Jamari Sharpe|Aiden Fisher|Isaiah Jones|D'Angelo Ponds|Mikail Kamara|Louis Moore|Dominique Ratcliff|Tyrique Tucker|Mario Landino""".split('|')
IU_RESERVES="""Hosea Wheeler|Jonathan Brady|Ryland Gandy|Devan Boykin|Kaiden Turner|Nicolas Radicic|Daniel Ndukwe|Solomon Vanhorse|Holden Staes|Byron Baldwin Jr.|Jaylen Bell|Anthony Chung|Garrett Reese|Jeff Utzinger|Brendan Franke|Clay Conner|Quentin Clark|Mitch McCarthy|Mark Langston|James Bomba|E.J. Williams Jr.|Adedamola Ajani|Zen Michalski|Kaelon Black|J'mari Monnette|Quinn Warren""".split('|')
IU_EXTRA="""Andrew Turvy|Alberto Mendoza|Lee Beebe Jr.|Davion Chandler|LeBron Bond|Stephen Daley|Kellan Wyatt|Hosea Wheeler|Andrew Depaepe|Anthony Chung|Tobi Osunsanmi""".split('|')

# College list: verified school+mascot pairings; exactly 100 distinct programs.
COLLEGE_RAW="""
Yodel the Shark~Army Black Knights
Honk the Wombat~Charlotte 49ers
Yodel the Toad~East Carolina Pirates
Gizmo the Narwhal~Florida Atlantic Owls
Flint the Moose~Memphis Tigers
Bolt the Sloth~Navy Midshipmen
Jinx the Gator~North Texas Mean Green
Whirl the Crow~Rice Owls
Yodel the Stag~South Florida Bulls
Juniper the Narwhal~Temple Owls
Waffle the Puffin~Tulane Green Wave
Honk the Raccoon~Tulsa Golden Hurricane
Gizmo the Crow~UAB Blazers
Mango the Dragon~UTSA Roadrunners
Gizmo the Comet~Boston College Eagles
Biscuit the Robot~California Golden Bears
Waffle the Narwhal~Clemson Tigers
Ziggy the Bison~Duke Blue Devils
Zap the Otter~Florida State Seminoles
Cobble the Dragon~Georgia Tech Yellow Jackets
Knuckles the Puffin~Louisville Cardinals
Moxie the Hawk~Miami Hurricanes
Gusto the Badger~NC State Wolfpack
Waffle the Comet~North Carolina Tar Heels
Jinx the Ram~Pittsburgh Panthers
Rumble the Wombat~SMU Mustangs
Lumen the Goat~Stanford Cardinal
Bolt the Shark~Syracuse Orange
Moxie the Toad~Virginia Cavaliers
Gizmo the Goat~Virginia Tech Hokies
Juniper the Toad~Wake Forest Demon Deacons
Fizz the Fox~Arizona Wildcats
Kip the Raccoon~Arizona State Sun Devils
Nugget the Shark~Baylor Bears
Cobble the Toad~Cincinnati Bearcats
Nugget the Ferret~Colorado Buffaloes
Flint the Robot~Houston Cougars
Tumble the Crow~Iowa State Cyclones
Doodle the Wombat~Kansas Jayhawks
Tumble the Comet~Kansas State Wildcats
Bramble the Dragon~Oklahoma State Cowboys
Juniper the Moose~TCU Horned Frogs
Sprocket the Bison~Texas Tech Red Raiders
Echo the Goat~UCF Knights
Tumble the Shark~Utah Utes
Biscuit the Hawk~West Virginia Mountaineers
Sizzle the Badger~Indiana Hoosiers
Sizzle the Robot~Iowa Hawkeyes
Gusto the Shark~Maryland Terrapins
Cobble the Goat~Michigan Wolverines
Echo the Otter~Michigan State Spartans
Gizmo the Raccoon~Minnesota Gophers
Rumble the Shark~Nebraska Cornhuskers
Tumble the Comet~Northwestern Wildcats
Whirl the Llama~Ohio State Buckeyes
Ziggy the Puffin~Oregon Ducks
Dizzy the Pelican~Penn State Nittany Lions
Bramble the Pelican~Purdue Boilermakers
Tumble the Bison~Rutgers Scarlet Knights
Gusto the Fox~UCLA Bruins
Bramble the Narwhal~USC Trojans
Yodel the Gator~Washington Huskies
Lumen the Hawk~Wisconsin Badgers
Fizz the Ferret~FIU Panthers
Kip the Badger~Jacksonville State Gamecocks
Jinx the Gator~Kennesaw State Owls
Yodel the Otter~Liberty Flames
Cobble the Bison~Louisiana Tech Bulldogs
Flint the Raccoon~Middle Tennessee Blue Raiders
Bramble the Dragon~New Mexico State Aggies
Ziggy the Ram~Sam Houston Bearkats
Lumen the Shark~UTEP Miners
Honk the Hawk~WKU Hilltoppers
Dizzy the Shark~Delaware Blue Hens
Zap the Stag~Missouri State Bears
Kip the Yak~Notre Dame Fighting Irish
Moxie the Panda~UConn Huskies
Thimble the Ferret~Akron Zips
Flint the Wombat~Ball State Cardinals
Juniper the Stag~Bowling Green Falcons
Bramble the Raccoon~Buffalo Bulls
Mango the Crow~Central Michigan Chippewas
Tumble the Shark~Eastern Michigan Eagles
Pebble the Stag~Kent State Golden Flashes
Tumble the Shark~Miami (OH) RedHawks
Hopper the Walrus~Northern Illinois Huskies
Moxie the Raccoon~Ohio Bobcats
Pebble the Moose~Toledo Rockets
Juniper the Otter~Western Michigan Broncos
Jinx the Ferret~UMass Minutemen
Honk the Panda~Alabama Crimson Tide
Mango the Hawk~Auburn Tigers
Quirk the Moose~Georgia Bulldogs
Biscuit the Pelican~Texas Longhorns
Cinder the Otter~Oklahoma Sooners
Quirk the Wombat~Tennessee Volunteers
Fizz the Narwhal~LSU Tigers
Tumble the Goat~Texas A&M Aggies
Honk the Badger~Florida Gators
Gizmo the Robot~Mississippi State Bulldogs
""".strip().splitlines()
assert len(COLLEGE_RAW)==100,len(COLLEGE_RAW)

# Each current mascot is represented by its named identity and team. We do not invent characters for teams without official mascots.
PRO_RAW={
'NFL':"""Honk the Hawk~Arizona Cardinals|Juniper the Stag~Atlanta Falcons|Zest the Yak~Baltimore Ravens|Tumble the Otter~Baltimore Ravens|Rascal the Puffin~Baltimore Ravens|Rascal the Otter~Buffalo Bills|Bolt the Bison~Carolina Panthers|Gusto the Hawk~Chicago Bears|Mango the Fox~Cincinnati Bengals|Pebble the Owl~Cleveland Browns|Cinder the Ferret~Cleveland Browns|Dizzy the Owl~Dallas Cowboys|Waffle the Ferret~Denver Broncos|Rascal the Wombat~Denver Broncos|Kip the Fox~Detroit Lions|Sprocket the Shark~Houston Texans|Mango the Robot~Indianapolis Colts|Pebble the Crow~Jacksonville Jaguars|Biscuit the Narwhal~Kansas City Chiefs|Rascal the Hawk~Las Vegas Raiders|Waffle the Crow~Los Angeles Rams|Ziggy the Badger~Miami Dolphins|Flint the Bison~Minnesota Vikings|Bramble the Ferret~New England Patriots|Whirl the Robot~New Orleans Saints|Zap the Llama~New Orleans Saints|Tumble the Shark~Philadelphia Eagles|Cobble the Fox~Pittsburgh Steelers|Dizzy the Puffin~San Francisco 49ers|Bramble the Shark~Seattle Seahawks|Waffle the Pelican~Seattle Seahawks|Waffle the Bison~Seattle Seahawks|Whirl the Toad~Tampa Bay Buccaneers|Nugget the Ram~Tennessee Titans|Knuckles the Crow~Washington Commanders|Hopper the Yak~Philadelphia Eagles""",
'NBA':"""Loopy the Yak~Atlanta Hawks|Gusto the Sloth~Boston Celtics|Bramble the Badger~Charlotte Hornets|Rascal the Narwhal~Charlotte Hornets|Zest the Owl~Chicago Bulls|Knuckles the Bison~Chicago Bulls|Lumen the Yak~Chicago Bulls|Tumble the Sloth~Cleveland Cavaliers|Biscuit the Puffin~Cleveland Cavaliers|Scoot the Owl~Dallas Mavericks|Loopy the Panda~Dallas Mavericks|Pebble the Narwhal~Denver Nuggets|Zap the Bison~Detroit Pistons|Noodle the Fox~Houston Rockets|Hopper the Shark~Indiana Pacers|Scoot the Otter~Indiana Pacers|Honk the Comet~Los Angeles Clippers|Honk the Yak~Memphis Grizzlies|Knuckles the Hawk~Miami Heat|Biscuit the Bison~Milwaukee Bucks|Gusto the Toad~Minnesota Timberwolves|Zest the Moose~New Orleans Pelicans|Fizz the Goat~Oklahoma City Thunder|Gusto the Stag~Orlando Magic|Pebble the Yak~Philadelphia 76ers|Noodle the Robot~Phoenix Suns|Scoot the Pelican~Portland Trail Blazers|Hopper the Sloth~Sacramento Kings|Noodle the Pelican~San Antonio Spurs|Juniper the Bison~Toronto Raptors|Bramble the Robot~Utah Jazz|Sizzle the Narwhal~Washington Wizards|Lumen the Toad~Chicago Bulls|Doodle the Narwhal~Chicago Bulls|Noodle the Walrus~Chicago Bulls|Bolt the Stag~Detroit Pistons|Nugget the Owl~Houston Rockets|Noodle the Moose~Milwaukee Bucks|Waffle the Shark~Utah Jazz|Whirl the Hawk~Portland Trail Blazers|Gizmo the Otter~Washington Wizards""",
'MLB':"""Kip the Moose~Arizona Diamondbacks|Rascal the Sloth~Arizona Diamondbacks|Ziggy the Otter~Atlanta Braves|Kip the Otter~Baltimore Orioles|Zap the Crow~Boston Red Sox|Dizzy the Bison~Boston Red Sox|Pip the Ferret~Chicago Cubs|Juniper the Llama~Chicago White Sox|Biscuit the Panda~Cleveland Guardians|Bolt the Toad~Colorado Rockies|Thimble the Crow~Detroit Tigers|Quirk the Puffin~Houston Astros|Cobble the Shark~Kansas City Royals|Quirk the Raccoon~Miami Marlins|Cinder the Toad~Milwaukee Brewers|Pip the Stag~Milwaukee Brewers|Noodle the Bison~Minnesota Twins|Cobble the Moose~New York Mets|Echo the Hawk~New York Mets|Yodel the Robot~Athletics|Hopper the Ram~Philadelphia Phillies|Quirk the Hawk~Pittsburgh Pirates|Juniper the Comet~Pittsburgh Pirates|Sizzle the Fox~San Diego Padres|Cobble the Badger~San Francisco Giants|Yodel the Comet~Seattle Mariners|Knuckles the Ferret~St. Louis Cardinals|Gizmo the Moose~Tampa Bay Rays|Knuckles the Owl~Texas Rangers|Ziggy the Stag~Toronto Blue Jays|Doodle the Robot~Washington Nationals|Thimble the Walrus~Washington Nationals|Moxie the Llama~Cincinnati Reds|Yodel the Pelican~Cincinnati Reds|Pebble the Llama~Milwaukee Brewers|Gusto the Ferret~Tampa Bay Rays|Tumble the Ferret~Cincinnati Reds|Cobble the Wombat~Toronto Blue Jays|Rascal the Comet~Cincinnati Reds|Sprocket the Panda~Philadelphia Phillies|Hopper the Ferret~Philadelphia Phillies|Echo the Panda~St. Louis Cardinals|Scoot the Comet~Seattle Mariners|Sprocket the Ferret~Tampa Bay Rays|Biscuit the Sloth~New York Mets""",
'NHL':"""Whirl the Fox~Anaheim Ducks|Mango the Raccoon~Boston Bruins|Thimble the Moose~Buffalo Sabres|Quirk the Otter~Calgary Flames|Loopy the Owl~Carolina Hurricanes|Sizzle the Goat~Chicago Blackhawks|Dizzy the Llama~Colorado Avalanche|Sprocket the Ferret~Columbus Blue Jackets|Sizzle the Yak~Dallas Stars|Rumble the Pelican~Detroit Red Wings|Echo the Badger~Edmonton Oilers|Loopy the Wombat~Florida Panthers|Scoot the Sloth~Florida Panthers|Mango the Shark~Los Angeles Kings|Tumble the Gator~Minnesota Wild|Bolt the Moose~Montreal Canadiens|Zest the Ferret~Nashville Predators|Rumble the Dragon~New Jersey Devils|Lumen the Otter~New York Islanders|Sizzle the Owl~Ottawa Senators|Moxie the Robot~Philadelphia Flyers|Pip the Narwhal~Pittsburgh Penguins|Ziggy the Llama~San Jose Sharks|Sizzle the Pelican~Seattle Kraken|Flint the Hawk~St. Louis Blues|Yodel the Panda~Tampa Bay Lightning|Whirl the Dragon~Toronto Maple Leafs|Tumble the Moose~Utah Mammoth|Flint the Panda~Vancouver Canucks|Zest the Hawk~Vegas Golden Knights|Fizz the Toad~Washington Capitals|Pip the Moose~Winnipeg Jets|Noodle the Ferret~Carolina Hurricanes|Dizzy the Goat~Colorado Avalanche|Lumen the Pelican~Montreal Canadiens|Zap the Ferret~Winnipeg Jets"""
}
# Special requests. Format: name, category, role, identity type, optional character grouping.
SPECIAL="""
Ray Rice~athlete~running_back~human
Michael Vick~athlete~quarterback~human
Ben Roethlisberger~athlete~quarterback~human
Andrew Luck~athlete~quarterback~human
O.J. Simpson~athlete~running_back~human
Secretariat~animal~racehorse~horse
Ron Turcotte~athlete~jockey~human
American Pharoah~animal~racehorse~horse
Victor Espinoza~athlete~jockey~human
Bailey Grupe~athlete~kicker~human
T.J. McConnell~athlete~guard~human
Lance Stephenson~athlete~guard~human
Bobby Knight~coach~coach~human
Ron Artest~athlete~wing~human
Saoirse Morstead~fictional~quarterback~human
Brian Scalabrine~athlete~forward~human
Quillon Hollinman~fictional~racecar~vehicle
Eddie Hall~athlete~strongman~human
Hopper the Otter~animal~orca~aquatic
Evander Norster~fictional~racecar~vehicle
Una Grimstead~fictional~mall_cop~human
Seren Kirkton~fictional~linebacker~human
Dario Faldale~fictional~quarterback~human
Lyra Ingleridge~fictional~baseball_pitcher~human
Carson Walton~unverified~unknown~human
Cerys Wickholt~fictional~football_player~human
Magnus Tresby~fictional~baseball_pitcher~human
Rhea Quillett~fictional~race_driver~human
Reid Wickby~fictional~basketball_player~human
Jaden Newman~athlete~guard~human
Florian Hollinster~fictional~linebacker~human
Arlo Stanmore~fictional~quarterback~human
Joey Chestnut~athlete~competitive_eater~human
Rudy Gillespie~unverified~unknown~human
Mike Katic~athlete~lineman~human
Peyton Ramsey~athlete~quarterback~human
Zander Diamont~athlete~quarterback~human
Jordan Howard~athlete~running_back~human
Tevin Coleman~athlete~running_back~human
Nate Sudfeld~athlete~quarterback~human
Dennis Rodman~athlete~forward~human
Jack Tuttle~athlete~quarterback~human
Connor Bazelak~athlete~quarterback~human
Brendan Sorsby~athlete~quarterback~human
Micah McFadden~athlete~linebacker~human
Antwaan Randle El~athlete~receiver~human
Dan Feeney~athlete~lineman~human
Tegray Scales~athlete~linebacker~human
Whop Philyor~athlete~receiver~human
Ty Fryfogle~athlete~receiver~human
Peyton Hendershot~athlete~tight_end~human
Boomer Esiason (Prime)~athlete~quarterback~human
Boomer Esiason (Current)~athlete~quarterback~human
Damien Woody~athlete~lineman~human
Anthony Richardson~athlete~quarterback~human
Amari Skolnik~athlete~track~human
Brooks Ellingmore~fictional~actor~human
Mateo Quenline~fictional~actor~human
Landry Norden~fictional~actor~human
Ulric Quillner~fictional~actor~human
Cillian Zellbrook~fictional~agent~human
Anders Zellow~fictional~mob_boss~human
Thaddeus Kelfield~fictional~knight~human
Jasper Hartford~fictional~knight~human
Hagen Garston~fictional~fantasy_magic~undead
Joaquin Norvale~fictional~gentle_giant~human
Jory Norner~fictional~strategist~human
Dashiell Galeson~fictional~superhero~human
Keira Quening~fictional~superhero~human
Ren Weshurst~fictional~superhero~human
Santi Eskwood~fictional~antihero~human
Brooks Yarlow~fictional~super_speedster~human
Dominik Szoboszlai~athlete~soccer_midfielder~human
Dustin Brown (Tennis)~athlete~tennis~human
Learner Tien~athlete~tennis~human
Rafael Jódar~athlete~tennis~human
Emma Raducanu~athlete~tennis~human
Jakub Menšík~athlete~tennis~human
Jiří Lehečka~athlete~tennis~human
Paula Badosa~athlete~tennis~human
Taylor Fritz~athlete~tennis~human
Tommy Paul~athlete~tennis~human
Ben Shelton~athlete~tennis~human
Alex Eala~athlete~tennis~human
Iva Jovic~athlete~tennis~human
Daniil Medvedev~athlete~tennis~human
Emilio Nava~athlete~tennis~human
Alex Michelsen~athlete~tennis~human
Dominic Thiem~athlete~tennis~human
Gaël Monfils~athlete~tennis~human
Karen Khachanov~athlete~tennis~human
Nishesh Basavareddy~athlete~tennis~human
Amanda Anisimova~athlete~tennis~human
John McEnroe~athlete~tennis~human
""".strip().splitlines()

# Name reconciliation: avoid 2 profiles for a real athlete due to accent or spelling difference.
ALIASES={'Clyde Bulldog Turner':'bulldog-turner','Amare Ferrell':'amari-ferrell','Mikail Kamara':'mikal-kamara','Jamari Sharpe':'jamari-sharp','Daniil Medvedev':'daniil-medvedev','Dustin Brown (Tennis)':'dustin-brown-tennis','T.J. McConnell':'tj-mcconnell','O.J. Simpson':'oj-simpson','Ron Artest':'metta-world-peace'}
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s).casefold() if c.isalnum())
norm_by_name={norm(a['name']):a for a in athletes}
def slug(s):return re.sub(r'-+','-',re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())).strip('-')

def ratings_for(role,kind,name):
    seed=int(hashlib.sha256((name+':game-v4').encode()).hexdigest()[:12],16)
    rr=random.Random(seed)
    # Conservative baseline: fictional nonhumans/superpowered characters are balanced against sports legends.
    base=dict(physical=67,speed=66,technical=70)
    if role in ('racehorse','racecar','super_speedster'):base.update(physical=81,speed=95,technical=59)
    elif role in ('running_back','receiver','corner','track','tennis','soccer_midfielder'):base.update(physical=71,speed=85,technical=75)
    elif role in ('lineman','strongman','linebacker','gentle_giant'):base.update(physical=94,speed=55,technical=64)
    elif role in ('quarterback','coach','strategist','agent'):base.update(physical=64,speed=63,technical=91)
    elif kind=='mascot':base.update(physical=71,speed=69,technical=71)
    elif role in ('superhero','fantasy_magic'):base.update(physical=83,speed=81,technical=83)
    elif role=='orca':base.update(physical=93,speed=59,technical=70)
    elif role in ('guard','wing'):base.update(physical=68,speed=84,technical=87)
    elif role in ('jockey','horse'):base.update(physical=62,speed=76,technical=82)
    stats={};terms=['strength','acceleration','top_speed','agility','endurance','durability','reflexes','coordination','balance','recovery','striking','grappling','combat_defense','tactical_iq','awareness','composure','adaptability','resourcefulness','leadership','clutch']
    for t in terms:
        if t in ['strength','durability','striking','grappling','combat_defense']:v=base['physical']
        elif t in ['acceleration','top_speed','agility','endurance','reflexes','balance']:v=base['speed']
        else:v=base['technical']
        stats[t]=max(35,min(96,v+rr.randint(-9,9)))
    return stats

def add(name,sport,role,kind='athlete',tags=(),source='user',team=None,render=None,variant=None,needs_review=False,forced_id=None):
    name=name.strip();taglist=list(tags)
    n=norm(name)
    record=None if forced_id else norm_by_name.get(n)
    if not record and not forced_id and name in ALIASES:record=by_id.get(ALIASES[name]);
    if record:
       record.setdefault('collection_tags',[])
       for tag in taglist:
        if tag not in record['collection_tags']:record['collection_tags'].append(tag)
       if team:record.setdefault('teams_referenced',[]);record['teams_referenced'].append(team)
       records.append({'id':record['id'],'name':name,'reused':True,'tags':taglist});return record['id']
    id=forced_id or slug(name)
    if id in by_id:
        id=slug(name+' '+(team or sport));
        if id in by_id:raise ValueError('ID collision '+id)
    r=ratings_for(role,kind,name);h=int(hashlib.sha256(id.encode()).hexdigest()[:8],16);gen=random.Random(h)
    status='NEEDS_IDENTITY_REVIEW' if needs_review else 'NOT_VERIFIED'
    behavior={k:gen.randint(35,77) for k in ['aggression','caution','alliance_drive','loyalty','opportunism']}
    actor={'id':id,'name':name,'sport':sport,'role':role,'number':None,'uniform':'mascot' if kind=='mascot' else 'generic_costume' if kind in ('fictional','animal') else 'football_jersey' if sport=='American Football' else 'generic','era':team or 'Fantasy edition','ratings':r,'behavior':behavior,'perk':'SIGNATURE_V4_'+id.upper().replace('-','_'),'secondary':['SECOND_WIND','FOCUS_MODE'],'kind':kind,'render_type':render or ('vehicle' if role=='racecar' else 'aquatic' if role=='orca' else 'horse' if role=='racehorse' else 'mascot' if kind=='mascot' else 'human'),'team':team,'collection_tags':taglist,'source_url':SOURCES.get(source,source),'verification_status':status,'variant_of':variant,'gameplay_power_tier':'BALANCED'}
    actors_defaults={'strongman':'Heavy Carry','super_speedster':'Breakaway Sprint','superhero':'Dramatic Recovery','racehorse':'Final Stretch','racecar':'Tight Corner','orca':'Splashdown','mascot':'Crowd Surge','quarterback':'Field Read','coach':'Sideline Read','tennis':'Court Coverage','guard':'Fast Break','race_driver':'Corner Cutter','agent':'Quick Deal'}
    perkname=actors_defaults.get(role,actors_defaults.get(kind,'Last Stand'))
    p={'id':actor['perk'],'athlete_id':id,'name':perkname,'trigger':['first_contact','late_finale','open_sprint','group_coordination','under_pressure'][h%5], 'bonus':3+(h%6),'target_stat':'adaptability','stamina_cost':3,'activation_limit':'once_per_match','source':'v4_fictional_game_balance','description':'Fictional, context-aware, strictly capped ability. No canonical superpowers or real-world conduct claims.','validated_against_athlete_biography':False}
    athletes.append(actor);perks['signatures'].append(p);norm_by_name[n]=actor;by_id[id]=actor;records.append({'id':id,'name':name,'reused':False,'tags':taglist});
    if needs_review:reviews.append({'name':name,'reason':'Unverified identity or spelling; user-supplied label retained; not identified as a specific real person.'})
    return id

for rank,name in enumerate(Bears,1):add(name,'American Football','football_legend','athlete',['BEARS_TOP_100'],'bears',team='Chicago Bears',needs_review=False)
for name in IU_STARTERS:add(name,'American Football','college_football','athlete',['IU_2025_CHAMPIONS','IU_STARTERS'],'iu',team='Indiana Hoosiers 2025')
for name in IU_RESERVES:add(name,'American Football','college_football','athlete',['IU_2025_CHAMPIONS','IU_RESERVES'],'iu',team='Indiana Hoosiers 2025')
for name in IU_EXTRA:
 if name in IU_STARTERS or name in IU_RESERVES:continue
 add(name,'American Football','college_football','athlete',['IU_2025_CHAMPIONS','IU_ADDITIONAL'],'iu' if name=='Andrew Turvy' else 'user',team='Indiana Hoosiers 2025',needs_review=name!='Andrew Turvy')
for line in SPECIAL:
 name,kind,role,render=line.split('~')
 variant='anthony-richardson' if name=='Anthony Richardson with Weed' else None
 if name in ('Boomer Esiason (Prime)','Boomer Esiason (Current)'):variant='boomer-esiason'
 sport= 'Tennis' if role=='tennis' else 'Track & Field' if role=='track' else 'Motorsport' if role in ('racecar','race_driver') else 'Association Football' if role=='soccer_midfielder' else 'Basketball' if role in ('guard','forward','wing') else 'Other Sports' if kind in ('animal','fictional','unverified','coach') else 'American Football' if role not in ('strongman','competitive_eater') else 'Other Sports'
 if name=='Dustin Brown (Tennis)':name='Dustin Brown'
 add(name,sport,role,kind,['FRIENDS_REQUESTS'],source='user',render=render,variant=variant,needs_review=kind=='unverified' or name=='Amari Skolnik')
# Independently rated eras, but no ungrounded physical disadvantage implies anything factual about the athlete today.
for suffix in ('prime','current'):
    a=by_id['boomer-esiason-'+suffix]
    if suffix=='prime':
        for k in ['acceleration','top_speed','endurance']:a['ratings'][k]=min(96,a['ratings'][k]+8)
    else:
        for k in ['tactical_iq','leadership','composure']:a['ratings'][k]=min(96,a['ratings'][k]+9)
# Shamu competes with a fictional movable water tank as separate game equipment, not an actual animal welfare claim.
by_id['hopper-the-otter']['required_equipment']=['fictional_portable_tank']
by_id['hopper-the-otter']['tank_portable']=True
# Anthony Richardson alternate skin is NOT a separate athlete slot and carries no special gameplay perk.
ar_id='anthony-richardson';
if ar_id in by_id:by_id[ar_id]['skins']=[{'id':'default','label':'Default'},{'id':'alt-green','label':'Anthony Richardson with Weed','description':'Fictional humorous costume only; identical abilities and ratings.'}]
# Avoid giving the horses and jockeys any advantage unless they are separate draft picks.
for team_mascot in COLLEGE_RAW:
 mascot,team=team_mascot.split('~',1)
 add(mascot,'College Mascot','mascot','mascot',['COLLEGE_MASCOTS'],source='college' if mascot!='Sizzle the Badger' else 'https://iuhoosiers.com/news/2026/8/31/iu-announces-series-of-new-experiences-stadium-enhancements-for-the-2026-hoosier-football-season',team=team,render='mascot',forced_id='mascot-college-'+slug(team)+'-'+slug(mascot))
for league,raw in PRO_RAW.items():
 for entry in raw.split('|'):
  mascot,team=entry.split('~',1)
  add(mascot,league+' Mascot','mascot','mascot',['PRO_MASCOTS',league+'_MASCOTS'],league.lower(),team=team,render='mascot',forced_id='mascot-'+league.lower()+'-'+slug(team)+'-'+slug(mascot))
# Distinct variants even when real-world identity is shared. Add only if not already known as a variant.
if 'boomer-esiason-prime' not in by_id:raise ValueError('Missing prime')
if 'boomer-esiason-current' not in by_id:raise ValueError('Missing current')
# Integrity
assert len(set(a['id'] for a in athletes))==len(athletes)
assert len(perks['signatures'])==len(athletes)
assert set(a['id'] for a in athletes)==set(p['athlete_id'] for p in perks['signatures'])
assert set(a['id'] for a in athletes).issuperset(source_ids)
assert len([a for a in athletes if 'COLLEGE_MASCOTS' in a.get('collection_tags',[])])==100
assert len([a for a in athletes if 'BEARS_TOP_100' in a.get('collection_tags',[])])==100
for tag in ['BEARS_TOP_100','IU_2025_CHAMPIONS','FRIENDS_REQUESTS','COLLEGE_MASCOTS','PRO_MASCOTS']:
 collections[tag]=sum(tag in a.get('collection_tags',[]) for a in athletes)
for tag in ['NFL_MASCOTS','NBA_MASCOTS','MLB_MASCOTS','NHL_MASCOTS']:collections[tag]=sum(tag in a.get('collection_tags',[]) for a in athletes)

(ROOT/'roster_v4.json').write_text(json.dumps(athletes,ensure_ascii=False,separators=(',',':')))
(ROOT/'perks_v4.json').write_text(json.dumps(perks,ensure_ascii=False,separators=(',',':')))
manifest={'version':'v4.0-underlying-game','total_unique':len(athletes),'original_athletes':len(source_ids),'added':len(athletes)-len(source_ids),'collections':collections,'source_links':SOURCES,'review_needed':reviews,'no_official_mascot_programs':{'NFL':['Green Bay Packers','Los Angeles Chargers','New York Giants','New York Jets'],'NBA':['Brooklyn Nets','Golden State Warriors','Los Angeles Lakers','New York Knicks'],'MLB':['Los Angeles Angels','Los Angeles Dodgers','New York Yankees'],'NHL':['New York Rangers']},'selection_policy':'All 100 Bears in one collection; existing players never duplicated. College 100 unique schools. Historical teams and variants share identity via tags. Ratings fictional and standardized.'}
(ROOT/'manifest_v4.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
with (ROOT/'catalog_v4.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','name','category','role','team','collections','identity_review']);
 for a in athletes:w.writerow([a['id'],a['name'],a.get('kind','athlete'),a['role'],a.get('team',''),';'.join(a.get('collection_tags',[])),a.get('verification_status','original')])
print(json.dumps({'total':len(athletes),'added':len(athletes)-700,'collections':collections,'reviews':len(reviews)},indent=2))
