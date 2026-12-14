INTEGER_COLUMNS = [
    "minutes", "pts",
    "2pa", "2pm",
    "3pa", "3pm",
    "fta", "ftm",
    "fga", "fgm",
    "ast", "ast2p", "ast3p", "astfd",
    "orb", "drb", "trb",
    "tov", "stl", "blk", "blka",
    "pf", "pfd", "dunk",
    "balance", "starter", "local", "win"
]

FLOAT_COLUMNS = [
    "fg", "efg", "ts", "tsa",
    "ftr", "pps", "ppt1", "ppt2",
    "ppt3", "eff_spanish"
]

STRING_COLUMNS = [
    "match_feb_id",
    "team_feb_id",
    "player_feb_id",
    "competition_feb_id",
    "season_id",
    "player_number"
]

KEY_COLUMNS = [
    "match_feb_id",
    "team_feb_id",
    "player_feb_id"
]

ZONE_COLUMNS = [
    "interior_attempted",
    "interior_made",
    "midrange_attempted",
    "midrange_made"
]

COURT_REGIONS = [
    "pc", "pl", "pr",
    "mbl", "mbr", "mel", "mer",
    "c3l", "c3r", "ce3l", "ce3r",
    "e3l", "e3r"
]

REGION_COLUMNS = [
    f"rc_{region}_{stat}"
    for region in COURT_REGIONS
    for stat in ["made", "attempted"]
]

INTEGER_COLUMNS += REGION_COLUMNS