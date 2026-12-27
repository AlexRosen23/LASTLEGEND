import csv, json, re
from collections import Counter
from pathlib import Path
P=Path('/mnt/data/last_legend_preproduction')
# Curated candidate index. Uniform numbers are intentionally blank pending sport/era-specific verification.
rosters = {
'Basketball': '''Dario Brackster|23|Plainsmen 1995-96
Cassius Veyner|23|Zephyrs 2015-16
Odessa Sablemore|24|Emberhawks 2007-08
Xiomara Garmere|34|Emberhawks 1999-00
Santi Kelstead|30|Gryphons 2015-16
Auden Yaring|32|Emberhawks 1986-87
Orrin Wesford|33|Glaciers 1985-86
Hollis Wickcombe|33|Emberhawks 1979-80
Esme Veyner|13|Rangefinders 1966-67
Evander Garstead|6|Glaciers 1961-62
Orrin Thornard|21|Sawtooths 2002-03
Ren Inglevale|35|Summit 2013-14
Paloma Selman|34|Inferno 1993-94
Tomas Aberton|34|Eclipse 2019-20
Lark Wesden|15|Watchmen 2022-23
Marek Branthorpe|3|Canyoneers 2008-09
Cassius Galeston|41|Leopards 2010-11
Lorcan Kirkston|3|Rangefinders 2000-01
Adaeze Garlow|34|Lumberjacks 1992-93
Dax Jorett|5|Glaciers 2007-08
Osric Fenett|50|Sawtooths 1994-95
Selah Larfield|14|Tarpons 1963-64
Niall Jasvale|44|Emberhawks 1969-70
Lennox Jorthorpe|6|Rangefinders 1980-81
Yannick Corrmere|2|Talons 2018-19
Paulo Ulmley|13|Inferno 2017-18
Oakley Norham|0|Summit 2016-17
Dorian Kelwin|77|Leopards 2023-24
Isolde Uxmore|3|Swifts 2007-08
Elodie Aberwick|23|Drifters 2017-18
Zeke Larster|9|Voltage 2001
Finnian Pellster|3|Grenadiers 2009
Nash Belton|23|Moose 2014
Petra Lindby|3|Voltage 2013
Bastian Hollinmore|22|Junebugs 2023''',
'American Football': '''Jensen Corrstead|12|Egrets 2007
Evander Jasworth|15|Sphinxes 2022
Amara Garholt|80|Excavators 1995
Jory Quilllow|32|Jackrabbits 1963
Sloane Veyhurst|34|Pioneers 1977
Avalon Ellingworth|20|Bowmen 1997
Dario Hartmere|18|Windjammers 2004
Jonah Pellwood|16|Excavators 1989
Ardell Uxson|12|Quicksilver 2011
Asher Draman|13|Crossbows 1984
Ezra Aberer|4|Quicksilver 1996
Taro Treden|84|Minotaurs 2003
Isolde Woldelow|81|Bowmen 2012
Amara Lomson|81|Vultures 2004
Asher Ellingmore|87|Egrets 2011
Bayo Quilllow|87|Sphinxes 2022
Merritt Branmont|10|Crossbows 2023
Ilan Taler|21|Scouts 1992
Paloma Kirkwell|56|Crows 1986
Liora Pryham|92|Quicksilver 1998
Cormac Zellworth|52|Foxhounds 2000
Jessa Thornett|20|Foxhounds 2004
Nico Radby|43|Warblers 2010
Cillian Fenster|99|Surveyors 2014
Jensen Rookson|99|Corsairs 2018
Florian Dalow|22|Coyotes 2020
Obi Penmont|28|Minotaurs 2012
Thaddeus Zellby|8|Foxhounds 2019
Farah Quenden|7|Scouts 2004
Hadley Stanner|34|Banshees 1990''',
'Association Football': '''Kieran Lommont|10|Pinecliff Wanderers 2011-12
Stellan Galegate|7|Redby Wanderers 2013-14
Linus Kelstead|10|Brazil 1970
Silas Quenline|10|Argentina 1986
Imara Jorham|10|France 1998
Hagen Jorby|9|Brazil 2002
Emeric Nevfield|10|Pinecliff Wanderers 2005-06
Rhett Fengate|10|France 2022
Greer Ivesing|10|Brazil 2014
Emeka Jasford|14|Embervale Harriers 2003-04
Dalia Duncroft|8|Pinecliff Wanderers 2010-11
Osric Eskgate|6|Pinecliff Wanderers 2010-11
Ambrose Wickett|10|Croatia 2018
Kaia Hartsby|17|Calbridge Wanderers 2022-23
Chidi Branworth|9|Calbridge Wanderers 2022-23
Ilan Eskley|11|Clayhurst Athletic 2017-18
Nolan Dunstead|9|Fallhurst Athletic 2019-20
Selah Jormont|7|Clayhaven Athletic 1967-68
Chidi Branwood|14|Netherlands 1974
Emeric Cressmore|5|West Germany 1974
Seren Fenwell|3|Westlake Rovers 2002-03
Chidi Dunline|4|Redby Wanderers 2013-14
Jun Penson|4|Clayhurst Athletic 2018-19
Fenwick Sableston|1|Germany 2014
Merritt Garvale|1|Italy 2006
Bayo Stansby|10|Brazil 2007
Avalon Oaking|13|USA 2019
Maren Hartsby|9|USA 1999
Isolde Quillley|11|Pinecliff Wanderers 2021-22
Joaquin Dalgate|14|Spain 2023''',
'Baseball': '''Cillian Aberfield|3|Sentinels 1927
Thaddeus Vancevale|24|Crows 1954
Anders Jorard|44|Gales 1957
Yara Rookholt|25|Crows 2001
Cormac Sablevale|9|Undertow 1941
Marisol Lindbrook|42|Pathfinders 1949
Idris Thorncroft|7|Sentinels 1956
Cedric Marley|24|Nightjars 1997
Yannick Morman|2|Sentinels 1999
Teodor Dracombe|13|Sentinels 2007
Alani Larworth|17|Pathfinders 2024
Calla Fenvale|27|Shrikes 2012
Lyra Pellsby|5|Cartographers 2009
Leander Sablewood|51|Nightjars 2004
Florian Freymere|24|Foundry 1982
Noa Sablener|45|Undertow 1999
Davin Belwin|51|Zebras 2001
Haru Thornson|34|Harpooners 1991
Saoirse Galelow|32|Pathfinders 1965
Ines Veywood|42|Sentinels 2004''',
'Ice Hockey': '''Sawyer Corrfield|99|Rapids 1983-84
Holt Drawick|66|Ibexes 1988-89
Keaton Harting|87|Ibexes 2016-17
Paloma Marmore|8|Skyhawks 2007-08
Thaddeus Stangate|97|Rapids 2022-23
Kaia Freyner|9|Voyagers 1952-53
Rhett Brackett|4|Cliffhangers 1969-70
Dashiell Kessmere|68|Ibexes 1998-99
Mateo Wickett|88|Vanguard 2015-16
Selah Thornstead|19|Vanguard 2012-13
Yara Jaswick|39|Copperheads 1997-98
Beckett Veyfield|30|Lionfish 2002-03
Cerys Jasbrook|5|Voyagers 2007-08
Jory Quillman|31|Riveters 2014-15
Emeka Faler|21|USA 2018''',
'Boxing & MMA': '''Sloane Caling||Boxing trunks
Tobiah Thorning||Boxing trunks
Cormac Uxster||Boxing trunks
Emeka Selmore||Boxing trunks
Sawyer Treby||Boxing trunks
Reid Halline||Boxing trunks
Kasimir Jasfield||Boxing trunks
Declan Aberow||Boxing trunks
Quillon Mabard||Boxing trunks
Dario Calston||Boxing trunks
Rafferty Ulmfield||Boxing trunks
Thaddeus Ingleer||Boxing trunks
Maren Tremore||Boxing trunks
Stellan Pellhurst||Boxing trunks
Jonah Seldale||MMA shorts
Ezra Morner||MMA shorts
Jory Hartcroft||MMA shorts
Keira Radmore||MMA shorts
Jessa Eskdale||MMA shorts
Tomas Sablewood||MMA shorts
Esme Larthorpe||MMA shorts
Haru Norvale||MMA shorts''',
'Track & Field': '''Avalon Quenmere||Jamaica sprint singlet
Arlo Branbrook||USA track singlet
Una Dalford||USA track singlet
Seren Fenridge||USA track singlet
Talia Grimwell||Jamaica sprint singlet
Cormac Galeridge||Jamaica sprint singlet
Orrin Belwell||USA track singlet
Jasper Corrcombe||USA track singlet
Fenwick Vancemont||South Africa track singlet
Keaton Fenett||USA track singlet
Evander Radline||Kenya distance kit
Stellan Lindridge||Ethiopia distance kit
Dax Garbrook||Ethiopia distance kit
Lennox Oakstead||Great Britain distance kit
Ezra Kelwell||USA track singlet
Yara Dalby||Sweden pole vault kit
Fenwick Lomhurst||ALIAS: Yara Dalby
Selah Kirkton||USA track singlet''',
'Swimming': '''Elric Ingleden||USA swim kit
Imara Kelcroft||USA swim kit
Lachlan Pellthorpe||USA swim kit
Willa Morcroft||USA swim kit
Noa Fenton||Australia swim kit
Jasper Prysby||USA swim kit
Brooks Freyden||Great Britain swim kit
Quentin Kessholt||Sweden swim kit
Linus Veycroft||USA swim kit
Ulric Ulmthorpe||USA swim kit
Brennan Kirkvale||East Germany swim kit
Leander Uxworth||Russia swim kit''',
'Tennis': '''Calla Inglemore||Tennis kit
Thaddeus Quillwin||Tennis kit
Kofi Lomwood||Tennis kit
Rafferty Rosbrook||Tennis kit
Xiomara Prycroft||Tennis kit
Fenwick Woldemere||Tennis kit
Lorcan Rosworth||Tennis kit
Farah Aberner||Tennis kit
Ivo Halwood||Tennis kit
Osric Draow||Tennis kit
Rafferty Norton||Tennis kit
Finnian Nevford||Tennis kit
Kai Radton||Tennis kit
Vesper Lomcombe||Tennis kit
Bram Vancecombe||Tennis kit
Declan Talline||Tennis kit''',
'Gymnastics': '''Bayo Hollinline||Gymnastics leotard
Remy Ellingvale||Gymnastics leotard
Declan Ivesow||Gymnastics leotard
Lachlan Vancecombe||Gymnastics leotard
Quillon Kirkcombe||Gymnastics leotard
Kieran Pellard||Gymnastics singlet
Juno Stanstead||Gymnastics singlet
Bastian Laring||Gymnastics leotard
Corbin Halson||Gymnastics leotard
Wren Uxgate||Gymnastics leotard''',
'Golf': '''Marisol Veyham||Golf polo
Paloma Sablener||Golf polo
Eira Jasner||Golf polo
Ardell Grimworth||Golf polo
Femi Cresshurst||Golf polo
Beckett Dalgate||Golf polo
Orrin Ivesston||Golf polo
Anders Falard||Golf polo
Tamsin Hollinbrook||Golf polo
Anouk Sablemere||Golf polo''',
'Cycling': '''Corbin Cressow||Cycling jersey
Ines Oakwell||Cycling jersey
Magnus Cressow||Cycling jersey
Santi Veyster||Cycling jersey
Tamsin Thorncombe||Cycling jersey
Teodor Radford||Cycling jersey''',
'Motorsport': '''Talia Kirkvale|44|Open-wheel racing suit
Teodor Dravale|1|Open-wheel racing suit
Paulo Calmere|12|Open-wheel racing suit
Ivo Orldale|1|Open-wheel racing suit
Neve Oakholt|14|Open-wheel racing suit
Thaddeus Ingleford|3|Stock-car racing suit
Declan Kessard|43|Stock-car racing suit''',
'Snow Sports': '''Ambrose Radline||Ski racing suit
Quinn Oakby||Ski racing suit
Ren Galeton||Ski racing suit
Linus Grimard||Ski racing suit
Hollis Norstead||Snowboarding kit
Liora Treridge||Snowboarding kit''',
'Cricket': '''Willa Oakworth|10|India cricket uniform
Ilan Quillworth|18|India cricket uniform
Sloane Vancesby|7|India cricket uniform
Vaughn Lindmont||Australia cricket uniform
Anouk Treman||West Indies cricket uniform
Ardell Larer|23|Australia cricket uniform
Landry Cressline|8|Australia cricket uniform''',
'Other Sports': '''Hadley Stanner||ALIAS: American Football
Paloma Taldale||Multi-sport retro athletic kit
Wade Fenwood||Sumo mawashi
Jonah Mabwood||Judo gi
Zadie Woldestead||Wrestling singlet
Jonah Rookson||Surfing wetsuit'''
}
# Swap deliberate name-alias placeholders for unique real people in their categories.
rosters['Track & Field'] = rosters['Track & Field'].replace('Fenwick Lomhurst||ALIAS: Yara Dalby','Landry Lindby||Venezuela triple jump kit')
rosters['Other Sports'] = rosters['Other Sports'].replace('Hadley Stanner||ALIAS: American Football', 'Fenwick Lomhurst||ALIAS: Yara Dalby')
# Replace the alias in Other Sports with independent known competitor.
rosters['Other Sports'] = rosters['Other Sports'].replace('Fenwick Lomhurst||ALIAS: Yara Dalby', 'Hollis Jorridge||Wrestling singlet')
# Parse candidate index
rows=[]
for sport,block in rosters.items():
    lines=[l.strip() for l in block.splitlines() if l.strip()]
    for l in lines:
        name,num,appearance=l.split('|',2)
        rid=re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')
        outfit = {'Basketball':'basketball_jersey','American Football':'football_pads_jersey','Association Football':'soccer_kit','Baseball':'baseball_jersey','Ice Hockey':'hockey_jersey','Boxing & MMA':'combat_trunks','Track & Field':'track_singlet','Swimming':'swim_kit','Tennis':'tennis_kit','Gymnastics':'gymnastics_kit','Golf':'golf_polo','Cycling':'cycling_jersey','Motorsport':'racing_suit','Snow Sports':'winter_sport_kit','Cricket':'cricket_uniform','Other Sports':'specialty_kit'}[sport]
        rows.append(dict(id=rid, display_name=name, sport=sport, draft_uniform_context=appearance, uniform_type=outfit, jersey_number=num, number_type='jersey_or_race' if num else 'none_or_event_specific', appearance_verification='NEEDS_REVIEW', rating_verification='NOT_SCORED', perks_verification='NOT_ASSIGNED', rights_review='PENDING'))
counts=Counter(r['sport'] for r in rows)
print('sport counts',counts, 'total',len(rows))
ids=Counter(r['id'] for r in rows)
print('duplicate IDs',[x for x,c in ids.items() if c>1]); print('duplicate names',[x for x,c in Counter(r['display_name'] for r in rows).items() if c>1])
assert len(rows)==250, 'Incorrect count'
assert not [x for x,c in ids.items() if c>1]
with open(P/'roster_250_candidate_index.csv','w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
with open(P/'roster_250_candidate_index.json','w',encoding='utf-8') as f: json.dump(rows,f,indent=2,ensure_ascii=False)
