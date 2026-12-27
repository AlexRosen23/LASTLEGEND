"""Fictional cast for LAST LEGEND (v31).

Every athlete, mascot, club and league in the game is fictional. Names are generated deterministically, so the
same source entry always gets the same fictional name, and the game keeps its ratings, abilities and stats.

The lookup table (`data/fictional_cast_v31.json`) is keyed by a one-way hash of the source string, so the repo
holds no real names. Entries the table doesn't know yet (for example a player added to a team roster after
today) get a new generated name that avoids every name already in use.

Used by `tools/sync_active_rosters_v24.py`, which writes the daily team-roster snapshot the site loads.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import unicodedata

SALT = "last-legend-fictional-cast-v31"
TABLE_PATH = pathlib.Path(__file__).resolve().parents[1] / "data" / "fictional_cast_v31.json"

# Internal league codes. The site shows these instead of real league names.
LEAGUES = {"NBA": "HBL", "NFL": "GFL", "MLB": "DBL", "NHL": "FHL", "WNBA": "HBLW"}
LEAGUE_LABELS = {
    "HBL": "Hardwood Basketball League",
    "GFL": "Gridiron Football League",
    "DBL": "Diamond Baseball League",
    "FHL": "Frost Hockey League",
    "HBLW": "Hardwood Basketball League (W)",
}

FIRST = """Aldric Ambrose Anson Ardell Arlo Asher Auden Barrett Beckett Bram Brennan Brooks Callum Cassius Cedric
Corbin Cormac Dashiell Davin Declan Dorian Easton Elric Emmett Evander Ezra Fenwick Finnian Gideon Graham Griffin
Hollis Holt Idris Ivo Jarrah Jensen Joaquin Jonah Jory Kai Keaton Kellan Kieran Lachlan Landry Leander Lennox Linus
Lorcan Lucan Magnus Malcolm Marek Matthias Merritt Milo Nash Niall Nolan Oakley Orrin Osric Pascal Perrin Quentin
Quillon Rafferty Reid Remy Rhett Roarke Rowan Sawyer Silas Soren Stellan Tavish Teodor Thaddeus Tobiah Torin Tristan
Ulric Vaughn Wade Wilder Wren Xander Yannick Zane Adaeze Alani Amara Anouk Aria Avalon Brielle Calla Cerys Dalia
Delphine Eira Elodie Emeric Esme Farah Freya Galen Greer Hadley Imara Ines Isolde Jessa Juno Kaia Keira Kestrel
Lark Leona Liora Lyra Maren Marisol Neve Noa Odessa Oriel Paloma Petra Quinn Rhea Saoirse Selah Seren Sloane Talia
Tamsin Thea Una Vesper Willa Xiomara Yara Zadie Bayo Chidi Dario Emeka Femi Haru Ikaika Jun Kofi Lio Mateo Nico
Obi Paulo Ren Santi Taro Tomas Ugo Yuki Zeke Anders Bastian Cillian Dax Eamon Florian Hagen Ilan Jasper Kasimir""".split()

SURNAME_A = """Ash Bel Brack Cal Corr Dra Dun Elling Ever Fal Fen Gar Grim Hal Hart Ingle Jas Kel Kess Lar Lind Mar
Mor Nor Orl Pell Pen Quill Rad Ros Sel Stan Tal Thorn Ulm Vance Wes Wick Yar Zell Aber Bran Cress Dal Esk Frey Gale
Hollin Ives Jor Kirk Lom Mab Nev Oak Pry Quen Rook Sable Tre Ux Vey Wolde""".split()
SURNAME_B = """ford wood by ton well mere ridge son ley wick holt man er ing ham more dale field stead combe ow ett ard
low ston worth gate brook croft hurst line mont ner ster vale den sby thorpe win""".split()

CITY_A = """Ash Bel Bran Brook Cal Cedar Clay Cold Crest Dun East Elm Fair Fall Fern Glen Gold Granite Green Hal
Haven High Iron Kings Lake Lan Marsh Mill North Oak Pine Port Red River Rock Salt Silver Stone Storm Sun West
Willow Wolf Amber Ember Frost Harbor Hollow Maple""".split()
CITY_B = """bridge brook burgh by cliff dale field ford gate haven holm hurst lake land marsh mere mont moor mouth
point port ridge shire side stead ton vale view well wick wood""".split()

NICKNAMES = """Albatrosses Anvils Archers Arrows Avalanche Banshees Barracudas Bison Blacksmiths Blizzards
Bowmen Breakers Buccaneers_ Bulldozers Caracals Cinders Comets_ Condors Corsairs Coyotes Crows
Cyclones_ Dragons Drakes Drifters Eclipse Embers Falconers Firebirds Foxhounds Frostbacks Gales Gargoyles Geysers
Glaciers Gryphons Harriers Hawkmoths Herons Highlanders Hornbills Huntsmen Ibexes Ironbacks Jackals Juggernauts
Kestrels Kodiaks Lancers Lanterns Leopards Longbows Lynxes_ Mammoths Mariners_ Marauders Mastodons Meteors
Minotaurs Monarchs Moose Narwhals Nighthawks Nomads Ospreys Otters Owls_ Paladins Pathfinders Pelicans_ Phoenixes
Pioneers Pumas Quakes Ramblers Redcaps Ridgebacks Riptide Rockets_ Rovers Sabres_ Salamanders Scorpions
Sentinels Sequoias Sharks_ Sirens Skyhawks Smelters Sparrowhawks Sphinxes Stags Stallions Stingrays Stormcrows
Summit Talons Tempest Thunderbirds Timberwolves_ Tortoises Tritons Typhoons Undertow Valkyries Vanguards Vipers
Voyagers Wardens Wasps Wildfire Wolverines_ Wranglers Wyverns Yetis Zephyrs Basilisks Bobcats_ Chargers_ Copperheads
Direwolves Emberhawks Flintlocks Foundry Grizzlies_ Halberds Ironclads Jaguarundis Keelbacks Lionfish Mustangs_
Nightjars Outriders Peregrines Quarrymen Rapids Sandpipers Shrikes Sledgehammers Steelheads Tidewaters Tundra
Vultures Waveriders Whalers_ Windjammers Alpenhorns Asteroids Aurochs Barnstormers Beacons Blackbirds Boatmen
Brigands Bristlecones Canyoneers Caribou Cartographers Catamounts Cliffhangers Clippers_ Cobras Coachmen Cormorants
Crossbows Dynamos Egrets Excavators Ferrymen Fireflies Flyers_ Foresters Gondoliers Grenadiers Hailstones
Hammerheads Harpooners Hellbenders Hurricanes_ Iceberg Inferno Jackrabbits Javelins Junebugs Kingfishers Kites
Lamplighters Lumberjacks Magpies Mavens Mesas Millers Miners_ Moonrakers Northwinds Oarsmen Orcas Palominos
Plainsmen Prospectors_ Pythons Quicksilver Rangefinders Rattlers Redwoods Riveters Roadrunners_
Sandstorms Sawtooths Scouts Shipwrights Silverbacks Skyliners Smokejumpers Snowhawks Squalls Starlings Steamers
Stonecutters Surveyors Swifts Tarpons Thrashers_ Tinkers Trailblazers Trawlers Tumbleweeds Vanguard Voltage
Warblers Watchmen Weavers Wildcatters Windmills Wolfhounds Woodsmen Zebras""".split()
# A trailing underscore marks a word some real club uses; those are never handed out.
NICKNAMES = [n for n in NICKNAMES if not n.endswith("_")]

MASCOT_FIRST = """Bramble Biscuit Cobble Dizzy Echo Fizz Gusto Hopper Jinx Kip Loopy Mango Nugget Pip Quirk Rumble
Scoot Sprocket Tumble Waffle Ziggy Bolt Cinder Doodle Flint Gizmo Honk Juniper Knuckles Lumen Moxie Noodle Pebble
Rascal Sizzle Thimble Whirl Yodel Zest Zap""".split()
MASCOT_THING = """Badger Bison Comet Crow Dragon Ferret Fox Gator Goat Hawk Llama Moose Narwhal Otter Owl Panda
Pelican Puffin Raccoon Ram Robot Shark Sloth Stag Toad Walrus Wombat Yak""".split()

HORSE_A = """Midnight Silver Copper Thunder Velvet Lucky Royal Golden Shadow Desert Northern Rapid""".split()
HORSE_B = """Lantern Ledger Comet Banner Arrow Harbor Ember Meadow Sonnet Compass Signal Echo""".split()

# Two-word nicknames, so "Boston Red Sox" splits into city "Boston" and nickname "Red Sox".
TWO_WORD_NICKNAMES = {
    "Red Sox", "White Sox", "Blue Jays", "Maple Leafs", "Golden Knights", "Blue Jackets", "Red Wings",
    "Trail Blazers", "Crimson Tide", "Tar Heels", "Blue Devils", "Yellow Jackets", "Sun Devils", "Red Raiders",
    "Nittany Lions", "Scarlet Knights", "Mean Green", "Green Wave", "Golden Hurricane", "Golden Bears",
    "Fighting Irish", "Demon Deacons", "Horned Frogs", "Golden Flashes", "Blue Raiders", "Blue Hens",
    "Black Knights", "Fighting Illini", "Golden Gophers", "Rainbow Warriors", "Mountain Hawks", "Ragin Cajuns",
}


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", str(text or ""))
    text = "".join(c for c in text if not unicodedata.combining(c)).casefold()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def key(kind: str, text: str) -> str:
    """One-way lookup key for a source string (never stored with the string)."""
    return hashlib.sha256(f"{SALT}|{kind}|{norm(text)}".encode()).hexdigest()[:20]


def _n(*parts) -> int:
    return int.from_bytes(hashlib.sha256("|".join(map(str, (SALT,) + parts)).encode()).digest()[:8], "big")


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", norm(text)).strip("-")


def split_team(name: str) -> tuple[str, str]:
    words = name.split()
    if len(words) >= 3 and " ".join(words[-2:]) in TWO_WORD_NICKNAMES:
        return " ".join(words[:-2]), " ".join(words[-2:])
    if len(words) >= 2:
        return " ".join(words[:-1]), words[-1]
    return "", name


class Cast:
    """The fictional cast table plus the generators that extend it."""

    def __init__(self, table: dict | None = None, forbidden=()):
        table = table or {}
        self.version = 31
        self.sections = {s: dict(table.get(s, {})) for s in ("people", "cities", "nicknames", "clubs", "mascots")}
        self.forbidden = {norm(x) for x in forbidden if x}
        self.used = {s: {norm(v) for v in self.sections[s].values()} for s in self.sections}

    @classmethod
    def load(cls, path: pathlib.Path = TABLE_PATH, forbidden=()):
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        return cls(data, forbidden)

    def to_json(self) -> dict:
        return {
            "version": self.version,
            "note": "LAST LEGEND fictional cast. Keys are one-way hashes of source strings; values are generated "
                    "fictional names. See tools/fictional_cast.py.",
            "leagues": LEAGUE_LABELS,
            **{s: dict(sorted(v.items())) for s, v in self.sections.items()},
        }

    def save(self, path: pathlib.Path = TABLE_PATH):
        path.write_text(json.dumps(self.to_json(), ensure_ascii=False, indent=0, sort_keys=False) + "\n", encoding="utf-8")

    def _pick(self, section: str, source: str, make) -> str:
        k = key(section, source)
        if k in self.sections[section]:
            return self.sections[section][k]
        for attempt in range(2_000):
            candidate = make(attempt)
            c = norm(candidate)
            if c and c not in self.used[section] and c not in self.forbidden:
                self.sections[section][k] = candidate
                self.used[section].add(c)
                return candidate
        raise RuntimeError(f"no free {section} name")

    def person(self, real: str) -> str:
        def make(i):
            first = FIRST[_n("first", norm(real), i) % len(FIRST)]
            last = SURNAME_A[_n("sa", norm(real), i) % len(SURNAME_A)] + SURNAME_B[_n("sb", norm(real), i) % len(SURNAME_B)]
            return f"{first} {last}"
        return self._pick("people", real, make)

    def horse(self, real: str) -> str:
        def make(i):
            return HORSE_A[_n("ha", norm(real), i) % len(HORSE_A)] + " " + HORSE_B[_n("hb", norm(real), i) % len(HORSE_B)]
        return self._pick("people", real, make)

    def city(self, real: str) -> str:
        if not real:
            return ""
        def make(i):
            return CITY_A[_n("ca", norm(real), i) % len(CITY_A)] + CITY_B[_n("cb", norm(real), i) % len(CITY_B)]
        return self._pick("cities", real, make)

    def nickname(self, real: str) -> str:
        def make(i):
            return NICKNAMES[_n("nick", norm(real), i) % len(NICKNAMES)]
        try:
            return self._pick("nicknames", real, make)
        except RuntimeError:  # every nickname taken: reuse one (the city still tells clubs apart)
            pick = make(0)
            self.sections["nicknames"][key("nicknames", real)] = pick
            return pick

    def team(self, real: str) -> str:
        """A real club name ("Chicago Bulls", "Indiana Hoosiers 2025") -> a fictional club name."""
        m = re.match(r"^(.*?)(\s+\d{4}(?:[-–]\d{2,4})?)?$", real.strip())
        base, year = m.group(1), m.group(2) or ""
        city, nick = split_team(base)
        if not city:
            return self.nickname(nick) + year
        return f"{self.city(city)} {self.nickname(nick)}{year}"

    def club(self, real: str) -> str:
        """A one-word or atomic club name (soccer clubs and similar) -> a fictional club."""
        def make(i):
            suffix = ["Athletic", "Rovers", "Wanderers", "Albion", "Harriers", "Town", "City FC", "Sporting"][_n("cs", norm(real), i) % 8]
            town = CITY_A[_n("cca", norm(real), i) % len(CITY_A)] + CITY_B[_n("ccb", norm(real), i) % len(CITY_B)]
            return f"{town} {suffix}"
        return self._pick("clubs", real, make)

    def mascot(self, real: str) -> str:
        def make(i):
            return MASCOT_FIRST[_n("mf", norm(real), i) % len(MASCOT_FIRST)] + " the " + MASCOT_THING[_n("mt", norm(real), i) % len(MASCOT_THING)]
        return self._pick("mascots", real, make)

    def abbr(self, fictional_team: str, taken: set) -> str:
        letters = re.sub(r"[^A-Z]", "", fictional_team.upper())
        words = fictional_team.split()
        options = [(words[0][:2] + words[-1][:1]).upper(), letters[:3]] + [
            (words[0][:1] + words[-1][:1] + c).upper() for c in "ABCDEFGHJKLMNPRSTVWXYZ"
        ]
        for option in options:
            if len(option) == 3 and option not in taken:
                taken.add(option)
                return option
        raise RuntimeError("no free abbreviation")

    @staticmethod
    def jersey(source_id: str, sport: str = "") -> str:
        top = 100 if sport != "hockey" else 99
        return str(_n("jersey", source_id) % top)


def fictionalize_snapshot(snapshot: dict, cast: Cast) -> dict:
    """Turn a captured team-roster snapshot into the fictional league the site loads.

    Keeps the structure, team sizes, positions, statuses, heights and weights. Replaces every person, club,
    abbreviation and jersey number, renames the leagues, and drops source links.
    """
    out = {k: v for k, v in snapshot.items() if k != "leagues"}
    out["provider"] = "LAST LEGEND fictional leagues (generated)"
    out["definition"] = ("Fictional players on fictional clubs. Club sizes, positions, heights and weights follow "
                         "public team-roster data; every name, club, number and rating is invented.")
    out["leagues"] = {}
    for real_code, league in snapshot.get("leagues", {}).items():
        code = LEAGUES.get(real_code, real_code)
        sport = {"FHL": "hockey"}.get(code, "")
        team_map, abbrs = {}, set()
        for t in league.get("teams", []):
            name = cast.team(t["name"])
            team_map[str(t["id"])] = (name, cast.abbr(name, abbrs))
        teams = [{"id": str(t["id"]), "name": team_map[str(t["id"])][0], "abbr": team_map[str(t["id"])][1],
                  "rosterCount": t.get("rosterCount")} for t in league.get("teams", [])]
        players = []
        for p in league.get("players", []):
            memberships = []
            for m in p.get("memberships", []):
                name, abbr = team_map.get(str(m.get("teamId")), (cast.team(m.get("team") or "Free Agents"), None))
                row = {k: v for k, v in m.items() if k not in ("url", "team", "abbr", "jersey", "jerseySource")}
                row.update(team=name, abbr=abbr)
                if m.get("jersey") is not None:
                    row["jersey"] = Cast.jersey(f"{real_code}:{p.get('id')}", sport)
                    row["jerseySource"] = "generated"
                memberships.append(row)
            players.append({"id": str(p["id"]), "name": cast.person(p["name"]), "memberships": memberships})
        players.sort(key=lambda p: (p["name"].casefold(), p["id"]))
        teams.sort(key=lambda t: t["name"])
        lg = {k: v for k, v in league.items() if k not in ("teams", "players", "sourceTemplate")}
        lg.update(teams=teams, players=players)
        out["leagues"][code] = lg
    return out


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Fictionalize a captured team-roster snapshot.")
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("--update-table", action="store_true", help="save new names to data/fictional_cast_v31.json")
    args = parser.parse_args()
    raw = json.loads(pathlib.Path(args.source).read_text(encoding="utf-8"))
    real = [p["name"] for lg in raw.get("leagues", {}).values() for p in lg.get("players", [])]
    cast = Cast.load(forbidden=real)
    result = fictionalize_snapshot(raw, cast)
    pathlib.Path(args.output).write_text(json.dumps(result, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    if args.update_table:
        cast.save()
    print("fictional snapshot:", {k: (v.get("teamCount"), len(v["players"])) for k, v in result["leagues"].items()})
