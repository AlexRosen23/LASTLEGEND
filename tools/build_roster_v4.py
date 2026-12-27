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

Pioneers="""Sloane Veyhurst|Emeric Draden|Roarke Lomholt|Leander Uxmore|Marek Talholt|Jonah Calwin|Quillon Iveswin|Easton Nevden|Kaia Radston|Avalon Eskmont|Maren Mabby|Cerys Ulmmore|Hagen Esker|Zane Bracker|Ezra Veyline|Cassius Thornholt|Thaddeus Jasfield|Teodor Zellwin|Soren Ellinging|Ivo Galelow|Juno Dunsby|Kestrel Halby|Asher Calfield|Kasimir Draholt|Emmett Calner|Dalia Vanceett|Haru Jorridge|Keira Jasbrook|Ren Stanley|Wilder Mabcroft|Rhea Galelow|Silas Nevholt|Teodor Dalmont|Noa Jordale|Soren Wickett|Lucan Pryston|Teodor Wicklow|Kasimir Drasby|Emeric Aberman|Una Calett|Elric Kelfield|Esme Brackhurst|Tamsin Fenvale|Anouk Uxholt|Joaquin Ellingstead|Bayo Ellingvale|Obi Standen|Nolan Freysby|Brennan Yardale|Oakley Pryard|Talia Oakholt|Hadley Thornholt|Brennan Yarmore|Amara Branman|Yannick Brackwood|Ezra Larwell|Anders Kessfield|Lark Kelman|Linus Selden|Landry Belsby|Nolan Pryline|Thea Hollinwood|Tobiah Grimstead|Liora Kirklow|Petra Morwin|Cillian Eskgate|Avalon Yarstead|Zane Morworth|Niall Jorard|Bram Stanman|Santi Inglemere|Xiomara Thornden|Nolan Talsby|Cerys Radwood|Paulo Branley|Magnus Fenner|Graham Thornbrook|Paloma Drasby|Eamon Aberman|Nico Orlcroft|Wilder Pellwood|Freya Lindholt|Ilan Uxwick|Emeka Calmere|Nolan Fenline|Vaughn Quenline|Santi Radholt|Cedric Corrgate|Rowan Cressgate|Easton Aberline|Malcolm Quenden|Malcolm Nevner|Yara Orldale|Dorian Cresshurst|Eira Fenholt|Gideon Calstead|Asher Draston|Rafferty Zellman|Bayo Selston|Eamon Thornton""".split('|')
assert len(Pioneers)==100,len(Pioneers)
# The starters and reserves are taken from the championship match official list; Hollis Larline was on 2025 depth chart.
IU_STARTERS="""Lark Jasstead|Esme Jorridge|Gideon Westhorpe|Aldric Stanlow|Kai Bracking|Jun Lindline|Finnian Zellgate|Brielle Rosster|Emmett Dalett|Wren Inglewood|Liora Pellgate|Mateo Vancewick|Rowan Yarholt|Matthias Kirkman|Maren Radwick|Paulo Penton|Brielle Prydale|Ezra Ashcroft|Farah Aberston|Selah Radley|Lyra Pryden|Pascal Weston""".split('|')
IU_RESERVES="""Noa Vancegate|Rafferty Jaswood|Thea Eskard|Jasper Radwin|Yara Dunster|Arlo Oakby|Lark Eskston|Quentin Jorgate|Kellan Garlow|Easton Hartmont|Lyra Kessby|Emeric Dunwood|Wilder Morcombe|Ines Wickcombe|Yuki Nevholt|Liora Trecroft|Lark Marhurst|Zeke Lindwick|Ambrose Selgate|Nico Halston|Talia Ellingard|Marek Calwell|Petra Aberster|Willa Woldester|Silas Falett|Cedric Aberlow""".split('|')
IU_EXTRA="""Hollis Larline|Eamon Rookley|Una Aberwin|Landry Lindline|Ugo Garholt|Roarke Rosdale|Marisol Kirkwood|Noa Vancegate|Vesper Wickson|Emeric Dunwood|Emeka Dunley""".split('|')

# College list: verified school+mascot pairings; exactly 100 distinct programs.
COLLEGE_RAW="""
Yodel the Shark~Marshstead Gondoliers
Honk the Wombat~Wolfvale Excavators
Yodel the Toad~Greenview Steelheads
Gizmo the Narwhal~Halbrook Sparrowhawks
Flint the Moose~Crestview Sirens
Bolt the Sloth~Portside Tundra
Jinx the Gator~Stormshire Sandpipers
Whirl the Crow~Kingsholm Sparrowhawks
Yodel the Stag~Silverhaven Plainsmen
Juniper the Narwhal~Fairridge Sparrowhawks
Waffle the Puffin~Branwell Rattlers
Honk the Raccoon~Harborridge Drakes
Gizmo the Crow~Halwick Dynamos
Mango the Dragon~Marshbridge Caribou
Gizmo the Comet~Marshwood Vultures
Biscuit the Robot~Glenbrook Skyliners
Waffle the Narwhal~Stormland Sirens
Ziggy the Bison~Silverview Arrows
Zap the Otter~Rockdale Basilisks
Cobble the Dragon~Halbridge Cinders
Ferrymen Bird~Greenwick Cartographers
Moxie the Hawk~Greenhaven Highlanders
Gusto the Badger~Lakewick Herons
Waffle the Comet~Embershire Waveriders
Jinx the Ram~Granitevale Nighthawks
Rumble the Wombat~Eastside Shipwrights
Lumen the Goat~Frostmere Ferrymen
Otto the Blacksmiths~Hollowpoint Blacksmiths
Moxie the Toad~Granitebrook Zephyrs
Gizmo the Goat~Graniteshire Meteors
Juniper the Toad~Highmere Tempest
Fizz the Fox~Graniteview Weavers
Kip the Raccoon~Portshire Vipers
Nugget the Shark~Lanhurst Pioneers
Cobble the Toad~Wolfholm Tortoises
Nugget the Ferret~Westton Oarsmen
Flint the Robot~Glengate Firebirds
Tumble the Crow~Lakeholm Tumbleweeds
Doodle the Wombat~Stonefield Wasps
Tumble the Comet~Calpoint Weavers
Bramble the Dragon~Millside Magpies
Juniper the Moose~Clayby Hammerheads
Sprocket the Bison~Belvale Marauders
Echo the Goat~Wolffield Keelbacks
Tumble the Shark~Frostby Falconers
Biscuit the Hawk~Stormbrook Breakers
Sizzle the Badger~Frostmouth Smokejumpers
Sizzle the Robot~Stormmarsh Bristlecones
Gusto the Shark~Elmcliff Mastodons
Cobble the Goat~Rockwell Rovers
Echo the Otter~Millstead Squalls
Gizmo the Raccoon~Northburgh Mesas
Rumble the Shark~Saltmouth Lamplighters
Tumble the Comet~Sunbridge Weavers
Whirl the Llama~Dunlake Pumas
Ziggy the Puffin~Millmouth Frostbacks
Dizzy the Pelican~Ashton Blizzards
Bramble the Pelican~Crestford Stingrays
Tumble the Bison~Lanmoor Stags
Gusto the Fox~Kingsvale Cliffhangers
Bramble the Narwhal~Crestby Flintlocks
Yodel the Gator~Cedarland Bison
Lumen the Hawk~Coldholm Narwhals
Fizz the Ferret~Kingsford Nighthawks
Kip the Badger~Amberwick Yetis
Jinx the Gator~Dunmont Sparrowhawks
Yodel the Otter~Eastlake Ospreys
Cobble the Bison~Willowmont Direwolves
Wolfhounds~Lanburgh Ironclads
Bramble the Dragon~Highburgh Orcas
Ziggy the Ram~Fernshire Gargoyles
Lumen the Shark~Eastmouth Trawlers
Honk the Hawk~Granitemouth Stonecutters
Dizzy the Shark~Fairland Trailblazers
Zap the Stag~Saltbridge Pioneers
Kip the Yak~Westbridge Quarrymen
Moxie the Panda~Wolfwood Bison
Thimble the Ferret~Milllake Iceberg
Charlie Ferrymen~Cedarwood Cartographers
Juniper the Stag~Fernmont Scouts
Bramble the Raccoon~Claywood Plainsmen
Mango the Crow~Saltby Tidewaters
Tumble the Shark~Calton Vultures
Pebble the Stag~Rockside Moonrakers
Tumble the Shark~Wolfridge Mavens
Hopper the Walrus~Amberhaven Bison
Moxie the Raccoon~Hollowfield Cobras
Pebble the Moose~Stonemoor Inferno
Juniper the Otter~Embermarsh Scorpions
Jinx the Ferret~Pinebrook Thunderbirds
Honk the Panda~Millbrook Javelins
Mango the Hawk~Halland Sirens
Quirk the Moose~Fernhaven Direwolves
Biscuit the Pelican~Harbormouth Stallions
Cinder the Otter~Eastholm Vanguards
Quirk the Wombat~Greenburgh Brigands
Fizz the Narwhal~Stormwell Sirens
Tumble the Goat~Goldridge Orcas
Honk the Badger~Marshton Monarchs
Gizmo the Robot~Kingswell Direwolves
""".strip().splitlines()
assert len(COLLEGE_RAW)==100,len(COLLEGE_RAW)

# Each current mascot is represented by its named identity and team. We do not invent characters for teams without official mascots.
PRO_RAW={
'GFL':"""Waffle the Fox~Graniteview Cartographers|Juniper the Stag~Crestbrook Scouts|Zest the Yak~Claylake Foxhounds|Tumble the Otter~Claylake Foxhounds|Rascal the Puffin~Claylake Foxhounds|Rascal the Otter~Claywood Northwinds|Bolt the Bison~Goldvale Nighthawks|Gusto the Hawk~Elmstead Pioneers|Mango the Fox~Wolfholm Beacons|Pebble the Owl~Ironmarsh Jackrabbits|Cinder the Ferret~Ironmarsh Jackrabbits|Dizzy the Owl~Stormhaven Magpies|Waffle the Ferret~Saltwood Scorpions|Summit~Saltwood Scorpions|Kip the Fox~Oaklake Bowmen|Sprocket the Shark~Glengate Surveyors|Mango the Robot~Graniteby Windjammers|Pebble the Crow~Belford Woodsmen|Biscuit the Narwhal~Redford Sphinxes|Rascal the Hawk~Stormdale Banshees|Waffle the Crow~Dunmere Corsairs|Ziggy the Badger~Greenhaven Crossbows|Flint the Bison~Northburgh Minotaurs|Bramble the Ferret~Lakestead Egrets|Whirl the Robot~Dunby Outriders|Zap the Llama~Dunby Outriders|Tumble the Shark~Belholm Vultures|Cobble the Fox~Granitevale Warblers|Dizzy the Puffin~Havenholm Excavators|Bramble the Shark~Sunwood Salamanders|Waffle the Pelican~Sunwood Salamanders|Waffle the Bison~Sunwood Salamanders|Whirl the Toad~Willowgate Kingfishers|Nugget the Ram~Greenburgh Coyotes|Knuckles the Crow~Cedarland Kites|Hopper the Yak~Belholm Vultures""",
'HBL':"""Ziggy the Walrus~Crestbrook Coachmen|Gusto the Sloth~Marshfield Glaciers|Bramble the Badger~Wolfvale Swifts|Rascal the Narwhal~Wolfvale Swifts|Zest the Owl~Elmstead Plainsmen|Knuckles the Bison~Elmstead Plainsmen|Lumen the Yak~Elmstead Plainsmen|Tumble the Sloth~Ironmarsh Zephyrs|Biscuit the Puffin~Ironmarsh Zephyrs|Scoot the Owl~Stormhaven Leopards|Loopy the Panda~Stormhaven Leopards|Pebble the Narwhal~Saltwood Watchmen|Zap the Bison~Oaklake Jackals|Noodle the Fox~Glengate Inferno|Hopper the Shark~Frostmouth Boatmen|Scoot the Otter~Frostmouth Boatmen|Honk the Comet~Dunmere Typhoons|Honk the Yak~Crestview Wildfire|Knuckles the Hawk~Greenhaven Canyoneers|Biscuit the Bison~Harborbrook Eclipse|Gusto the Toad~Northburgh Halberds|Zest the Moose~Dunby Drifters|Fizz the Goat~Hollowvale Summit|Stuff the Snowhawks Dragon~Glenmont Snowhawks|Pebble the Yak~Belholm Rangefinders|Noodle the Robot~Fernmouth Lumberjacks|Scoot the Pelican~Millburgh Hornbills|Hopper the Sloth~Branmarsh Redwoods|Noodle the Pelican~Millmont Sawtooths|Juniper the Bison~Belridge Talons|Longbows Bear~Frostby Longbows|Sizzle the Narwhal~Cedarland Wranglers|Lumen the Toad~Elmstead Plainsmen|Doodle the Narwhal~Elmstead Plainsmen|Noodle the Walrus~Elmstead Plainsmen|Bolt the Stag~Oaklake Jackals|Nugget the Owl~Glengate Inferno|Noodle the Moose~Harborbrook Eclipse|Waffle the Shark~Frostby Longbows|Whirl the Hawk~Millburgh Hornbills|Gizmo the Otter~Cedarland Wranglers""",
'DBL':"""Cinder the Comet~Graniteview Zebras|Rascal the Sloth~Graniteview Zebras|Ziggy the Otter~Crestbrook Gales|Kip the Otter~Claylake Foresters|Zap the Crow~Marshfield Undertow|Dizzy the Bison~Marshfield Undertow|Pip the Ferret~Elmstead Steamers|Juniper the Llama~Elmstead Hailstones|Biscuit the Panda~Ironmarsh Hawkmoths|Bolt the Toad~Westton Ironbacks|Thimble the Crow~Oaklake Sirens|Quirk the Puffin~Glengate Kestrels|Cobble the Shark~Redford Tarpons|Quirk the Raccoon~Greenhaven Lancers|Cinder the Toad~Harborbrook Phoenixes|Pip the Stag~Harborbrook Phoenixes|Noodle the Bison~Northburgh Tinkers|Cobble the Moose~Redmere Archers|Echo the Hawk~Redmere Archers|Yodel the Robot~Foundry|Hopper the Ram~Belholm Fireflies|Quirk the Hawk~Granitevale Steelheads|Juniper the Comet~Granitevale Steelheads|Sizzle the Fox~Westwell Caracals|Cobble the Badger~Havenholm Crows|Yodel the Comet~Sunwood Nightjars|Knuckles the Ferret~Westridge Cartographers|Gizmo the Moose~Willowgate Quakes|Harpooners Captain~Harbormouth Harpooners|Ziggy the Stag~Belridge Millers|Doodle the Robot~Cedarland Jaguarundis|Thimble the Walrus~Cedarland Jaguarundis|Moxie the Llama~Wolfholm Sledgehammers|Yodel the Pelican~Wolfholm Sledgehammers|Pebble the Llama~Harborbrook Phoenixes|Gusto the Ferret~Willowgate Quakes|Tumble the Ferret~Wolfholm Sledgehammers|Cobble the Wombat~Belridge Millers|Rascal the Comet~Wolfholm Sledgehammers|Sprocket the Panda~Belholm Fireflies|Hopper the Ferret~Belholm Fireflies|Echo the Panda~Westridge Cartographers|Scoot the Comet~Sunwood Nightjars|Sprocket the Ferret~Willowgate Quakes|Biscuit the Sloth~Redmere Archers""",
'FHL':"""Fizz the Moose~Branmoor Frostbacks|Mango the Raccoon~Marshfield Cliffhangers|Thimble the Moose~Claywood Copperheads|Quirk the Otter~Ashburgh Ospreys|Loopy the Owl~Goldvale Highlanders|Sizzle the Goat~Elmstead Vanguard|Dizzy the Llama~Westton Otters|Sprocket the Ferret~Halford Condors|Sizzle the Yak~Stormhaven Cormorants|Rumble the Pelican~Oaklake Voyagers|Echo the Badger~Hollowview Rapids|Loopy the Wombat~Marshton Nighthawks|Scoot the Sloth~Marshton Nighthawks|Mango the Shark~Dunmere Redwoods|Tumble the Gator~Northburgh Dragons|Bolt the Moose~Kingsfield Riveters|Zest the Ferret~Glenlake Embers|Rumble the Dragon~Hollowland Lionfish|Lumen the Otter~Redmere Juggernauts|Sizzle the Owl~Millcliff Stormcrows|Moxie the Robot~Belholm Sequoias|Pip the Narwhal~Granitevale Ibexes|Ziggy the Llama~Dunbridge Mammoths|Sizzle the Pelican~Sunwood Wardens|Flint the Hawk~Westridge Kodiaks|Yodel the Panda~Willowgate Wolfhounds|Whirl the Dragon~Belridge Wyverns|Tumble the Moose~Frostby Peregrines|Flint the Panda~Lanmarsh Redcaps|Zest the Hawk~Westmoor Ridgebacks|Fizz the Toad~Cedarland Skyhawks|Pip the Moose~Portwell Asteroids|Noodle the Ferret~Goldvale Highlanders|Dizzy the Goat~Westton Otters|Lumen the Pelican~Kingsfield Riveters|Zap the Ferret~Portwell Asteroids"""
}
# Special requests. Format: name, category, role, identity type, optional character grouping.
SPECIAL="""
Femi Selsby~athlete~running_back~human
Farah Quenden~athlete~quarterback~human
Corbin Falley~athlete~quarterback~human
Hollis Nevow~athlete~quarterback~human
Jensen Wesworth~athlete~running_back~human
Midnight Lantern~animal~racehorse~horse
Kai Aberstead~athlete~jockey~human
Shadow Harbor~animal~racehorse~horse
Sawyer Ashlow~athlete~jockey~human
Aldric Morard~athlete~kicker~human
Keaton Dalwell~athlete~guard~human
Xander Sablesby~athlete~guard~human
Ugo Radson~coach~coach~human
Soren Rookmore~athlete~wing~human
Saoirse Morstead~fictional~quarterback~human
Landry Jorwood~athlete~forward~human
Quillon Hollinman~fictional~racecar~vehicle
Nico Cressster~athlete~strongman~human
Hopper the Otter~animal~orca~aquatic
Evander Norster~fictional~racecar~vehicle
Una Grimstead~fictional~mall_cop~human
Seren Kirkton~fictional~linebacker~human
Dario Faldale~fictional~quarterback~human
Lyra Ingleridge~fictional~baseball_pitcher~human
Jonah Ulmwin~unverified~unknown~human
Cerys Wickholt~fictional~football_player~human
Magnus Tresby~fictional~baseball_pitcher~human
Rhea Quillett~fictional~race_driver~human
Reid Wickby~fictional~basketball_player~human
Asher Radwood~athlete~guard~human
Florian Hollinster~fictional~linebacker~human
Arlo Stanmore~fictional~quarterback~human
Remy Veyline~athlete~competitive_eater~human
Jonah Uxwick~unverified~unknown~human
Neve Radmore~athlete~lineman~human
Matthias Lomhurst~athlete~quarterback~human
Avalon Dunfield~athlete~quarterback~human
Quillon Hollinwell~athlete~running_back~human
Brennan Galebrook~athlete~running_back~human
Cillian Talby~athlete~quarterback~human
Roarke Morard~athlete~forward~human
Dario Dalman~athlete~quarterback~human
Orrin Cressmere~athlete~quarterback~human
Farah Freybrook~athlete~quarterback~human
Wade Lindwell~athlete~linebacker~human
Avalon Trewin~athlete~receiver~human
Soren Talow~athlete~lineman~human
Kasimir Jorby~athlete~linebacker~human
Rowan Nevmere~athlete~receiver~human
Esme Calfield~athlete~receiver~human
Reid Stanhurst~athlete~tight_end~human
Keira Veyston~athlete~quarterback~human
Wilder Nevby~athlete~quarterback~human
Marek Kirklow~athlete~lineman~human
Dax Dalvale~athlete~quarterback~human
Linus Inglegate~athlete~track~human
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
Quillon Galemont~athlete~soccer_midfielder~human
Tomas Corrson (Tennis)~athlete~tennis~human
Auden Rookmont~athlete~tennis~human
Reid Lomett~athlete~tennis~human
Nico Corrcombe~athlete~tennis~human
Leona Cressmere~athlete~tennis~human
Tamsin Branmore~athlete~tennis~human
Elodie Freyford~athlete~tennis~human
Cassius Larster~athlete~tennis~human
Zadie Harter~athlete~tennis~human
Quillon Yardale~athlete~tennis~human
Niall Brackley~athlete~tennis~human
Lachlan Pryard~athlete~tennis~human
Zane Pellett~athlete~tennis~human
Brooks Orlridge~athlete~tennis~human
Wade Brackstead~athlete~tennis~human
Marisol Uxhurst~athlete~tennis~human
Jessa Nevman~athlete~tennis~human
Elric Garridge~athlete~tennis~human
Lennox Inglemont~athlete~tennis~human
Ikaika Sablestead~athlete~tennis~human
Ardell Ingleden~athlete~tennis~human
""".strip().splitlines()

# Name reconciliation: avoid 2 profiles for a real athlete due to accent or spelling difference.
ALIASES={'Easton Nevden':'bulldog-turner','Mateo Vancewick':'amari-ferrell','Ezra Ashcroft':'mikal-kamara','Matthias Kirkman':'jamari-sharp','Zane Pellett':'zane-pellett','Tomas Corrson (Tennis)':'tomas-corrson-tennis','Keaton Dalwell':'tj-mcconnell','Jensen Wesworth':'oj-simpson','Soren Rookmore':'metta-world-peace'}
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

for rank,name in enumerate(Pioneers,1):add(name,'American Football','football_legend','athlete',['PIONEERS_TOP_100'],'bears',team='Elmstead Pioneers',needs_review=False)
for name in IU_STARTERS:add(name,'American Football','college_football','athlete',['IU_2025_CHAMPIONS','IU_STARTERS'],'iu',team='Frostmouth Smokejumpers 2025')
for name in IU_RESERVES:add(name,'American Football','college_football','athlete',['IU_2025_CHAMPIONS','IU_RESERVES'],'iu',team='Frostmouth Smokejumpers 2025')
for name in IU_EXTRA:
 if name in IU_STARTERS or name in IU_RESERVES:continue
 add(name,'American Football','college_football','athlete',['IU_2025_CHAMPIONS','IU_ADDITIONAL'],'iu' if name=='Hollis Larline' else 'user',team='Frostmouth Smokejumpers 2025',needs_review=name!='Hollis Larline')
for line in SPECIAL:
 name,kind,role,render=line.split('~')
 variant='dax-dalvale' if name=='Dax Dalvale with Weed' else None
 if name in ('Keira Veyston','Wilder Nevby'):variant='boomer-esiason'
 sport= 'Tennis' if role=='tennis' else 'Track & Field' if role=='track' else 'Motorsport' if role in ('racecar','race_driver') else 'Association Football' if role=='soccer_midfielder' else 'Basketball' if role in ('guard','forward','wing') else 'Other Sports' if kind in ('animal','fictional','unverified','coach') else 'American Football' if role not in ('strongman','competitive_eater') else 'Other Sports'
 if name=='Tomas Corrson (Tennis)':name='Tomas Corrson'
 add(name,sport,role,kind,['FRIENDS_REQUESTS'],source='user',render=render,variant=variant,needs_review=kind=='unverified' or name=='Linus Inglegate')
# Independently rated eras, but no ungrounded physical disadvantage implies anything factual about the athlete today.
for suffix in ('prime','current'):
    a=by_id['boomer-esiason-'+suffix]
    if suffix=='prime':
        for k in ['acceleration','top_speed','endurance']:a['ratings'][k]=min(96,a['ratings'][k]+8)
    else:
        for k in ['tactical_iq','leadership','composure']:a['ratings'][k]=min(96,a['ratings'][k]+9)
# Hopper the Otter competes with a fictional movable water tank as separate game equipment, not an actual animal welfare claim.
by_id['hopper-the-otter']['required_equipment']=['fictional_portable_tank']
by_id['hopper-the-otter']['tank_portable']=True
# Dax Dalvale alternate skin is NOT a separate athlete slot and carries no special gameplay perk.
ar_id='dax-dalvale';
if ar_id in by_id:by_id[ar_id]['skins']=[{'id':'default','label':'Default'},{'id':'alt-green','label':'Dax Dalvale with Weed','description':'Fictional humorous costume only; identical abilities and ratings.'}]
# Avoid giving the horses and jockeys any advantage unless they are separate draft picks.
for team_mascot in COLLEGE_RAW:
 mascot,team=team_mascot.split('~',1)
 add(mascot,'College Mascot','mascot','mascot',['COLLEGE_MASCOTS'],source='college' if mascot!='Sizzle the Badger' else 'https://iuhoosiers.com/news/2026/8/31/iu-announces-series-of-new-experiences-stadium-enhancements-for-the-2026-hoosier-football-season',team=team,render='mascot',forced_id='mascot-college-'+slug(team)+'-'+slug(mascot))
for league,raw in PRO_RAW.items():
 for entry in raw.split('|'):
  mascot,team=entry.split('~',1)
  add(mascot,league+' Mascot','mascot','mascot',['PRO_MASCOTS',league+'_MASCOTS'],league.lower(),team=team,render='mascot',forced_id='mascot-'+league.lower()+'-'+slug(team)+'-'+slug(mascot))
# Distinct variants even when real-world identity is shared. Add only if not already known as a variant.
if 'keira-veyston' not in by_id:raise ValueError('Missing prime')
if 'wilder-nevby' not in by_id:raise ValueError('Missing current')
# Integrity
assert len(set(a['id'] for a in athletes))==len(athletes)
assert len(perks['signatures'])==len(athletes)
assert set(a['id'] for a in athletes)==set(p['athlete_id'] for p in perks['signatures'])
assert set(a['id'] for a in athletes).issuperset(source_ids)
assert len([a for a in athletes if 'COLLEGE_MASCOTS' in a.get('collection_tags',[])])==100
assert len([a for a in athletes if 'PIONEERS_TOP_100' in a.get('collection_tags',[])])==100
for tag in ['PIONEERS_TOP_100','IU_2025_CHAMPIONS','FRIENDS_REQUESTS','COLLEGE_MASCOTS','PRO_MASCOTS']:
 collections[tag]=sum(tag in a.get('collection_tags',[]) for a in athletes)
for tag in ['NFL_MASCOTS','NBA_MASCOTS','MLB_MASCOTS','NHL_MASCOTS']:collections[tag]=sum(tag in a.get('collection_tags',[]) for a in athletes)

(ROOT/'roster_v4.json').write_text(json.dumps(athletes,ensure_ascii=False,separators=(',',':')))
(ROOT/'perks_v4.json').write_text(json.dumps(perks,ensure_ascii=False,separators=(',',':')))
manifest={'version':'v4.0-underlying-game','total_unique':len(athletes),'original_athletes':len(source_ids),'added':len(athletes)-len(source_ids),'collections':collections,'source_links':SOURCES,'review_needed':reviews,'no_official_mascot_programs':{'GFL':['Lakevale Quicksilver','Dunmere Paladins','Redmere Crows','Redmere Asteroids'],'HBL':['Elmmarsh Palominos','Brooklake Gryphons','Dunmere Emberhawks','Redmere Huntsmen'],'DBL':['Dunmere Shrikes','Dunmere Pathfinders','Redmere Sentinels'],'FHL':['Redmere Harpooners']},'selection_policy':'All 100 Pioneers in one collection; existing players never duplicated. College 100 unique schools. Historical teams and variants share identity via tags. Ratings fictional and standardized.'}
(ROOT/'manifest_v4.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
with (ROOT/'catalog_v4.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','name','category','role','team','collections','identity_review']);
 for a in athletes:w.writerow([a['id'],a['name'],a.get('kind','athlete'),a['role'],a.get('team',''),';'.join(a.get('collection_tags',[])),a.get('verification_status','original')])
print(json.dumps({'total':len(athletes),'added':len(athletes)-700,'collections':collections,'reviews':len(reviews)},indent=2))
