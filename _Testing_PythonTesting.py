'''
This is a scratch file for random testing

Created 08/09/2025 by Noah Cameron
'''


import json
import yahoo_fantasy_api as yfa
from pathlib import Path
from yfpy.query import YahooFantasySportsQuery
from yahoo_oauth import OAuth2
import datetime


#print(str(['Name1', 'Name2']))
#print(json.dumps(['Name1', 'Name2']))

'''
Testing writing to sheets and reading
'''
if False: 

    import gspread
    import pandas as pd
    from oauth2client.service_account import ServiceAccountCredentials

    def update_droppable_from_sheets(lg_manager):
        """
        Sync the 'droppable' status from the Google Sheet to the SQL database
        for a single league/game managed by lg_manager.
        """
        import pandas as pd
        import gspread
        from oauth2client.service_account import ServiceAccountCredentials
        import psycopg2
        from config import config  # your DB connection params

        # --- Connect to PostgreSQL ---
        params = config()
        print("Connecting to the postgreSQL database ...")
        connection = psycopg2.connect(**params)
        cur = connection.cursor()

        # --- Google Sheets setup ---
        scope = ["https://spreadsheets.google.com/feeds",
                "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name("fantasyService.json", scope)
        client = gspread.authorize(creds)

        # Hard-coded sheet & tab
        sheet = client.open("FantasyApp").worksheet("v_dashboard_myteam")

        # Read sheet into DataFrame
        data = sheet.get_all_values()
        df = pd.DataFrame(data[1:], columns=data[0])

        # Normalize droppable column to boolean
        df['droppable'] = df['droppable'].astype(str).str.upper().isin(['TRUE', '1', 'YES'])

        # Filter sheet to only rows for this league and game
        df = df[
            (df['fantasyleagueid'].astype(int) == lg_manager.league_id) &
            (df['gameid'].astype(int) == lg_manager.game_id)
        ]

        # Loop through filtered rows
        for _, row in df.iterrows():
            player_id = int(row['playerid'])
            fantasyteam_id = int(row['fantasyteamid'])
            droppable_new = row['droppable']

            # Get current droppable from DB
            cur.execute(
                """
                SELECT droppable
                FROM playerFantasyTeams
                WHERE playerid = %s
                AND fantasyteamid = %s
                AND fantasyleagueid = %s
                AND gameid = %s;
                """,
                (player_id, fantasyteam_id, lg_manager.league_id, lg_manager.game_id)
            )
            result = cur.fetchone()
            if result is None:
                # Row does not exist in DB — optionally insert or skip
                continue

            droppable_current = result[0]

            # Update only if there’s a change
            if droppable_current != droppable_new:
                cur.execute(
                    """
                    UPDATE playerFantasyTeams
                    SET droppable = %s
                    WHERE playerid = %s
                    AND fantasyteamid = %s
                    AND fantasyleagueid = %s
                    AND gameid = %s;
                    """,
                    (droppable_new, player_id, fantasyteam_id, lg_manager.league_id, lg_manager.game_id)
                )

        connection.commit()
        cur.close()
        connection.close()
        print(f"Droppable flags updated for league {lg_manager.league_id}, game {lg_manager.game_id}")

        print("Run")
        update_droppable_from_sheets(conn)
    input("...")
    ...

if True:
    #Static values
    # Differing from main branch - IDs for Victor's Leagues
    leagueName = "Victor's League"
    LID_global = '13543'
    GID_global = '465'
    leagueType = 'nhl'
    managerEmail = 'noah7cameron@gmail.com'
    pickupsPerWeek = 5

    token = {
        "access_token": "5TTAQzOY4BstsU4uyOvt01FsNnlFHRem4kUrYkzvxgK4ZBdEtJmcnpgBXUFy4QLwOobdjv69XrFYo_hDET5Za61Fx11jfKXUDFFWQVB8mQBXEbGJnSeDEdGHNN7_CITM0b0EGfsWfgHmiDt40AGNW6W9LJCA0ZH.0DoPlxsmJe8y.lQ.KvkfNt_vbSxyUHKnDfE7myAKREBH7RIWWBukuDCcBOuccWm9RIr4kdal7m2J.QZA2ZsHaKyMZ28wO7EHgbMzR9xnDGBHD29B9q7JfDTvZPCnky4QHFN35Dh26R1ZooitTwxSKre5737wbXSQZVHZlELCjq.izmIbrMDa7r9PeQkRl7.46tUJ2hNnZ4hY9TdZXNmGikcdBPpkPPXReeHPky3BvCM4iZFmF_uTEPplEWiZK4xLvtLdcd9lSH3hYftNTB5.BBZ0XQbf5xJrUIdt83b261_s9UY1kmcjMKwWl96BdRwuAbbmBiP1JdPs.k0HUvQ8sFU9Lb83Agy_peWCBZPruhXut880Ve00_mzgzom3B1tiCeZ8Z8Jx4E49Eq0YjJvtsc8GPLTgSCA_LMcibflN7ig8aRYhfJPPgSyFEGiBMC1ZXtoHzDvjZq5J8ADqMsRI7tisILgmOmOGCG9.qa6ai4366FWt2L7uYSqnzg_vdxFMhLNfLgZcHOYpH6b2LF9NGa5M0IxLmiZ2yC23.uqwRaNqNX_0_PQ_lzbVnheQ1I_cUbH_XiDG3lSO1Ga2_iyDtXwD2XYSl51g3hz02ISyWsm_GJ6F4vq6O1M0nDtlhxliMydaMzc0WSSEh3859Y0yRtySMNc6T5TjbYQmErhmCkRWte.Iu8.ZT3M9xVeYForvHLL0BGIR0gyu42j9sLAGFrrIVzmr7Xv1VPFi2cr16T4W0CvTOM0zHmtOZlNOXIf4Nzg9MG3Rzqkd78BhbAoabTT3hldkpeDnH3J6fMZdVRFXagNefa7vepwrVdjafYVYJF5o9rtchbLel1iT8JTeW2IN2soQ_vq.__Afq9.KNmefBfYPPG8-",
        "consumer_key": "dj0yJmk9TjVWdGl0S1NhUjNIJmQ9WVdrOVV6UnJiMFpETVVVbWNHbzlNQT09JnM9Y29uc3VtZXJzZWNyZXQmc3Y9MCZ4PTI3",
        "consumer_secret": "7640b20c851a1649cea00324ec1ded82678c7728",
        "guid": 'null',
        "refresh_token": "APzqtmXecF0V2O1CzJRcBMhvo4ED~000~CLzN1uXjZZLdb0DONo3arSSoJVvVHetXGXA-",
        "token_time": 1730564514.860017,
        "token_type": "bearer"
    }

    #Connect to yahoo api
    #can run up to here and then it will open a yahoo window with our access code
    #this also automatically populated our oauth2.json with access token and refresh token
    sc = OAuth2(None, None, from_file='oauth2.json')
    #get game object
    gm = yfa.Game(sc, 'nhl')
    leagues = gm.league_ids()
    print(leagues)
    #im in multiple leagues but current hockey is 427.l.59666
    #get league object
    #this is 2023-2024

    #lg = gm.to_league('427.l.59666')
    #lg = gm.to_league('453.l.61156')
    #lg = gm.to_league('411.l.59666')
    #lg = gm.to_league('465.l.4339')
    lg = gm.to_league('465.l.129743') # Grinders

    #465 - NHL 2025-2026
    #lg = gm.to_league(GID_global + '.l.' + LID_global) # - victors

    #get team key
    teamkey = lg.team_key()
    #print(teamkey)
    #get team object
    team=lg.to_team(teamkey)
    #get team roster
    roster = team.roster()
    #print(roster)

    #cd = datetime.date(2025, 10, 7)
    #plyrs = [{'player_id': 7936, 'selected_position': 'BN'}]
    #team.change_positions(cd, plyrs)
    #input("...")

    #print(lg.stat_categories())
    #print(lg.free_agents('D'))
    #print(lg.waivers())
    #input("...")
    #print(team.roster())

    fa = lg.free_agents('G')
    

    for player in fa:
        print(player['name'])
        print(player)
    
    
    #input("... make pickup next ...")
    #team.add_and_drop_players(6386, 8527)

    input("...")

    #Query all stats
    if False:
        sc = OAuth2(None, None, from_file='oauth2.json')
        print("Connect to API - new loop")

        import api_manager
        currentLeagueManager = api_manager.LeagueManager(sc, 'nhl', GID_global, LID_global, 'oauth2.json')

        # Load the JSON from file - try to switch for it to be from lg manager instead
        with open(currentLeagueManager.token_file, "r") as f:
            token_data = json.load(f)

        # Pass the token data directly
        query = YahooFantasySportsQuery(
            league_id=LID_global,
            game_code='nhl',
            game_id=GID_global,  
            yahoo_access_token_json=token_data
        )

        playertest = query.get_player_stats_for_season(f"{GID_global}.p.{7593}", False)
        print(playertest)
        print(playertest.headshot.url)
        input("...")

    for player in roster:
        print(player['name'])

    #teams = lg.teams()
    #print(teams.keys())
    #print("\n PLAYER STATS \n")
    #print(lg.player_stats([5776], 'season'))
    #print(lg.player_stats([5776], 'season', season = 2024))

    print("\n\n")
    print(lg.week_date_range(1))

    # Print how many pickups used this week ----------------

    #token_path = Path("C:/Users/Noah/Desktop/Code/SQLTutorial/oauth2.json")
    #with open(token_path, 'r') as f:
    #    token_data = json.load(f)

    sc = OAuth2(None, None, from_file='oauth2.json')

    # Grab the JSON directly from the file that OAuth2 uses
    with open('oauth2.json', 'r') as f:
        token_data = json.load(f)

    query = YahooFantasySportsQuery(
        league_id=LID_global,
        game_code="nhl",
        yahoo_access_token_json=token_data
        #oauth = sc
    )

    result = query.get_team_matchups(4)
    '''
    for matchup in result:
        #loop through teams until we get to my team. find number of pickups used
        for team in matchup.teams:
            print(team.team_id)
            input("PRINT TEAM")
    '''

    result = query.get_league_standings()
    print("\n PRINT \n")
    print(type(result.teams))
    for team in result.teams:
        print(team.managers[0].email)
        #print(team)
        #if team['team'].managers['manager'].email == managerEmail:
        if team.managers[0].email == managerEmail:
            print(str(team.roster_adds.value) + " adds used during " + team.roster_adds.coverage_type + " " + str(team.roster_adds.coverage_value))
            #print(team.roster_adds.value)
    #test another teams key

    result = query.get_team_matchups(9)
    print("get lg scoreboard:")
    print(result)
    print("\n\n\n")
    #Manager IDs
    for team in result[0].teams:
        for mngr in team.managers:
            print("Manager ID: ", mngr.manager_id)
        #Pickups used
        print("Pickups Used: ", team.roster_adds.value)
    #Start and enddates
    print(result[0].week_start)
    print(result[0].week_end)
    print(result[1].week_start)
    print(result[1].week_end)
    print(result[2].week_start)
    print(result[2].week_end)
    #Pickups left
    #print(result[0].teams)

    #------------------------------------------------------------------------

    #print(lg.teams().keys())

    if True:
        #Test team details
        team=lg.to_team('465.l.56399.t.6')
        #get team roster
        roster = team.roster()
        print(roster)

        teamdet = team.details()
        print("\n\n\n")
        print(teamdet)
        print("League ID: ", lg)
        print("Team ID: ", teamdet['team_id'])
        print("Team Name: ", teamdet['name'])
        print("Team Manager Email: ", teamdet['managers'][0]['manager']['email'])

        print('\n\n')
        #print(lg.player_details(8279)[0]['editorial_team_abbr'])
        input("...")

    '''
    import requests
    from xml.etree import ElementTree as ET

    league_key = "427.l.59666"
    token = "wJCHXY6Y4BvLvmL43vXtfAKmw4QQ4pghWnwrATWxVeTHUGOFsXIDdPkHi28x0jjhWJEffL5hhxr0DRjziXbAfkWc4njvggSyOICfITIH3PChS88AxL.M8konBqegpgP5kKNvFeubVCzidCOZ5XgNKPA_XGRsvLInexD6RFzatrB8fYo_gA2Njtv5V4ny7WkiGyL27gyc6h7eBgqaxFJ5Z73T_PBZgqo9EgoHONFM.RkTTHIVuvciEIfUK9kvQoptY.y5sqQMOo6GFSlEw7RTvsYVNfpDVHU1aQbVah0TTb4Mtmk8bKtyw7naAOAvi2_q0LZBL.nIfKgdYQoaF0uywNXhzeve8QfBa5ib5T8EIO2_9NELAIp.TkPZrmqQxaJsK8ymp6tbkTAw.kOR59BLXhJHcfU4ZugNLMw4ai_Acpzvyue9KrkSWmLeUP5MtjID8NscvZ6N9Rl0BQxwYOP_sZ_1G1lTYSsBuvHvpca4_uFDbnNh37_r8QDACAa6ibUUtmde.SjzY.aiirSxp76y.Ard5BfipbSTmOaLcHJ0Zv747C4OB1y5NUi5mvIz8ooEeTVECGkS7PLWJfxHLimnmEygfA6D7Sg9rc4kFrEnaIccqaM_0tHOnDkr.4vkEJ7Y6Yi3eAh6wokj3STZci1Fff9nceScCkWrLDqKQM.CqxFL8UYAVwt.aHvBGvXlcC8WxZ0n7RCzPBEFNqJBTTDGtRG4fpbm0ht9zJbXJbEH1FswHEvdA8RM1uMWtDnv0saSpbkQZscAeFfMRqWywLpMH9UYSTxiGvNlEBq...RT.WkniCC2KT3J._fzwJVDkauY8ArZ3C.T.AOx_Mo5ZBtYlu2Ezt1.wzoY61s6zJFPn3BY_2Vedtq6DEVvInaBlpcTBLzxmT2fGTk0LDB6WIHes73zDlV4E8iDt5ffPWZZbC.QZ64tPqQ6wXbfEWJ4pCbphS_Y.UFK5eIX8A05ouc_VBfLLQ8Pg8AO50Unr_nAjFy4VrysnvNV0JUDLi37NRSGLlZLdHX_Avfmveu9xQ--"
    headers = {"Authorization": f"Bearer {token}"}

    players = []
    start = 0

    while True:
        url = f"https://fantasysports.yahooapis.com/fantasy/v2/league/{league_key}/players;position=C;start={start}"
        r = requests.get(url, headers=headers)
        root = ET.fromstring(r.content)

        for player in root.findall(".//player"):
            name = player.findtext(".//full")
            team_abbr = player.findtext(".//editorial_team_abbr")
            players.append((name, team_abbr))

        count = len(root.findall(".//player"))
        if count < 25:  # Yahoo pages at 25 players
            break
        start += 25

    print(players)

    '''
    '''
    with open(path, 'r') as f:
        contents = f.read()
        print(f"File length: {len(contents)} characters")
        print(f"First 100 chars:\n{contents[:100]}")

        data = json.loads(contents)  # or json.load(f)
        print(data)
        

    ##this one is working
    token_path = Path("C:/Users/Noah/Desktop/Code/SQLTutorial/oauth2.json")
    with open(token_path, 'r') as f:
        token_data = json.load(f)

    query = YahooFantasySportsQuery(
        league_id=LID_global,
        game_code="nhl",
        yahoo_access_token_json=token_data
    )

    #get stat for a specific date
    #query = YahooFantasySportsQuery(league_id=LID_global, game_code="nhl", yahoo_access_token_json="C:/Users/Noah/Desktop/Code/FantasyQuietDays_CombinedLeagues/FantasyQuietDays/token.json")
    #player = query.get_player_stats_by_date(GID_global + f".p.{6395}", "2025-03-30")
    #print(player)

    #player_stats = query.get_player_stats_for_season(GID_global + f".p.{6395}")
    #print(player_stats)

    #Use YahooFantasySportsQuery to get stats + join to teams
    #query = YahooFantasySportsQuery(Path('C:/Users/Noah/Desktop/Code/FantasyQuietDays'), league_id=59666, game_code="nhl")
    '''

    '''
    print("try query")
    # Load the JSON from file
    with open(Path("C:/Users/Noah/Desktop/Code/SQLTutorial/oauth2.json"), "r") as f:
        token_data = json.load(f)
        '''
    # Pass the token data directly
    query = YahooFantasySportsQuery(
        league_id=59666,
        game_code="nhl",
        game_id=427,  
        yahoo_access_token_json=token_data
    )

    curr_player_q = query.get_player_stats_for_season(f"{427}.p.{4685}", False) 
    curr_player_q = query.get_league_scoreboard_by_week(1) 
    curr_player_q = query.get_league_matchups_by_week(1) 

    curr_player_q = query.get_player_stats_for_season(f"{427}.p.{4685}", False) 

    #FIND STAT ID
    print(curr_player_q.player_stats.stats)
    input("... player stats find ppa ...")

    #   - only seems to show final score ie 8-3 not score by each catgory
    #curr_player_q = query.get_team_stats_by_week(1, 1) 
    #curr_player_q = query.get_player_stats_for_season(5776, False) 
    print("\n\n\n")
    #print(curr_player_q)

    #print(curr_player_q.player_stats.season)
    #print(curr_player_q.player_stats.stats[0].stat_id)
    #print(curr_player_q.player_stats.stats[0].value)
    #print(curr_player_q)

    ##THIS SECTION WORKING FOR PULLING MATCHUP STATS

    league_key = "465.l.13543"
    team_number = 1
    week = 1

    team_key = f"{league_key}.t.{team_number}"

    team_stats = query.query(
        f"https://fantasysports.yahooapis.com/fantasy/v2/team/{team_key}/stats;type=week;week={week}",
        ["team", "team_stats", "stats"]
    )
    #this works 
    print(team_stats)

    # Suppose team_stats_list is your returned list
    first_stat = team_stats[0]

    # Access id and value
    print(first_stat.stat_id)  # 1
    print(first_stat.value)    # 12.0

    '''
    from yahoo_oauth import OAuth2
    print(dir(OAuth2))
    #OAuth2.refresh_access_token()

    #for player in lg.free_agents("P"):
    #            #Add player/update name
    #            print(player['player_id'], player['name'])

    print(lg.player_stats([5776], 'season')[0]['G'])
    print(lg.player_stats([5776], 'season'))
    print("\n")
    print(lg.ownership([5776]))

    endtime = datetime.datetime.now()
    print("Completed at:", endtime.strftime("%Y-%m-%d %H:%M:%S"))
    '''