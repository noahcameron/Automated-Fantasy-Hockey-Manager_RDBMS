'''
This python program will run nightly and does:

    -Update Player Positions and Info
    -Update what nhl teams players are on
    -Update player stats

    This should only be run for the current fantasy year and other data can remain static.
    What year its running for is coming from _config_leagueDetails.py   

    Parts this program does NOT do
    -Create fantasy leagues -> this will be rare do manually
    -Create/Update schedule -> only need to do once per year anyway

    Runtime ~ 45 Minutes
    Currently scheduled to run 1:00PM - 1:45PM 

Created 08/10/2025 by Noah Cameron
'''

import _Update_Functions
import _Config_LeagueDetails
from yahoo_oauth import OAuth2
import yahoo_fantasy_api as yfa
import api_manager
import datetime
import api_manager
import traceback
from config import config
import psycopg2
import json

# Record start time
print("Start")
starttime = datetime.datetime.now()


currentLeagueName = "Legumes League 2025"
first = True
run = 1
email_body = "Update Fantasy Stats - on stats (Victor's) league only\n\n"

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

    if fantasyleaguename != currentLeagueName:    # Not actually looping. only need to get stats from one current league
    #if league['year'] != 2025:
        print("Continue past league: ", fantasyleaguename)
        continue
    print(fantasyleaguename)
    print("Run: ", run)

    #Connect to yahoo api - moved this into loop - hopefully resolve issues occuring in 2nd/3rd runs
    #this also automatically populated our oauth2.json with access token and refresh token
    sc = OAuth2(None, None, from_file='oauth2.json')
    print("Connect to API - new loop")

    currentLeagueManager = api_manager.LeagueManager(sc, leaguetype, gameid, fantasyleagueid, 'oauth2.json')
    print("Connected to league game id: ", currentLeagueManager.game_id, " league id: ", currentLeagueManager.league_id)
    
    #These two should be in the first - not sure why players are only in one league but not the other when it is for same year?
    #Try without them in first

    #Update all player info - only run monday
    #Setting it to update now to see if it corrects issue where player not in db
    if datetime.datetime.today().weekday() == 6:
        try:
            #For testing except block
            #raise ValueError("This is a test error to check the except block")

            _Update_Functions.update_all_player_data(currentLeagueManager)
            email_body += "Successfully updated player info\n"
        except Exception as e:
            _Update_Functions.send_nigthly_error_messages("Update All Players Nightly", "update all player data", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Players Update Failed")
            email_body += "Failed to updated player info\n"

    else:
        email_body += "Skipping update player info - only update on Mondays\n" 

   #update player teams (which NHL team are they on)
    
    try:
        _Update_Functions.update_all_player_teams(currentLeagueManager)
        email_body += "Successfully updated player teams\n"
    except Exception as e:
        #If player not in DB try to update all player data to see if it corrects
        if "violates foreign key constraint" in e:
            try:
                _Update_Functions.update_all_player_data(currentLeagueManager)
                email_body += "Successfully updated player info (player was missing in DB)\n"
                _Update_Functions.update_all_player_teams(currentLeagueManager)
                email_body += "Successfully updated player teams\n"
            except:
                _Update_Functions.send_nigthly_error_messages("Update All Players Nightly", "update player teams", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Players Update Failed")
                email_body += "Failed to update player teams (Failed after player missing in database)\n"
        else:
            _Update_Functions.send_nigthly_error_messages("Update All Players Nightly", "update player teams", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Players Update Failed")
            email_body += "Failed to update player teams\n"

    #update player stats
    try:
        _Update_Functions.update_all_player_stats(currentLeagueManager, False) #overwrite data - want to update if newer stats
        email_body += "Successfully updated player stats\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update All Players Nightly", "update player stats", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Players Update Failed")
        email_body += "Failed to update player stats\n"

    #Update goalie stats
    try:
        _Update_Functions.update_all_goalie_stats(currentLeagueManager, False) #overwrite data - want to update if newer stats
        email_body += "Successfully updated goalie stats\n"
    except Exception as e:
        _Update_Functions.send_nigthly_error_messages("Update All Players Nightly", "update goalie stats", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Players Update Failed")
        email_body += "Failed to update goalie stats\n"
    
    run = run + 1
    email_body += "\nFinished league: " + fantasyleaguename + "\n\n"

print(currentLeagueName)


#Update spreadsheet - Overwrite sheet 'v_dashboard_myteam' with updates (for newest stats, note droppable editing may already be unlocked at this point)
#   - SQL -> Sheets
try:
    _Update_Functions.overwrite_myteamsheet_from_sql()
    email_body += "Successfully overwrote google sheets 'v_dashboard_myteam'\n"
except Exception as e:
    _Update_Functions.send_nigthly_error_messages("Update All Players Nightly", "overwrite google sheets 'v_dashboard_myteam'", fantasyleaguename, run, e, traceback.format_exc(), email_subject = "NHL_db Players Update Failed")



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

_Update_Functions.send_email(email_body = email_body, email_subject = "NHL_db Players Update Successful")
    