'''
This python program will run nightly and does:

    - Update fantasy teams info
    - Update fantasy ownership
    - Push views from SQL to google sheets

Runtime based on current number of teams/leagues
~1 Hour 36 Mins
Currently scheduled to run 10:15AM - 11:50PM 

Created 08/10/2025 by Noah Cameron
'''

import _Update_Functions
import _Config_LeagueDetails
from yahoo_oauth import OAuth2
import yahoo_fantasy_api as yfa
import api_manager
import datetime
import traceback
from config import config
import psycopg2
import json

# Record start time
print("Start")
currentYear = 2025
starttime = datetime.datetime.now()
run = 1
email_body = "Update Fantasy Ownership Nightly\n"

#This part to establish connection
connection = None
params = config()
#print("Connecting to the postgreSQL database ...")
connection = psycopg2.connect(**params)
#Create cursor
crsr = connection.cursor()

query = """
SELECT 
    ft.fantasyteamid,
    ft.fantasyteamname,
    ft.fantasymanageremail,
    ft.fantasyteamyahooid,
    ft.determinepickups,
    ft.automatepickups,
    ft.startactiveroster,
    fl.fantasyleaguename,
    fl.pickupsperweek,
    fl.positions,
    fl.statcategories,
    fl.leaguetype,
    ft.gameid,
    ft.fantasyleagueid,
    fl.pickupdelay
FROM fantasyteams ft
INNER JOIN fantasyleagues fl 
    ON ft.fantasyleagueid = fl.fantasyleagueid
    AND ft.gameid = fl.gameid
WHERE ft.fantasymanageremail IS NOT NULL
  AND ft.fantasymanageremail <> ''
"""

crsr.execute(query)
results = crsr.fetchall()

#Track leagues so we don't duplicate
completedLeagueIDs = []

# Loop through each team
for row in results:
    fantasyteamid       = row[0]
    fantasyteamname     = row[1]
    fantasymanageremail = row[2]
    fantasyteamyahooid  = row[3]
    determinepickups    = row[4]
    automatepickups     = row[5]
    startactiveroster   = row[6]
    fantasyleaguename   = row[7]
    pickupsperweek      = row[8]
    positions           = row[9]
    positions = json.loads(positions)
    statcategories      = row[10]
    statcategories = json.loads(statcategories)
    leaguetype          = row[11]
    gameid              = row[12]
    fantasyleagueid     = row[13]
    pickupdelay         = row[14]

    #If none are selected we can go to next loop - dont need this league
    if not startactiveroster and not determinepickups and not automatepickups:
        continue
    #if we've already done this league, skip
    if fantasyleagueid in completedLeagueIDs:
        continue
    #if we haven't add it to leagues done
    else: 
        completedLeagueIDs.append(fantasyleagueid)

    #if league_name != "Legumes League 2025":
    #    continue
    print(fantasyleaguename)
    print("Run: ", run)

    #Connect to yahoo api - moved this into loop - hopefully resolve issues occuring in 2nd/3rd runs
    #this also automatically populated our oauth2.json with access token and refresh token
    sc = OAuth2(None, None, from_file='oauth2.json')
    print("Connect to API - new loop")

    currentLeagueManager = api_manager.LeagueManager(sc, leaguetype, gameid, fantasyleagueid, 'oauth2.json')
    print("Connected to league game id: ", currentLeagueManager.game_id, " league id: ", currentLeagueManager.league_id)

    #Update all fantasy teams
    #   -did any teams change name
    #   -commented now for over summer as no changes will occur until new leagues
    """
    try:
        _Update_Functions.update_all_fantasy_teams_info(currentLeagueManager)
        email_body += "\tSuccessfully updated all fantasy teams info\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update all fantasy teams info", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\t\tFailed to update all fantasy teams info\n"

    #Update all fantasy weeks (start and end date of week + pickups left) for any team that has determine pickups on:
    try:
        _Update_Functions.update_all_fantasyteamweeks(currentLeagueManager)
        email_body += "\tSuccessfully updated all fantasy team weeks\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update all fantasy team weeks", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\t\tFailed to update all fantasy team weeks\n"
    
    #Update fantasy rosters  
    #   - which players are on which team for this league 
    try:
        _Update_Functions.update_all_player_fantasy_teams(currentLeagueManager)
        email_body += "\tSuccessfully updated all player fantasy teams\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update all player fantasy teams", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\t\tFailed to update all player fantasy teams\n"

    #Update droppable from sheets  
    #   - Update if user changed droppable on sheets 
    #   - Sheets -> SQL
    try:
        _Update_Functions.update_droppable_from_sheets(currentLeagueManager)
        email_body += "\tSuccessfully updated droppable players from sheets\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update droppable players from sheets", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\t\tFailed to update droppable players from sheets\n"
    run = run + 1
    email_body += "Finished league: " + fantasyleaguename + "\n\n"
    """
update_sheets = True
if update_sheets:
    #Update spreadsheet - Overwrite sheet 'v_dashboard_myteam' with updates after pickups last night
    #   - Writing so that we can unlock editing on the sheets after ownerships are updated.
    #   - SQL -> Sheets
    try:
        _Update_Functions.overwrite_myteamsheet_from_sql()
        email_body += "\nSuccessfully overwrote google sheets 'v_dashboard_myteam'\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update google sheets 'v_dashboard_myteam'", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\nFailed to update google sheets 'v_dashboard_myteam'\n"

    #Update spreadsheet, same as above but for goalies
    try:
        _Update_Functions.overwrite_sheet_from_view('v_dashboard_myteam_goalies', 'v_dashboard_myteam_goalies')
        email_body += "\nSuccessfully overwrote google sheets 'v_dashboard_myteam_goalies'\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update google sheets 'v_dashboard_myteam_goalies'", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\nFailed to update google sheets 'v_dashboard_myteam_goalies'\n"

    #Update spreadsheet with latest matchup predictions
    try:
        _Update_Functions.overwrite_sheet_from_view('v_fantasyweekspredictions_latest', 'v_fantasyweekspredictions_latest')
        email_body += "\nSuccessfully overwrote google sheets 'v_fantasyweekspredictions_latest'\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update google sheets 'v_fantasyweekspredictions_latest'", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\nFailed to update google sheets 'v_fantasyweekspredictions_latest'\n"

    #Update spreadsheet with latest pickup recommendations
    try:
        _Update_Functions.overwrite_sheet_from_view('v_pickups_latest', 'v_pickups_latest')
        email_body += "\nSuccessfully overwrote google sheets 'v_pickups_latest'\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update google sheets 'v_pickups_latest'", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\nFailed to update google sheets 'v_pickups_latest'\n"

    #Update spreadsheet with latest league settings
    try:
        _Update_Functions.overwrite_sheet_from_view('v_league_settings', 'v_league_settings')
        email_body += "\nSuccessfully overwrote google sheets 'v_league_settings'\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update google sheets 'v_league_settings'", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\nFailed to update google sheets 'v_league_settings'\n"

    #Update spreadsheet with latest league settings
    try:
        _Update_Functions.overwrite_sheet_from_view('v_lineups_latest', 'v_lineups_latest')
        email_body += "\nSuccessfully overwrote google sheets 'v_lineups_latest'\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update google sheets 'v_lineups_latest'", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\nFailed to update google sheets 'v_lineups_latest'\n"

    #Update spreadsheet with latest teams weekly schedule
    try:
        _Update_Functions.overwrite_sheet_from_view('v_fantasyteams_gamesbydate_latestweek', 'v_fantasyteams_gamesbydate_latestweek')
        email_body += "\nSuccessfully overwrote google sheets 'v_fantasyteams_gamesbydate_latestweek'\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update google sheets 'v_fantasyteams_gamesbydate_latestweek'", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\nFailed to update google sheets 'v_fantasyteams_gamesbydate_latestweek'\n"

    #Update spreadsheet with latest teams on quiet days
    try:
        _Update_Functions.overwrite_sheet_from_view('v_fantasyteams_teamsbyquietgames_latestweek', 'v_fantasyteams_teamsbyquietgames_latestweek')
        email_body += "\nSuccessfully overwrote google sheets 'v_fantasyteams_teamsbyquietgames_latestweek'\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update Fantasy Ownership Nightly", "update google sheets 'v_fantasyteams_teamsbyquietgames_latestweek'", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Fantasy Ownership Update Failed")
        email_body += "\nFailed to update google sheets 'v_fantasyteams_teamsbyquietgames_latestweek'\n"
    

# Print start time
print("Started at:", starttime.strftime("%Y-%m-%d %H:%M:%S"))
email_body = email_body + "\n" + "Started at:" + str(starttime.strftime("%Y-%m-%d %H:%M:%S"))

# Record end time
endtime = datetime.datetime.now()
print("Completed at:", endtime.strftime("%Y-%m-%d %H:%M:%S"))
email_body = email_body + "\n" + "Completed at:" + str(endtime.strftime("%Y-%m-%d %H:%M:%S"))

# Optional: elapsed time
elapsed = endtime - starttime
print("Elapsed time:", elapsed)
email_body = email_body + "\n" + "Elapsed time:" + str(elapsed)  

email_body = email_body + "\n\nView updated data at: \nhttps://script.google.com/macros/s/AKfycbz6G6z43ZFDCaq9obzK_WBo3o0cguh3ksn1o85eRUph/dev"

_Update_Functions.send_email(email_body = email_body, email_subject = "NHL_db Update Successful - Update Ownership")
    