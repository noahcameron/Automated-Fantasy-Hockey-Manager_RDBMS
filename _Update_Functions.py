'''
This python program contains functions for updating all parts of the NHL_db

Created 08/09/2025 by Noah Cameron
'''

import json
import yahoo_fantasy_api as yfa
from pathlib import Path
from yfpy.query import YahooFantasySportsQuery
from yahoo_oauth import OAuth2
import psycopg2
#from config file import config function
from config import config
import time
import requests
import re
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
import api_manager
from datetime import date
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from gmailInfo import gmail_password, gmail_app_password

'''
#Connect to yahoo api
#can run up to here and then it will open a yahoo window with our access code
#this also automatically populated our oauth2.json with access token and refresh token
sc = OAuth2(None, None, from_file='oauth2.json')
#get game object
gm = yfa.Game(sc, 'nhl')
leagues = gm.league_ids()
#print(leagues)
#im in multiple leagues but current hockey is 427.l.59666
#get league object
lg = gm.to_league('427.l.59666')
#get team key
teamkey = lg.team_key()
#get team object
team=lg.to_team(teamkey)
#get team roster
roster = team.roster()
#print(roster)
'''

#print(lg.stat_categories())
#print(lg.free_agents('C'))
#print(team.roster())

def send_email(sender_email = "sweatedorb5@gmail.com", receiver_email = "sweatedorb5@gmail.com", cc_email = "sweatedorb5@gmail.com", app_password = gmail_app_password,  password = gmail_password, email_body ="", email_subject = "Subject Empty"):
    body = email_body

    # Set up the MIME
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg["Cc"] = cc_email
    msg['Subject'] = email_subject

    # Attach the body with the msg instance
    msg.attach(MIMEText(body, 'plain'))

    try:
        # Connect to Gmail's SMTP server
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, app_password)  # Login with your email and app password
            server.send_message(msg)  # Send the email
        print("Email sent successfully!")
    except Exception as e:
        print(f"Error: {e}")

def send_nigthly_error_messages(update_type, update_step, league_name, run, e, full_traceback, sender_email = "sweatedorb5@gmail.com", receiver_email = "noah7cameron@gmail.com", app_password = gmail_app_password,  password = gmail_password, email_body ="", email_subject = "NHL_db Update Failed"):
    '''
    Uses send_email function to send an email but specifically formats parameters into this email:

    Subject: {Email_Subject}

    Body: 
    "{Update Type} - Failed on {Update Step}}, "
    f"league: {league_name}, run: {run}\n\n"
    f"Message:\n{e}\n\n"
    "Full traceback:\n"
    f"{traceback.format_exc()}"
    '''
    error_message = (
            f"{update_type} - Failed on {update_step}, "
            f"league: {league_name}, run: {run}\n\n"
            f"Message:\n{e}\n\n"
            "Full traceback:\n"
            f"{full_traceback}"
        )

    send_email(
            email_body=error_message,
            email_subject=email_subject
        )

    email_body += "Failed to update player info\n" 

def apiCall(lg, cooldown_minutes, max_retries, oauth_sc, game_code, game_id, league_id, f, *args, **kwargs):
    '''
    This function will call f(arg1, arg2, ...) for all arguments given.
    This should be used when we need to call an API function
    if we have exceeded rating limit it will wait cooldown_minutes then try to run again
    if it needs to it will refresh the api lg token. so it also returns the lg (either updated or as is if it doesnt) this way we will have a refreshed lg to continue iterating with

    we can take
    result = apiCall(...)[0]
    lg = apiCall(...)[1]
    '''
    for attempt in range(max_retries):
        print("Enter the loop")
        try:
            # API Call Function - whichever we need
            output = f(*args, **kwargs)
            return output, lg
        except requests.exceptions.HTTPError as e:
            print(f"HTTP error on attempt {attempt + 1} of {f.__name__}: {e}")
            #If exception - get error message
            err_text = str(e).lower()
            if attempt == max_retries - 1:
                #if we already looped and failed 3 times stop
                print("Max retries exceeded.")
                break
            elif "token_expired" in err_text or "oauth" in err_text or "invalid_grant" in err_text:
                #If token expires lets try to refresh it
                print("Access token expired — refreshing...")
                oauth_sc.refresh_access_token()  #from oauth import
                # then reload query with the updated token
                #Connect to game (NHL/NBA/NFL)
                gm = yfa.Game(oauth_sc, game_code) 
                #Connect to league
                yahooConnectionString = str(game_id) + ".l." + str(league_id)
                lg = gm.to_league(yahooConnectionString)
                return lg
            print(f"Waiting {cooldown_minutes * 60} seconds before retrying...")
            time.sleep(cooldown_minutes * 60)
        except Exception as e:
            print(f"Other error: {e}")

def updateConnection(lg, oauth_sc, game_code, game_id, league_id):
    '''
    This function takes in a lg (yahoo fantasy league connection- lg = gm.to_league('427.l.59666'))
    And refreshes token and returns new connection

    Note it returns the new connection does not effect the input paramater
    should do lg = updateConnection(...)
    '''
    oauth_sc.refresh_access_token()  #from oauth import
    # then reload query with the updated token
    #Connect to game (NHL/NBA/NFL)
    gm = yfa.Game(oauth_sc, game_code) 
    #Connect to league
    yahooConnectionString = str(game_id) + ".l." + str(league_id)
    lg = gm.to_league(yahooConnectionString)
    return lg

def update_player_info(conn, player_id, new_name):
    """
    Sync the name of a player in playerInfo.

    Will also add player if player_id is not existing yet.
    
    Parameters
        conn: DB connection object
        player_id: int
        new_name: str

    Side Effects
        Prints results ex named change, no name change
    """
    cur = conn.cursor()

     # 1. Check if player exists and get current name
    cur.execute("SELECT PlayerName FROM playerInfo WHERE playerid = %s", (player_id,))
    result = cur.fetchone()
    
    # If player doesn't exist, insert new player
    if result is None:
        cur.execute(
            "INSERT INTO playerInfo (playerid, playername) VALUES (%s, %s)",
            (player_id, new_name)
        )
        print(f"Inserted new player {new_name} (ID: {player_id})")
        
    # Else change if name is updated, otherwise leave as is
    else:
        current_name = result[0]
        if current_name != new_name:
            # Name changed, update it
            cur.execute(
                "UPDATE playerInfo SET playerName = %s WHERE playerid = %s",
                (new_name, player_id)
            )
            print(f"Updated player name for ID {player_id} to {new_name}")
        else:
            # No change needed
            print(f"No name change for player ID {player_id}, {new_name}")
    
    conn.commit()
    cur.close()

def update_player_team(conn, player_id, new_team_abbreviation):
    """
    Sync the team of a player in playerTeams.
    
    Parameters
        conn: DB connection object
        player_id: int
        new_tean: str (team abbreviation)
    """
    cur = conn.cursor()

     # 1. Check if player is on a team
    cur.execute("SELECT teamid FROM playerTeams WHERE playerid = %s", (player_id,))
    result = cur.fetchone()
    currentTeamID= result
    
    #Query what team id is associated with new team abbreviation
    cur.execute("SELECT teamid FROM teams WHERE %s = ANY(abbreviationsall);", (new_team_abbreviation,))
    newTeamID = cur.fetchone()

    # If player is not on a team, insert new team
    if result is None:
        cur.execute(
            "INSERT INTO playerTeams (playerid, teamid) VALUES (%s, %s)",
            (player_id, newTeamID)
        )
        print(f"Player added to {new_team_abbreviation} (ID: {player_id})")
        
    # Else change if team is updated, otherwise leave as is
    else:
        if currentTeamID != newTeamID:
            # Team changed, update it
            cur.execute(
                "UPDATE playerTeams SET TeamID = %s WHERE playerid = %s",
                (newTeamID, player_id)
            )
            print(f"Updated team for playerID {player_id} to {new_team_abbreviation}")
        else:
            # No change needed
            print(f"No team change needed for player ID {player_id}")
    
    conn.commit()
    cur.close()

def update_player_fantasy_team(conn, player_id, fantasy_league_id, new_fantasy_team_name):
    """
    Sync the fantasy team of a player in playerTeams.

    If new team set to "Remove" this will remove player from current team
    
    Parameters
        conn: DB connection object
        player_id: int
        new_fantasy_team_id: int (team ID)
    """


    print(player_id)
    print(new_fantasy_team_name)
    print(fantasy_league_id)
    cur = conn.cursor()

    #TEST - not dropping danault for some reason?
    #if player_id == 5387:
    #    input("DANAULT")
    #else:
    #    return

    # 1. Check if player is on a fantasy team in our specified league
    #1:m so need to also match game id and league id
    cur.execute("SELECT ft.fantasyteamid FROM playerFantasyTeams pft " \
    "Left Join fantasyteams ft on pft.FantasyTeamID = ft.FantasyTeamID " \
    "WHERE pft.playerid = %s AND ft.FantasyLeagueID = %s", (player_id, fantasy_league_id))
    result = cur.fetchone()
    currentFantasyTeamID = result
    
    #Query what team id is associated with new team abbreviation in this league
    cur.execute("SELECT fantasyteamid FROM fantasyteams WHERE fantasyTeamName = %s AND fantasyleagueid = %s", (new_fantasy_team_name, fantasy_league_id))
    newFantasyTeamID = cur.fetchone()
    print(newFantasyTeamID)
    print("test")

    #If player is to be removed leave as fa if they already are
    #Else delete from whatever team theyre on currently
    if new_fantasy_team_name.lower() == "remove":
        if currentFantasyTeamID is None:
            print(f"Player remains as free agent")
        else:
            print("Player dropped - set to FA")
            cur.execute("DELETE FROM playerFantasyTeams pft " \
            "USING fantasyTeams ft, fantasyLeagues fl " \
            "WHERE pft.fantasyTeamid = ft.fantasyTeamid AND " \
            "ft.fantasyLeagueID = fl.fantasyLeagueID AND ft.GameID = fl.GameID AND " \
            "pft.playerID = %s AND fl.fantasyLeagueID = %s", (player_id, fantasy_league_id))
            print(f"Player removed from team, set to FA")
            

    # If player is not on a fantasy team, insert new team
    # Since this was a pickup they are also droppable by default
    elif result is None:
        cur.execute(
        "INSERT INTO playerFantasyTeams (playerid, fantasyteamid, droppable) VALUES (%s, %s, TRUE);",
        (player_id, newFantasyTeamID[0])
    )
        print(f"Player added to {new_fantasy_team_name} (ID: {player_id})")
        
    # Else change if team is updated, otherwise leave as is
    else:
        if currentFantasyTeamID != newFantasyTeamID:
            print(currentFantasyTeamID)
            print(newFantasyTeamID)
            print("Trade?")
            # Team changed, update it
            print("Query:")
            print(newFantasyTeamID[0])
            print(player_id)
            cur.execute("""
                UPDATE playerFantasyTeams f
                SET FantasyTeamID = %s
                FROM fantasyteams t
                WHERE f.playerid = %s
                AND t.fantasyteamid = f.FantasyTeamID
                AND t.fantasyleagueid = %s;
            """, (newFantasyTeamID[0], player_id, fantasy_league_id))
            print(f"Updated team for playerID {player_id} to {new_fantasy_team_name} - on conflict do nothing")
        else:
            # No change needed
            print(f"No fantasy team change needed for player ID {player_id}")
    #if player_id == 5387 or new_fantasy_team_name.lower() == 'washington capy(bara)tals': #TEST - not dropping danault for some reson?>
    #    print(player_id) #TEST
    #    print(currentFantasyTeamID) #TEST
    #    input("...") #TEST
    conn.commit()
    cur.close()

def update_fantasy_team_info(conn, fantasy_team_id_yahoo, new_fantasy_team_name, lg_manager, new_fantasy_manager_email = None):
    """
    Update the fantasy team name of a fantasy team
    
    Parameters
        conn: DB connection object
        fantasy_team_id_yahoo: yahoo team id
        fantasy_league_id: league id
        new_fantasy_team_name: new name
    """
    cur = conn.cursor()

     # 1. Check if team exists in our specified league
    cur.execute("SELECT fantasyteamid FROM fantasyteams WHERE fantasyteamyahooid = %s AND FantasyLeagueID = %s", (fantasy_team_id_yahoo, lg_manager.league_id))
    result = cur.fetchone()
    currentFantasyTeamID = result
    
    #Query what is the current team name of this team in db?
    cur.execute("SELECT fantasyteamname FROM fantasyteams WHERE fantasyteamid = %s AND fantasyleagueid = %s", (currentFantasyTeamID, lg_manager.league_id))
    currentFantasyTeamName = cur.fetchone()

    # If team does not exist yet create it
    if result is None:
        cur.execute(
            "INSERT INTO fantasyTeams (fantasyleagueid, gameid, fantasyteamyahooid, fantasyteamname) VALUES (%s, %s, %s, %s, %s)",
            (lg_manager.league_id, lg_manager.game_id, fantasy_team_id_yahoo, new_fantasy_team_name, new_fantasy_manager_email)
        )
        print(f"{new_fantasy_team_name} added to {lg_manager.league_id}")
        
    # Else change if team name is updated, otherwise leave as is
    else:
        if currentFantasyTeamName != new_fantasy_team_name:
            # Team changed, update it
            cur.execute(
                "UPDATE fantasyTeams SET FantasyTeamName = %s WHERE fantasyTeamID = %s",
                (new_fantasy_team_name, currentFantasyTeamID)
            )
            print(f"Updated team name from {currentFantasyTeamName} to {new_fantasy_team_name}")
        else:
            # No change needed
            print(f"No fantasy team name change needed.")

    # 2. Query what is the current manager email of this team in db? if new one is provided
    if new_fantasy_manager_email is not None:
        cur.execute("SELECT fantasymanageremail FROM fantasyteams WHERE fantasyteamid = %s AND fantasyleagueid = %s", (currentFantasyTeamID, lg_manager.league_id))
        currentFantasyManagerEmail = cur.fetchone()
            
        # Else change if team name is updated, otherwise leave as is
        if currentFantasyManagerEmail != new_fantasy_manager_email:
            # Team changed, update it
            cur.execute(
                "UPDATE fantasyTeams SET FantasyManagerEmail = %s WHERE fantasyTeamID = %s",
                (new_fantasy_manager_email, currentFantasyTeamID)
            )
            print(f"Updated team manager email from {currentFantasyManagerEmail} to {new_fantasy_manager_email}")
        else:
            # No change needed
            print(f"No fantasy manager email change needed.")
    
    conn.commit()
    cur.close()

def update_player_positions(conn, player_id, new_positions):
    """
    Sync the eligible positions for a player in playerPositions.
    
    Paramters
        conn: DB connection object
        player_id: int
        new_positions: list of position strings (e.g. ['C', 'DTD', 'IR'])
    """

    cur = conn.cursor()

    # 1. Get current positions from DB - format {'C', 'DTD', 'IR'}
    cur.execute("select p.Position from playerInfo pi left join playerPositions pp on pi.playerID = pp.playerID left join positions p on p.PositionID = pp.PositionID where pi.playerID =%s; ", (player_id,))
    current_positions = set(row[0] for row in cur.fetchall())

    #Ensure 'F' is added even if only C, LW, or RW is listed
    forward_positions = {'C', 'LW', 'RW'}
    if any(pos in forward_positions for pos in new_positions):
        if 'F' not in new_positions:
            new_positions.append('F')
    #Ensure any non goalie gets the util position
    skater_positions = {'C', 'LW', 'RW', 'D'}
    if any(pos in skater_positions for pos in new_positions):
        if 'Util' not in new_positions:
            new_positions.append('Util')

    new_positions_set = set(new_positions)

    # 2. Positions to add (in API but not in DB)
    to_add = new_positions_set - current_positions
    #convert to position ID not position name
    mapping = {'LW': 1, 'C': 2, 'RW': 3, 'D': 4, 'G': 5, 'IR': 6, 'IR+': 7, 'O': 8, 'DTD': 9, 'IR-LT': 10, 'Util': 11, 'F': 12}
    to_add_id = {mapping.get(pos, pos) for pos in to_add}  # set comprehension

    # 3. Positions to remove (in DB but not in API)
    to_remove = current_positions - new_positions_set
    #convert to position ID not position name
    to_remove_id = {mapping.get(pos, pos) for pos in to_remove}  # set comprehension

    # 4. Insert new positions
    for pos in to_add_id:
        if pos == 'NA':
            return #Not sure why grzelcyk has 'NA' position - 5776
        cur.execute(
            "INSERT INTO playerPositions (playerid, positionid) VALUES (%s, %s)",
            (player_id, pos)
        )

    # 5. Delete old positions
    for pos in to_remove_id:
        cur.execute(
            "DELETE FROM playerPositions WHERE playerid = %s AND positionid = %s",
            (player_id, pos)
        )

    conn.commit()
    cur.close()

def update_player_pictures(conn, player_id, lg_manager, fill_null_only = True):
    """
    Update player pictures from yahoo api
    """

    cur = conn.cursor()

    #Check if picture already exist for this player
    cur.execute("SELECT playerpicture FROM playerInfo WHERE playerID = %s", (player_id,))
    result = cur.fetchone()
    #if they have picture already, and set to only fill null - skip this query
    if result[0] is not None and fill_null_only:
        print("Skipping, already has picture")
        return

    #why is it doing a new one? is this what was causing refresh errors?
    #Oauth file
    oauthFile = "C:/Users/Noah/Desktop/Code/SQLTutorial/oauth2.json"

    # Create OAuth2 object using your saved credentials
    oauth = OAuth2(None, None, from_file=str(oauthFile))

    # Load the JSON from file - try to switch for it to be from lg manager instead
    with open(lg_manager.token_file, "r") as f:
        token_data = json.load(f)

    # Pass the token data directly
    query = YahooFantasySportsQuery(
        league_id=lg_manager.league_id,
        game_code=lg_manager.game_code,
        game_id=lg_manager.game_id,  
        yahoo_access_token_json=token_data
    )
    
    #Here we query player stats - but if we get error for too many requests wait 10 minutes and try again
    max_retries = 3
    retry_wait_seconds = 60 * 10
    
    for attempt in range(max_retries):
        try:
            # API Call
            #this calls function update_player_team, and return lg (updates token if needed)
            curr_player_q = query.get_player_stats_for_season(f"{lg_manager.game_id}.p.{player_id}", False) #Added false so it pulls all stats not just those in the league
            # if success, break out of retry loop)
            break
        except requests.exceptions.HTTPError as e:
            print(f"HTTP error on attempt {attempt + 1}: {e}")
            err_text = str(e).lower()
            if attempt == max_retries - 1:
                print("Max retries exceeded.")
                break
            elif "token_expired" in err_text or "oauth" in err_text or "invalid_grant" in err_text or "invalid cookie" in err_text:
                #If token expires lets try to refresh it
                print("Access token expired — refreshing...")
                oauth.refresh_access_token()  #from oauth import
                # then reload query with the updated token
                query = YahooFantasySportsQuery(
                    league_id=lg_manager.league_id,
                    game_code=lg_manager.game_code,
                    game_id=lg_manager.game_id,  
                    yahoo_access_token_json=token_data
                )
                continue  # retry immediately without waiting
            print(f"Waiting {retry_wait_seconds} seconds before retrying...")
            oauth.refresh_access_token()  #from oauth import
            print("Refreshing token")
            # then reload query with the updated token
            query = YahooFantasySportsQuery(
                league_id=lg_manager.league_id,
                game_code=lg_manager.game_code,
                game_id=lg_manager.game_id,  
                yahoo_access_token_json=token_data
            )
            time.sleep(retry_wait_seconds)
        except Exception as e:
            print(f"Other error: {e}")
            if re.search(r"player key.*does not exist", str(e)):
                #if player does not exist (does not have stats to query) just return
                #this was happening for free agents with no stats this year? like toews 3981
                return

    #Check if stats already exist for this player + season
    cur.execute("SELECT playerID FROM playerInfo WHERE playerID = %s", (player_id,))
    results_player_exists = cur.fetchone()

    # If there is no picture, add it
    if result[0] is None:
        #if player does not exist
        if results_player_exists[0] is None:
            print("player did not exist")
            #for some reason this player isnt in playerinfo - email problem and skip
            send_email(email_body =("Player did not exist: " + str(player_id) + "\nSkipping in update player stats\nLink to check player ids: https://sports.yahoo.com/nhl/players/5776/"), email_subject = "Player didn't exist notice")
            return
        update_query = """
        UPDATE playerinfo
        SET playerpicture = %s
        WHERE playerid = %s;
        """
        cur.execute(update_query, (curr_player_q.headshot.url, player_id))
        print("Added pic for: ", player_id)

    #If there is a picture, only overwrite if NOT fill null only
    else:
        if not fill_null_only:
            print("Overwrite pic for: ", player_id)
            #still overwrite existing if set to overwrite
            update_query = """
            UPDATE playerinfo
            SET playerpicture = %s
            WHERE playerid = %s;
            """
            cur.execute(update_query, (curr_player_q.headshot.url, player_id))


def update_player_stats(conn, player_id, league_id, game_code, game_id, fill_null_only, lg_manager):
    """
    Sync the stats for a player for a specific season.

    If no stats exist add them. if stats exist overwrite them
    
    Paramters
        conn: DB connection object
        player_id: int
        league_id: int
        game_code: league type ('nhl'/'nba')
        game_id: int
        fill_null_only: True/False
            if true - will only fill empty columns
            if false - will delete and replace all existing data

            NOTE this one i havent wrapped api calls - but havent noticed it fail yet
    """

    print("Start update player stats")

    cur = conn.cursor()

    #why is it doing a new one? is this what was causing refresh errors?
    #Oauth file
    oauthFile = "C:/Users/Noah/Desktop/Code/SQLTutorial/oauth2.json"

    # Create OAuth2 object using your saved credentials
    oauth = OAuth2(None, None, from_file=str(oauthFile))

    # Load the JSON from file
    # previously just had the string instead of oauthfile
    #with open(Path(oauthFile), "r") as f:
    #    token_data = json.load(f)

    # Load the JSON from file - old one that was working
    #with open(oauthFile, "r") as f:
    #    token_data = json.load(f)

    # Load the JSON from file - try to switch for it to be from lg manager instead
    with open(lg_manager.token_file, "r") as f:
        token_data = json.load(f)

    # Pass the token data directly
    query = YahooFantasySportsQuery(
        league_id=league_id,
        game_code=game_code,
        game_id=game_id,  
        yahoo_access_token_json=token_data
    )

    #Dictionary where we will store the spots
    #{Goals: Num Goals}
    newStats ={}
    #Query for the player based on game id and player id

    #curr_player_q = api_manager.exp_cooldown(
    #    lg_manager,
    #    lambda: query.get_player_stats_for_season(f"{game_id}.p.{player_id}", False) #Added false so it pulls all stats not just those in the league
    #)

    
    #Here we query player stats - but if we get error for too many requests wait 10 minutes and try again
    max_retries = 3
    retry_wait_seconds = 60 * 10
    
    for attempt in range(max_retries):
        try:
            # API Call
            #this calls function update_player_team, and return lg (updates token if needed)
            curr_player_q = query.get_player_stats_for_season(f"{game_id}.p.{player_id}", False) #Added false so it pulls all stats not just those in the league
            # if success, break out of retry loop
            break
        except requests.exceptions.HTTPError as e:
            print(f"HTTP error on attempt {attempt + 1}: {e}")
            err_text = str(e).lower()
            if attempt == max_retries - 1:
                print("Max retries exceeded.")
                break
            elif "token_expired" in err_text or "oauth" in err_text or "invalid_grant" in err_text or "invalid cookie" in err_text:
                #If token expires lets try to refresh it
                print("Access token expired — refreshing...")
                oauth.refresh_access_token()  #from oauth import
                # then reload query with the updated token
                query = YahooFantasySportsQuery(
                    league_id=league_id,
                    game_code=game_code,
                    game_id=game_id,  
                    yahoo_access_token_json=token_data
                )
                continue  # retry immediately without waiting
            print(f"Waiting {retry_wait_seconds} seconds before retrying...")
            oauth.refresh_access_token()  #from oauth import
            print("Refreshing token")
            # then reload query with the updated token
            query = YahooFantasySportsQuery(
                league_id=league_id,
                game_code=game_code,
                game_id=game_id,  
                yahoo_access_token_json=token_data
            )
            time.sleep(retry_wait_seconds)
        except Exception as e:
            print(f"Other error: {e}")
            if re.search(r"player key.*does not exist", str(e)):
                #if player does not exist (does not have stats to query) just return
                #this was happening for free agents with no stats this year? like toews 3981
                return
    

    #loop through the stats
    for stat in curr_player_q.player_stats.stats:
        for statname in [[0, 'GamesPlayed'], [1, 'Goals'], [2, 'Assists'], [3, 'Points'], [4, 'PlusMinus'], [5, 'PIM'], [7, 'PPA'],\
                         [8, 'PPP'], [11, 'SHP'], [12, 'GWG'], [14, 'SOG'], [16, 'FOW'], [31, 'Hits'], [32, 'Blocks']]:
            #if stat ID matches from list above ^ add it to dictionary under its name ex id 1 -> {Goals: num goals}
            # these numbers correspond to stat id from yahoo 
            # if needed to add - ppg = 6, ppa = 7, shg = 9, sha = 10
            # run this query to test and find others:
            '''
            curr_player_q = query.get_player_stats_for_season(f"{427}.p.{4685}", False) 
            #This will print stats, compare the stat values to their actual stats to determine correct stat_id
            print(curr_player_q.player_stats.stats)
            '''
            #print(stat.stat_id, stat.value)
            if stat.stat_id == statname[0]:
                newStats[statname[1]] = stat.value

    #Check if stats already exist for this player + season
    cur.execute("SELECT playerID FROM playerStats WHERE playerID = %s AND season = %s", (player_id, str(curr_player_q.player_stats.season)))
    result = cur.fetchone()

    #Check if stats already exist for this player + season
    cur.execute("SELECT playerID FROM playerInfo WHERE playerID = %s", (player_id,))
    results_player_exists = cur.fetchone()

    # If there are no stats for this season, add them
    if result is None:
        if results_player_exists is None:
            #for some reason this player isnt in playerinfo - email problem and skip
            send_email(email_body =("Player did not exist: " + str(player_id) + "\nSkipping in update player stats\nLink to check player ids: https://sports.yahoo.com/nhl/players/5776/"), email_subject = "Player didn't exist notice")
            return
        print("Adding stats for ", player_id, ": ",newStats)
        sqlInto = "playerID, season, "
        sqlInserts = r"%s, %s, "
        sqlValues = (player_id, curr_player_q.player_stats.season)
        for key, val in newStats.items():
            #Add on "goals,"
            sqlInto = sqlInto + key + ", " 
            #Add one %s for each stat we are getting
            sqlInserts += r"%s, "
            #add num goals 
            sqlValues = sqlValues + (val,)  
        sqlFull = "INSERT INTO playerStats (" + sqlInto[:-2] + ")" + " VALUES (" + sqlInserts[:-2] + ") "
        cur.execute(sqlFull, sqlValues)

    else:
        if not fill_null_only:
            #Delete current stats
            print("Replacing stats for ", player_id, ", new stats: ",newStats)
            cur.execute(
                "DELETE FROM playerStats WHERE playerid = %s AND season = %s",
                (player_id, str(curr_player_q.player_stats.season))
            )
            sqlInto = "playerID, season, "
            sqlInserts = r"%s, %s, "
            sqlValues = (player_id, curr_player_q.player_stats.season)
            for key, val in newStats.items():
                #Add on "goals,"
                sqlInto = sqlInto + key + ", " 
                #Add one %s for each stat we are getting
                sqlInserts += r"%s, "
                #add num goals 
                sqlValues = sqlValues + (val,)  
            sqlFull = "INSERT INTO playerStats (" + sqlInto[:-2] + ")" + " VALUES (" + sqlInserts[:-2] + ") "
            print(sqlFull)
            cur.execute(sqlFull, sqlValues)

        else: 
            print("Only filling in stats that are missing for ", player_id, ", from new stats: ",newStats)
            #Determine which columns are empty to be filled out
            cur.execute("""
                SELECT
                    playerid,
                    STRING_AGG(colname, ', ') AS missing_columns
                FROM (
                    SELECT playerid, 'goals' AS colname FROM playerStats WHERE playerid = %s AND season = %s AND goals IS NULL
                    UNION ALL
                    SELECT playerid, 'assists' FROM playerStats WHERE playerid = %s AND season = %s AND assists IS NULL
                    UNION ALL
                    SELECT playerid, 'points' FROM playerStats WHERE playerid = %s AND season = %s AND points IS NULL
                    UNION ALL
                    SELECT playerid, 'plusminus' FROM playerStats WHERE playerid = %s AND season = %s AND plusminus IS NULL
                    UNION ALL
                    SELECT playerid, 'pim' FROM playerStats WHERE playerid = %s AND season = %s AND pim IS NULL
                    UNION ALL
                    SELECT playerid, 'sog' FROM playerStats WHERE playerid = %s AND season = %s AND sog IS NULL
                    UNION ALL
                    SELECT playerid, 'gwg' FROM playerStats WHERE playerid = %s AND season = %s AND gwg IS NULL
                    UNION ALL
                    SELECT playerid, 'ppg' FROM playerStats WHERE playerid = %s AND season = %s AND ppg IS NULL
                    UNION ALL
                    SELECT playerid, 'ppa' FROM playerStats WHERE playerid = %s AND season = %s AND ppa IS NULL
                    UNION ALL
                    SELECT playerid, 'ppp' FROM playerStats WHERE playerid = %s AND season = %s AND ppp IS NULL
                    UNION ALL
                    SELECT playerid, 'shg' FROM playerStats WHERE playerid = %s AND season = %s AND shg IS NULL
                    UNION ALL
                    SELECT playerid, 'sha' FROM playerStats WHERE playerid = %s AND season = %s AND sha IS NULL
                    UNION ALL
                    SELECT playerid, 'shp' FROM playerStats WHERE playerid = %s AND season = %s AND shp IS NULL
                    UNION ALL
                    SELECT playerid, 'hits' FROM playerStats WHERE playerid = %s AND season = %s AND hits IS NULL
                    UNION ALL
                    SELECT playerid, 'blocks' FROM playerStats WHERE playerid = %s AND season = %s AND blocks IS NULL
                    UNION ALL
                    SELECT playerid, 'fow' FROM playerStats WHERE playerid = %s AND season = %s AND fow IS NULL
                    UNION ALL
                    SELECT playerid, 'gamesplayed' FROM playerStats WHERE playerid = %s AND season = %s AND gamesplayed IS NULL
                ) sub
                GROUP BY playerid;
            """, (player_id, str(curr_player_q.player_stats.season)) * 17)
            result = cur.fetchone()
            emptyCols = result[1]
            emptyCols = [item.strip() for item in emptyCols.split(',')]

            #loop through keys in new stats - only add if its a missing column
            for key, val in newStats.items():
                if key.lower() in emptyCols:
                    #update and only fill out null columns
                    sqlFull = "UPDATE playerStats SET " + key + " = " + r"%s" + r" WHERE playerid = %s AND season = %s"
                    sqlValues = (val, player_id, str(curr_player_q.player_stats.season))
                    cur.execute(sqlFull, sqlValues)

        '''
        cur.execute(
                "DELETE FROM playerStats WHERE playerid = %s AND season = %s",
                (player_id, str(curr_player_q.player_stats.season))
        )
        cur.execute(
                "INSERT INTO playerStats (playerid, season, goals, assists, points, plusminus, sog, gwg, ppp, hits, blocks) " \
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (player_id, str(curr_player_q.player_stats.season), newStats['Goals'], newStats['Assists'], newStats['Points'], newStats['PlusMinus'],
                newStats['SOG'], newStats['GWG'], newStats['PPP'], newStats['Hits'], newStats['Blocks'])
        )
        '''
 



    conn.commit()
    cur.close()

def update_goalie_stats(conn, player_id, league_id, game_code, game_id, fill_null_only, lg_manager):
    """
    Sync the stats for a player for a specific season.

    If no stats exist add them. if stats exist overwrite them
    
    Paramters
        conn: DB connection object
        player_id: int
        league_id: int
        game_code: league type ('nhl'/'nba')
        game_id: int
        fill_null_only: True/False
            if true - will only fill empty columns
            if false - will delete and replace all existing data

            NOTE this one i havent wrapped api calls - but havent noticed it fail yet
    """

    print("Start update player stats")

    cur = conn.cursor()

    #why is it doing a new one? is this what was causing refresh errors?
    #Oauth file
    oauthFile = "C:/Users/Noah/Desktop/Code/SQLTutorial/oauth2.json"

    # Create OAuth2 object using your saved credentials
    oauth = OAuth2(None, None, from_file=str(oauthFile))

    # Load the JSON from file - try to switch for it to be from lg manager instead
    with open(lg_manager.token_file, "r") as f:
        token_data = json.load(f)

    # Pass the token data directly
    query = YahooFantasySportsQuery(
        league_id=league_id,
        game_code=game_code,
        game_id=game_id,  
        yahoo_access_token_json=token_data
    )

    #Dictionary where we will store the spots
    #{Goals: Num Goals}
    newStats ={}
    #Query for the player based on game id and player id
    
    #Here we query player stats - but if we get error for too many requests wait 10 minutes and try again
    max_retries = 3
    retry_wait_seconds = 60 * 10
    
    for attempt in range(max_retries):
        try:
            # API Call
            #this calls function update_player_team, and return lg (updates token if needed)
            curr_player_q = query.get_player_stats_for_season(f"{game_id}.p.{player_id}", False) #Added false so it pulls all stats not just those in the league
            # if success, break out of retry loop
            break
        except requests.exceptions.HTTPError as e:
            print(f"HTTP error on attempt {attempt + 1}: {e}")
            err_text = str(e).lower()
            if attempt == max_retries - 1:
                print("Max retries exceeded.")
                break
            elif "token_expired" in err_text or "oauth" in err_text or "invalid_grant" in err_text or "invalid cookie" in err_text:
                #If token expires lets try to refresh it
                print("Access token expired — refreshing...")
                oauth.refresh_access_token()  #from oauth import
                # then reload query with the updated token
                query = YahooFantasySportsQuery(
                    league_id=league_id,
                    game_code=game_code,
                    game_id=game_id,  
                    yahoo_access_token_json=token_data
                )
                continue  # retry immediately without waiting
            print(f"Waiting {retry_wait_seconds} seconds before retrying...")
            oauth.refresh_access_token()  #from oauth import
            print("Refreshing token")
            # then reload query with the updated token
            query = YahooFantasySportsQuery(
                league_id=league_id,
                game_code=game_code,
                game_id=game_id,  
                yahoo_access_token_json=token_data
            )
            time.sleep(retry_wait_seconds)
        except Exception as e:
            print(f"Other error: {e}")
            if re.search(r"player key.*does not exist", str(e)):
                #if player does not exist (does not have stats to query) just return
                #this was happening for free agents with no stats this year? like toews 3981
                return
    

    #loop through the stats
    for stat in curr_player_q.player_stats.stats:
        for statname in [[0, 'GamesPlayed'], [18, 'GamesStarted'], [19, 'Wins'], [20, 'Losses'], [22, 'GA'], [23, 'GAA'],
                         [24, 'SA'], [25, 'SV'], [26, 'SVPCT'], [27, 'SHO']]:
            #if stat ID matches from list above ^ add it to dictionary under its name ex id 1 -> {Goals: num goals}
            # these numbers correspond to stat id from yahoo 
            # if needed to add - ppg = 6, ppa = 7, shg = 9, sha = 10
            # run this query to test and find others:
            '''
            curr_player_q = query.get_player_stats_for_season(f"{427}.p.{4685}", False) 
            #This will print stats, compare the stat values to their actual stats to determine correct stat_id
            print(curr_player_q.player_stats.stats)
            '''
            #print(stat.stat_id, stat.value)
            if stat.stat_id == statname[0]:
                newStats[statname[1]] = stat.value

    #Check if stats already exist for this player + season
    cur.execute("SELECT playerID FROM goalieStats WHERE playerID = %s AND season = %s", (player_id, str(curr_player_q.player_stats.season)))
    result = cur.fetchone()

    #Check if stats already exist for this player + season
    cur.execute("SELECT playerID FROM playerInfo WHERE playerID = %s", (player_id,))
    results_player_exists = cur.fetchone()

    # If there are no stats for this season, add them
    if result is None:
        if results_player_exists is None:
            #for some reason this player isnt in playerinfo - email problem and skip
            send_email(email_body =("Player did not exist: " + str(player_id) + "\nSkipping in update player stats\nLink to check player ids: https://sports.yahoo.com/nhl/players/5776/"), email_subject = "Player didn't exist notice")
            return
        print("Adding stats for ", player_id, ": ",newStats)
        sqlInto = "playerID, season, "
        sqlInserts = r"%s, %s, "
        sqlValues = (player_id, curr_player_q.player_stats.season)
        for key, val in newStats.items():
            #Add on "goals,"
            sqlInto = sqlInto + key + ", " 
            #Add one %s for each stat we are getting
            sqlInserts += r"%s, "
            #add num goals 
            sqlValues = sqlValues + (val,)  
        sqlFull = "INSERT INTO goalieStats (" + sqlInto[:-2] + ")" + " VALUES (" + sqlInserts[:-2] + ") "
        cur.execute(sqlFull, sqlValues)

    else:
        if not fill_null_only:
            #Delete current stats
            print("Replacing stats for ", player_id, ", new stats: ",newStats)
            cur.execute(
                "DELETE FROM goalieStats WHERE playerid = %s AND season = %s",
                (player_id, str(curr_player_q.player_stats.season))
            )
            sqlInto = "playerID, season, "
            sqlInserts = r"%s, %s, "
            sqlValues = (player_id, curr_player_q.player_stats.season)
            for key, val in newStats.items():
                #Add on "goals,"
                sqlInto = sqlInto + key + ", " 
                #Add one %s for each stat we are getting
                sqlInserts += r"%s, "
                #add num goals 
                sqlValues = sqlValues + (val,)  
            sqlFull = "INSERT INTO goalieStats (" + sqlInto[:-2] + ")" + " VALUES (" + sqlInserts[:-2] + ") "
            print(sqlFull)
            cur.execute(sqlFull, sqlValues)

        else: 
            ...
            # Not using fill null only nightly anyway. Switch from player columns to G columns if ever needed below
            '''
            print("Only filling in stats that are missing for ", player_id, ", from new stats: ",newStats)
            #Determine which columns are empty to be filled out
            cur.execute("""
                SELECT
                    playerid,
                    STRING_AGG(colname, ', ') AS missing_columns
                FROM (
                    SELECT playerid, 'goals' AS colname FROM playerStats WHERE playerid = %s AND season = %s AND goals IS NULL
                    UNION ALL
                    SELECT playerid, 'assists' FROM playerStats WHERE playerid = %s AND season = %s AND assists IS NULL
                    UNION ALL
                    SELECT playerid, 'points' FROM playerStats WHERE playerid = %s AND season = %s AND points IS NULL
                    UNION ALL
                    SELECT playerid, 'plusminus' FROM playerStats WHERE playerid = %s AND season = %s AND plusminus IS NULL
                    UNION ALL
                    SELECT playerid, 'pim' FROM playerStats WHERE playerid = %s AND season = %s AND pim IS NULL
                    UNION ALL
                    SELECT playerid, 'sog' FROM playerStats WHERE playerid = %s AND season = %s AND sog IS NULL
                    UNION ALL
                    SELECT playerid, 'gwg' FROM playerStats WHERE playerid = %s AND season = %s AND gwg IS NULL
                    UNION ALL
                    SELECT playerid, 'ppg' FROM playerStats WHERE playerid = %s AND season = %s AND ppg IS NULL
                    UNION ALL
                    SELECT playerid, 'ppa' FROM playerStats WHERE playerid = %s AND season = %s AND ppa IS NULL
                    UNION ALL
                    SELECT playerid, 'ppp' FROM playerStats WHERE playerid = %s AND season = %s AND ppp IS NULL
                    UNION ALL
                    SELECT playerid, 'shg' FROM playerStats WHERE playerid = %s AND season = %s AND shg IS NULL
                    UNION ALL
                    SELECT playerid, 'sha' FROM playerStats WHERE playerid = %s AND season = %s AND sha IS NULL
                    UNION ALL
                    SELECT playerid, 'shp' FROM playerStats WHERE playerid = %s AND season = %s AND shp IS NULL
                    UNION ALL
                    SELECT playerid, 'hits' FROM playerStats WHERE playerid = %s AND season = %s AND hits IS NULL
                    UNION ALL
                    SELECT playerid, 'blocks' FROM playerStats WHERE playerid = %s AND season = %s AND blocks IS NULL
                    UNION ALL
                    SELECT playerid, 'fow' FROM playerStats WHERE playerid = %s AND season = %s AND fow IS NULL
                    UNION ALL
                    SELECT playerid, 'gamesplayed' FROM playerStats WHERE playerid = %s AND season = %s AND gamesplayed IS NULL
                ) sub
                GROUP BY playerid;
            """, (player_id, str(curr_player_q.player_stats.season)) * 17)
            result = cur.fetchone()
            emptyCols = result[1]
            emptyCols = [item.strip() for item in emptyCols.split(',')]

            #loop through keys in new stats - only add if its a missing column
            for key, val in newStats.items():
                if key.lower() in emptyCols:
                    #update and only fill out null columns
                    sqlFull = "UPDATE playerStats SET " + key + " = " + r"%s" + r" WHERE playerid = %s AND season = %s"
                    sqlValues = (val, player_id, str(curr_player_q.player_stats.season))
                    cur.execute(sqlFull, sqlValues)
            '''
 
    conn.commit()
    cur.close()

def update_matchup_stats(conn, lg_manager, fantasyTeamID, fantasyTeamYahooID, week):
    """
    ...
    """

    print("Start update player stats")

    cur = conn.cursor()

    #why is it doing a new one? is this what was causing refresh errors?
    #Oauth file
    oauthFile = "C:/Users/Noah/Desktop/Code/SQLTutorial/oauth2.json"

    # Create OAuth2 object using your saved credentials
    oauth = OAuth2(None, None, from_file=str(oauthFile))

    # Load the JSON from file - try to switch for it to be from lg manager instead
    with open(lg_manager.token_file, "r") as f:
        token_data = json.load(f)

    # Pass the token data directly
    query = YahooFantasySportsQuery(
        league_id=lg_manager.league_id,
        game_code=lg_manager.game_code,
        game_id=lg_manager.game_id,  
        yahoo_access_token_json=token_data
    )

    #Dictionary where we will store the spots
    #{Goals: Num Goals}
    newStats ={}
    
    #Here we query for matchup stats - but if we get error for too many requests wait 10 minutes and try again
    max_retries = 3
    retry_wait_seconds = 60 * 10
    
    for attempt in range(max_retries):
        try:
            team_key = f"{lg_manager.game_id}.l.{lg_manager.league_id}.t.{fantasyTeamYahooID}"
            # API Call
            # This pulls the stats for this week
            team_stats = query.query(
                f"https://fantasysports.yahooapis.com/fantasy/v2/team/{team_key}/stats;type=week;week={week}",
                ["team", "team_stats", "stats"]
            )
            # if success, break out of retry loop
            print("successfully queried stats")
            break
        except requests.exceptions.HTTPError as e:
            print(f"HTTP error on attempt {attempt + 1}: {e}")
            err_text = str(e).lower()
            if attempt == max_retries - 1:
                print("Max retries exceeded.")
                break
            elif "token_expired" in err_text or "oauth" in err_text or "invalid_grant" in err_text or "invalid cookie" in err_text:
                #If token expires lets try to refresh it
                print("Access token expired — refreshing...")
                oauth.refresh_access_token()  #from oauth import
                # then reload query with the updated token
                query = YahooFantasySportsQuery(
                    league_id=lg_manager.league_id,
                    game_code=lg_manager.game_code,
                    game_id=lg_manager.game_id,  
                    yahoo_access_token_json=token_data
                )
                continue  # retry immediately without waiting
            print(f"Waiting {retry_wait_seconds} seconds before retrying...")
            oauth.refresh_access_token()  #from oauth import
            print("Refreshing token")
            # then reload query with the updated token
            query = YahooFantasySportsQuery(
                league_id=lg_manager.league_id,
                game_code=lg_manager.game_code,
                game_id=lg_manager.game_id,  
                yahoo_access_token_json=token_data
            )
            time.sleep(retry_wait_seconds)
        except Exception as e:
            print(f"Other error: {e}")
            #Maybe can remove this for team query? - will figure out when testing
            if re.search(r"player key.*does not exist", str(e)):
                #if player does not exist (does not have stats to query) just return
                #this was happening for free agents with no stats this year? like toews 3981
                return
    

    #loop through the stats
    for stat in team_stats:
        #this is in format
        #stat.stat_id = 1 (goals)
        #stat.value = 12.0 (number of goals)
        for statname in [[0, 'GamesPlayed'], [1, 'Goals'], [2, 'Assists'], [3, 'Points'], [4, 'PlusMinus'], [5, 'PIM'], [7, 'PPA'],\
                         [8, 'PPP'], [11, 'SHP'], [12, 'GWG'], [14, 'SOG'], [16, 'FOW'], [31, 'Hits'], [32, 'Blocks'],
                         [18, 'GamesStarted'], [19, 'Wins'], [20, 'Losses'], [22, 'GA'], [23, 'GAA'],
                         [24, 'SA'], [25, 'SV'], [26, 'SVPCT'], [27, 'SHO']]:
            #if stat ID matches from list above ^ add it to dictionary under its name ex id 1 -> {Goals: num goals}
            #print(stat.stat_id, stat.value)
            if stat.stat_id == statname[0]:
                newStats[statname[1]] = stat.value
                

    #Check if stats already exist for this week + team
    cur.execute("SELECT weeknum FROM fantasyteamweeks WHERE weeknum = %s AND fantasyteamid = %s", (week, fantasyTeamID))
    result = cur.fetchone()

    # If there are no stats, cant add them - need start and end dates first.
    if result is None:
        print("Error - week + team combo does not exist yet")

    else:
        #Delete current stats
        print("Replacing stats for ", fantasyTeamID, ", week ", week, ", new stats: ",newStats)

        #cur.execute(
        #    "UPDATE fantasyTeamWeeks WHERE fantasyteamid = %s AND week = %s",
        #    (fantasyTeamID, week)
        #)

        sqlSet = ""
        for key, val in newStats.items():
            #Add on "goals = x,"
            #Essentially creating "goals = 6, assists = 4, points  = 10 ..."
            sqlSet = sqlSet + key + " = " + str(val) + ", "
        sqlFull = "UPDATE fantasyteamweeks set " + sqlSet[:-2] + " WHERE weeknum = %s and fantasyteamid = %s"
        print(sqlFull)
        cur.execute(sqlFull, (week, fantasyTeamID))

def update_fantasyTeamWeeks(conn, lg_manager, fantasyTeamID):
    #Updates pickups this week + start and end date of week - for one fantasy team

    # 1. Get manager email
    cur = conn.cursor()
    
    #Get manager email
    cur.execute("SELECT fantasymanageremail FROM fantasyTeams WHERE fantasyTeamID = %s", (fantasyTeamID,))
    result = cur.fetchone()
    managerEmail = result[0] if result else None

    #get yahoo fantasy id
    cur.execute("SELECT fantasyteamyahooid FROM fantasyTeams WHERE fantasyTeamID = %s", (fantasyTeamID,))
    result = cur.fetchone()
    fantasyTeamYahooID = result[0] if result else None

    # 2. How many pickups made from yahoo api - and find current week
    with open(lg_manager.token_file, 'r') as f:
        token_data = json.load(f)

    query = YahooFantasySportsQuery(
        league_id=lg_manager.league_id,
        game_code=lg_manager.game_code,
        yahoo_access_token_json=token_data
    )

    result = query.get_team_matchups(fantasyTeamYahooID)
    matchupnum = 1
    print("UPDATE FANTASY TEAM WEEKS")
    for matchup in result:
        print("MATCHUP ", matchupnum)
        #loop through teams until we get to my team. find number of pickups used
        for team in matchup.teams:
            if team.team_id == fantasyTeamYahooID:
            #if team.managers[0].email == managerEmail or (len(team.managers) > 1 and team.managers[1].email == managerEmail):
                print(str(team.roster_adds.value) + " adds used during " + team.roster_adds.coverage_type + " " + str(team.roster_adds.coverage_value))
                #Adds used
                addsUsed = team.roster_adds.value
                #what Week is it
                week = matchup.week
                pickupsWeek = team.roster_adds.coverage_value
            else:
                #if its not our email its opponent email, get the ID
                opponentYahooFantasyTeamID = team.managers[0].manager_id
                #Get opponent pickups used
                opponentAddsUsed = team.roster_adds.value

        # PICKUPS - only grabbing values for current week. only update if it is current week.
        # may need to investigate pickups remaining from other weeks but does it rly matter? may be fine to leave as is. only current week matters, next week always full pickups
        #Only update pickups if current week. (week for matchup = week that we are determining how many pickups are left for)
        if week == pickupsWeek:

            # 3. How many pickups left (= adds used - adds allowed)
            cur.execute("SELECT pickupsperweek FROM fantasyLeagues WHERE fantasyLeagueID = %s", (lg_manager.league_id,))
            result = cur.fetchone()
            pickupsRemainingYahoo = result[0]-addsUsed if result else None
            opponentPickupsRemainingYahoo = result[0]-opponentAddsUsed if result else None

            # 4. How many pickups left in SQL
            cur.execute("SELECT pickupsremaining FROM fantasyTeamWeeks WHERE fantasyTeamID = %s and weeknum = %s", (fantasyTeamID, week))
            result = cur.fetchone()
            pickupsRemainingSQL = result[0] if result else None
            
            cur.execute("SELECT opponentpickupsremaining FROM fantasyTeamWeeks WHERE fantasyTeamID = %s and weeknum = %s", (fantasyTeamID, week))
            result = cur.fetchone()
            opponentPickupsRemainingSQL = result[0] if result else None

            # 5. Get date range
            startDate = matchup.week_start
            endDate = matchup.week_end

            # 6. Get yahoo fantasyteamid
            #get opponent fantasy id (db, not yahoo)
            cur.execute("SELECT fantasyteamid FROM fantasyTeams WHERE fantasyTeamyahooID = %s and fantasyleagueid = %s", (opponentYahooFantasyTeamID, lg_manager.league_id))
            result = cur.fetchone()
            opponentFantasyTeamID = result[0] if result else None

            # 7. If week doesn't exist yet, create it
            print("Does week exist yet: ", pickupsRemainingSQL)
            if pickupsRemainingSQL is None:
                cur.execute("INSERT INTO fantasyteamweeks (weeknum, fantasyteamid, startdate, enddate, pickupsremaining, opponentfantasyteamid, opponentpickupsremaining) VALUES (%s, %s, %s, %s, %s, %s, %s);", (week, fantasyTeamID, startDate, endDate, pickupsRemainingYahoo, opponentFantasyTeamID, opponentPickupsRemainingYahoo))

            # 8. If week does exist, check if pickups remaining needs to be updated
            if pickupsRemainingSQL == pickupsRemainingYahoo:
                ... # if they are equal do nothing
            else: #update to match yahoo value
                cur.execute("UPDATE fantasyteamweeks SET pickupsremaining = %s WHERE fantasyteamid = %s and weeknum = %s;", (pickupsRemainingYahoo, fantasyTeamID, week))

            if opponentPickupsRemainingSQL == opponentPickupsRemainingYahoo:
                ... # if they are equal do nothing
            else: #update to match yahoo value
                cur.execute("UPDATE fantasyteamweeks SET opponentpickupsremaining = %s WHERE fantasyteamid = %s and weeknum = %s;", (pickupsRemainingYahoo, fantasyTeamID, week))
            print(week, fantasyTeamID, startDate, endDate, pickupsRemainingYahoo, opponentFantasyTeamID, opponentPickupsRemainingYahoo)

        # 9. If week does exist, update score for this week
        print("starting update matchup stats")
        update_matchup_stats(conn, lg_manager, fantasyTeamID, fantasyTeamYahooID, week)
        matchupnum +=1
    


# Update single above
# ------------------------------------------------------------------------------------------------------------------
# Update all below

def update_all_player_data(lg_manager):
    '''
    'Update all player data for all players in Yahoo API -
    '   -Adds new players
    '   -Player info (name)
    '   -Player positions (eligible positions including IR)
    '   -Player picture
    '
    '
    '''
    #This part to establish connection
    connection = None
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)
    #Create cursor
    crsr = connection.cursor()



    #teams = api_manager.exp_cooldown(
     #   lg_manager,
    #    lambda: lg_manager.lg.teams()
    #)

    teamkeys = api_manager.exp_cooldown(
        lg_manager,
        lambda: lg_manager.lg.teams().keys()
    )
    #loop through each roster
    for key in teamkeys:
        #find the team for that key
        #team=api_manager.exp_cooldown(
        #    lg_manager,
        #   lambda: lg_manager.get_lg().to_team(key)
        #)
        #find the roster of that key
        #roster = team.roster()
        roster = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.get_lg().to_team(key).roster()
        )
        #For each player on roster create in player info
        for player in roster:
            #Add player/update name
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_info(connection, player['player_id'], player['name'])
            )

            #For each player create link between PI and their position
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_positions(connection, player['player_id'], player['eligible_positions'])  
            )

            #For each player create link between PI and their position
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_pictures(connection, player['player_id'], lg_manager, True)  
            )

    #loop through all positions - dont need to loop through IR they will be under other positions too
    for p in ['C', 'LW', 'RW', 'D', 'G']: 
        #query yahoo api and add to database in PlayerInfo
        players = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.get_lg().free_agents(p)
        )
        for player in players:
            #Add player/update name
            api_manager.exp_cooldown(
                lg_manager,
                lambda: print("Update all player data: ", player['name'], p)
            )
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_info(connection, player['player_id'], player['name'])
            )

            #For each player create link between PI and their position
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_positions(connection, player['player_id'], player['eligible_positions'])
            )

    connection.commit()

def update_all_player_teams(lg_manager):
    '''
    'Update all player teams for all players in Yahoo API
    '
    '   - note made it through 1437 in one run on fresh (first api call in 2 hrs)
    '
    '''
    #This part to establish connection
    connection = None
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)
    #Create cursor
    crsr = connection.cursor()

    count = 0

    #Get lg removed here
    #***
    #teams = api_manager.exp_cooldown(
    #    lg_manager,
    #    lambda: lg_manager.lg.teams()
    #)

    teamkeys = api_manager.exp_cooldown(
        lg_manager,
        lambda: lg_manager.lg.teams().keys()
    )

    #loop through each roster
    for key in teamkeys:
        #find the team for that key
        #lg = removed here
        #team = api_manager.exp_cooldown(
        #    lambda: lg_manager.lg.to_team(key)
        #)
        #find the roster of that key
        roster = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.to_team(key).roster()
        )
        #roster = team.roster()
        #For each player on roster create in player info
        for player in roster:
            count = count +1
            print("Update all player teams - Roster", str(count))
            if count % 400 == 0:
                print("Reached 400 items, pausing for 3 minutes...")
                time.sleep(3 * 60)  # Sleep for 3 minutes
                #count = 0  # Reset counter after pause
            #For each player create link between PI and their team
            #update_player_team(connection, player['player_id'], lg.player_details(player['player_id'])[0]['editorial_team_abbr'])

            #this calls function update_player_team, and return lg (updates token if needed)
            #lg = lg_manager.get_lg()
            #teamAbbreviation = lg.player_details(player['player_id'])[0]['editorial_team_abbr']
            
            # embed right in function call below
            #teamAbbreviation = api_manager.exp_cooldown(
            #    lg_manager,
            #    lambda p_id: lg_manager.lg.player_details(p_id)[0]['editorial_team_abbr'],
            #    player['player_id']
            #)
            
            #lg = lg_manager.get_lg()
            #lg = apiCall(lg, 10, 3, lg_manager.oauth_sc, lg_manager.game_code, lg_manager.game_id, lg_manager.league_id, update_player_team, connection, player['player_id'], teamAbbreviation)[1]
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_team(connection, player['player_id'], lg_manager.lg.player_details(player['player_id'])[0]['editorial_team_abbr'])
            )
    
    #loop through all positions
    for p in ['C', 'LW', 'RW', 'D', 'G']:
        players = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.free_agents(p)
        )
        
        for player in players:
            count = count +1
            print("Update all player teams - FA", str(count), p)
            api_manager.exp_cooldown(
                lg_manager,
                lambda: print(p, player['player_id'], player['name'])
            )
            
            if count % 400 == 0:
                print("Reached 400 items, pausing for 3 minutes...")
                time.sleep(3 * 60)  # Sleep for 3 minutes 
                #count = 0  # Reset counter after pause    
            #For each player create link between PI and their team
            #
            #lg, league_id, league_type, game_id, oauth_sc
            #lg, cooldown_minutes, max_retries, oauth_sc, game_code, game_id, league_id, f, *args, **kwargs

            #this calls function update_player_team, and return lg (updates token if needed)
            #lg = lg_manager.get_lg()
            #This wrapper seemed to work. It got denied, and after a cooldown worked
            #I think we can remove the one above ? since this includes the logic to refresh token anyway and do cooldown too.
            teamAbbreviation = api_manager.exp_cooldown(
                lg_manager,
                lambda p_id: lg_manager.lg.player_details(p_id)[0]['editorial_team_abbr'],
                player['player_id']
            )

            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_team(connection, player['player_id'], teamAbbreviation)
            )
            #update_player_team(connection, player['player_id'], lg.player_details(player['player_id'])[0]['editorial_team_abbr'])
    connection.commit()

def update_all_player_stats(lg_manager, fill_null_only, yesterday_games_only = True):
    '''
    'Update all player teams for all players in Yahoo API
    '
    '   - fill_null_only - if true will only fill in stats currently null, not overwrite existing
    '   - yesterday_games_only - if true will only update stats for players who played yesterday, False -> update all players in yahoo
    '   - note made it through 1437 in one run on fresh (first api call in 2 hrs)
    '
    '''
    #This part to establish connection
    connection = None
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)
    #Create cursor
    crsr = connection.cursor()

    # Query: get all playerids of players who played yesterday
    query = """
        SELECT DISTINCT pi.playerid
        FROM playerinfo pi
        JOIN playerteams pt ON pi.playerid = pt.playerid
        WHERE EXISTS (
            SELECT 1
            FROM games g
            WHERE 
                (g.hometeamid = pt.teamid OR g.awayteamid = pt.teamid)
                AND g.gamedate = CURRENT_DATE - INTERVAL '1 day'
        );
    """

    crsr.execute(query)
    rows = crsr.fetchall()

    # Convert to a Python set for fast lookup
    players_who_played_yesterday = {row[0] for row in rows}
    #print("Players who played yesterday:", players_who_played_yesterday)

    count = 0

    #Get lg item and use it in wrapper
    #wrap lg.teams() in wrapper
    #teams = api_manager.exp_cooldown(
    #            lg_manager,
    #            lambda: lg_manager.lg.teams()
    #        )

    teamkeys = api_manager.exp_cooldown(
        lg_manager,
        lambda: lg_manager.lg.teams().keys()
    )
    #loop through each roster
    for key in teamkeys:
        #find the team for that key
        ''' #combine these so if we have to refresh api we get team refreshed too
        team=api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.to_team(key)
        )
        #find the roster of that key
        roster = api_manager.exp_cooldown(
            lg_manager,
            lambda: team.roster()
        )
        '''
        roster = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.to_team(key).roster()
        )
        #roster = team.roster()
        
        #For each player on roster create in player info
        for player in roster:
            #Skip goalies for now - will have to add goalie stats table
            if "G" in player['eligible_positions']:
                continue
            #Skip if they didnt play yesterday
            if yesterday_games_only and player['player_id'] not in players_who_played_yesterday:
                print("Skipping didnt play yesterday")
                continue

            count = count +1
            api_manager.exp_cooldown(
                lg_manager,
                lambda: print("Update all player stats - Roster", str(count), " Team Key: ", key, player['player_id'], player['name'])
            )
            
            if count % 100 == 0:
                print("Reached ", count," stats updated, pausing for 4 minutes...")
                time.sleep(4 * 60)  # Sleep for 3 minutes
            #For each player update stats
            #do it in wrapper for try except logic
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_stats(connection, player['player_id'], lg_manager.league_id, lg_manager.game_code, lg_manager.game_id, fill_null_only, lg_manager)
            )
            #update_player_stats(connection, player['player_id'], lg_manager.league_id, lg_manager.game_code, lg_manager.game_id, fill_null_only)
            
    
    #loop through all positions
    for p in ['C', 'LW', 'RW', 'D']:
        #query yahoo api and add to database in PlayerInfo
        players = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.free_agents(p)
        )
        for player in players:
            #Skip if they didnt play yesterday
            if yesterday_games_only and player['player_id'] not in players_who_played_yesterday:
                print("Skipping didnt play yesterday")
                continue

            count = count +1
            print("FA", str(count))
            api_manager.exp_cooldown(
                lg_manager,
                lambda: print("Update all player stats - FA", str(count), player['player_id'], player['name'])
            )
            
            if count % 100 == 0:
                print("Reached ", count, " stats updated, pausing for 4 minutes...")
                time.sleep(4 * 60)  # Sleep for 4 minutes  
            #For each player create link between PI and their team
            #wrapped with exp_cooldown
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_stats(connection, player['player_id'], lg_manager.league_id, lg_manager.game_code, lg_manager.game_id, fill_null_only, lg_manager)
            )
            #update_player_stats(connection, player['player_id'], lg_manager.league_id, lg_manager.game_code, lg_manager.game_id, fill_null_only)
    connection.commit()

def update_all_goalie_stats(lg_manager, fill_null_only):
    '''
    'Update all player teams for all players in Yahoo API
    '
    '   - note made it through 1437 in one run on fresh (first api call in 2 hrs)
    '
    '''
    #This part to establish connection
    connection = None
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)
    #Create cursor
    crsr = connection.cursor()

    count = 0

    #Get lg item and use it in wrapper
    #wrap lg.teams() in wrapper
    #teams = api_manager.exp_cooldown(
    #            lg_manager,
    #            lambda: lg_manager.lg.teams()
    #        )

    teamkeys = api_manager.exp_cooldown(
        lg_manager,
        lambda: lg_manager.lg.teams().keys()
    )
    #loop through each roster
    for key in teamkeys:
        #find the team for that key
        ''' #combine these so if we have to refresh api we get team refreshed too
        team=api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.to_team(key)
        )
        #find the roster of that key
        roster = api_manager.exp_cooldown(
            lg_manager,
            lambda: team.roster()
        )
        '''
        roster = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.to_team(key).roster()
        )
        #roster = team.roster()
        
        #For each player on roster create in player info
        for player in roster:
            #Skip goalies for now - will have to add goalie stats table
            if "G" not in player['eligible_positions']:
                continue
            count = count +1
            api_manager.exp_cooldown(
                lg_manager,
                lambda: print("Update all goalie stats - Roster", str(count), " Team Key: ", key, player['player_id'], player['name'])
            )
            
            if count % 100 == 0:
                print("Reached ", count," stats updated, pausing for 4 minutes...")
                time.sleep(4 * 60)  # Sleep for 3 minutes
            #For each player update stats
            #do it in wrapper for try except logic
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_goalie_stats(connection, player['player_id'], lg_manager.league_id, lg_manager.game_code, lg_manager.game_id, fill_null_only, lg_manager)
            )
            #update_player_stats(connection, player['player_id'], lg_manager.league_id, lg_manager.game_code, lg_manager.game_id, fill_null_only)
            
    
    #loop through all positions
    for p in ['G']:
        #query yahoo api and add to database in PlayerInfo
        players = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.free_agents(p)
        )
        for player in players:
            count = count +1
            print("FA", str(count))
            api_manager.exp_cooldown(
                lg_manager,
                lambda: print("Update all goalie stats - FA", str(count), player['player_id'], player['name'])
            )
            
            if count % 100 == 0:
                print("Reached ", count, " stats updated, pausing for 4 minutes...")
                time.sleep(4 * 60)  # Sleep for 4 minutes  
            #For each player create link between PI and their team
            #wrapped with exp_cooldown
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_goalie_stats(connection, player['player_id'], lg_manager.league_id, lg_manager.game_code, lg_manager.game_id, fill_null_only, lg_manager)
            )
            #update_player_stats(connection, player['player_id'], lg_manager.league_id, lg_manager.game_code, lg_manager.game_id, fill_null_only)
    connection.commit()

def update_all_fantasy_teams_info(lg_manager):
    '''
    'Update all fantasy team names
    '
    '
    '''
    #This part to establish connection
    connection = None
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)
    #Create cursor
    #crsr = connection.cursor()

    #combined these two
    #teams = api_manager.exp_cooldown(
    #    lg_manager,
    #    lambda: lg_manager.lg.teams()
    #)
    #loop through each roster

    teamkeys = api_manager.exp_cooldown(
        lg_manager,
        lambda: lg_manager.lg.teams().keys()
    )

    for key in teamkeys:
        #combined
        '''
        #find the team for that key
        team=api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.to_team(key)
        )
        
        #team_details = team.details()
        team_details = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.to_team(key).details()
        )
        api_manager.exp_cooldown(
            lg_manager,
            lambda: update_fantasy_team_info(connection, team_details['team_id'], team_details['name'], lg_manager)
        )
        '''
        try:
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_fantasy_team_info(connection, lg_manager.lg.to_team(key).details()['team_id'], lg_manager.lg.to_team(key).details()['name'], lg_manager, lg_manager.lg.to_team(key).details()['managers'][0]['manager']['email'])
            )
        except:
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_fantasy_team_info(connection, lg_manager.lg.to_team(key).details()['team_id'], lg_manager.lg.to_team(key).details()['name'], lg_manager)
            )

    connection.commit()

def update_all_player_fantasy_teams(lg_manager):
    '''
    'Update all player teams for all players in Yahoo API 
    ' also update which fantasy team they are on
    '
    '   - note made it through 1437 in one run on fresh (first api call in 2 hrs)
    '   - doing 300 then pause for 5 mins to not overuse API
    '
    '''
    #This part to establish connection
    connection = None
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)
    #Create cursor
    crsr = connection.cursor()

    count = 0

    #wrap lg.teams() in wrapper
    teams = api_manager.exp_cooldown(
                lg_manager,
                lambda: lg_manager.lg.teams()
            )

    #loop through each roster
    for key in teams:
        #find the team for that key
        #team=api_manager.exp_cooldown(
        #    lg_manager,
        #    lambda: lg_manager.lg.to_team(key)
        #)
        #Get team details from api (used to access team name)
        #teamdet=api_manager.exp_cooldown(
        #    lg_manager,
        #    lambda: lg_manager.lg.to_team(key).details()
        #)
        #find the roster of that key
        roster = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.to_team(key).roster()
        )
        #For each player on roster create in player info
        for player in roster:

            #counter to ensure we dont overuse api - pause if neccissary
            count = count +1
            api_manager.exp_cooldown(
                lg_manager,
                lambda: print("Update all player fantasy teams - Roster ", str(count), player['player_id'], player['name'])
            )
            if count % 1200 == 0:
                print("Reached 1200 items, pausing for 3 minutes...")
                time.sleep(3 * 60)  # Sleep for 3 minutes 
                #count = 0  # Reset counter after pause

            #For each player create link between PI and their Fantasy Team in this league
            #update_player_fantasy_team(connection, player['player_id'], league_id, teamdet['name'])

            ''' - this was working but going back to the old call - think this avoided prev errors
            team_name = api_manager.exp_cooldown(
                lg_manager,
                lambda key=key: lg_manager.lg.to_team(key).details()['name']
            )

            api_manager.exp_cooldown(
                lg_manager,
                lambda player=player, team_name=team_name: update_player_fantasy_team(
                    connection,
                    player['player_id'],
                    lg_manager.league_id,
                    team_name
                )
            )
            '''

            #Prev using just this and not team_name seperate line? thought this was a fix before? trying old one?
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_fantasy_team(connection, player['player_id'], lg_manager.league_id, lg_manager.lg.to_team(key).details()['name'])
            )


    #loop through all positions
    for p in ['C', 'LW', 'RW', 'D', 'G']:
        players = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.free_agents(p)
        )
        #query yahoo api and add to database in PlayerInfo
        for player in players:

            #counter to ensure we dont overuse api - pause if neccissary
            count = count +1
            api_manager.exp_cooldown(
                lg_manager,
                lambda: print("Update all player fantasy teams - FA ", str(count), p, player['player_id'], player['name'])
            )
            if count % 1200 == 0:
                print("Reached 1200 items, pausing for 3 minutes...")
                time.sleep(3 * 60)  # Sleep for 3 minutes 
                #count = 0  # Reset counter after pause    

            #these are free agents so remove from team if they were on one
            #update_player_fantasy_team(connection, player['player_id'], league_id, "REMOVE")
            api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_fantasy_team(connection, player['player_id'], lg_manager.league_id, "REMOVE")
            )
    
    #Do the same for waivers as we did for FA - in future maybe have a value in here to indicate we cant pick them up?
    players = api_manager.exp_cooldown(
            lg_manager,
            lambda: lg_manager.lg.waivers()
        )
    #query yahoo api and add to database in PlayerInfo
    for player in players:

        #counter to ensure we dont overuse api - pause if neccissary
        count = count +1
        api_manager.exp_cooldown(
            lg_manager,
            lambda: print("Update all player fantasy teams - FA (waivers)", str(count), p, player['player_id'], player['name'])
        )
        if count % 1200 == 0:
            print("Reached 1200 items, pausing for 3 minutes...")
            time.sleep(3 * 60)  # Sleep for 3 minutes 
            #count = 0  # Reset counter after pause    

        #these are free agents so remove from team if they were on one
        #update_player_fantasy_team(connection, player['player_id'], league_id, "REMOVE")
        api_manager.exp_cooldown(
            lg_manager,
            lambda: update_player_fantasy_team(connection, player['player_id'], lg_manager.league_id, "REMOVE")
        )

    connection.commit()

def update_all_fantasyteamweeks(lg_manager):
    #This part to establish connection
    connection = None
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)
    #Create cursor
    #crsr = connection.cursor()

    # 1. Get teams that have determine pickups on
    cur = connection.cursor()
    #Only loop through teams we are determining pickups for
    cur.execute("SELECT fantasyteamid FROM fantasyteams WHERE determinepickups and fantasyleagueID = %s", (lg_manager.league_id,))

    # --- Changed this to all teams. want to get all weekly stats so we can compare. not only teams we are doing pickups for
    #cur.execute("SELECT fantasyteamid FROM fantasyteams WHERE fantasyleagueID = %s", (lg_manager.league_id,))
    
    result = cur.fetchall()
    fantasyteam_ids = [row[0] for row in result]

    for id in fantasyteam_ids:
        print("RUN FOR ID: ",id)
        api_manager.exp_cooldown(
            lg_manager,
            lambda: update_fantasyTeamWeeks(connection, lg_manager, id)
        )


        current_date = date.today()
        #We also need to add the week for our opponent. That way we can predict matchup scores.
        cur.execute(
            """
            SELECT opponentFantasyTeamID
            FROM fantasyTeamWeeks
            WHERE fantasyTeamID = %s
            AND %s BETWEEN startDate AND endDate
            """,
            (id, current_date)
        )
        opponentIDCurrentWeek = cur.fetchone()[0]
        #Also update weeks for opponent id
        api_manager.exp_cooldown(
            lg_manager,
            lambda: update_fantasyTeamWeeks(connection, lg_manager, opponentIDCurrentWeek)
        )

    connection.commit()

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
    df['droppable'] = df['droppable'].astype(str).str.upper().isin(['T','TRUE','1','YES'])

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

        # Get current droppable from DB via join
        cur.execute(
            """
            SELECT pft.droppable
            FROM playerFantasyTeams pft
            JOIN fantasyteams ft ON pft.fantasyteamid = ft.fantasyteamid
            JOIN fantasyleagues fl ON ft.fantasyleagueid = fl.fantasyleagueid AND ft.gameid = fl.gameid
            WHERE pft.playerid = %s
            AND pft.fantasyteamid = %s
            AND fl.fantasyleagueid = %s
            AND fl.gameid = %s;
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
                UPDATE playerFantasyTeams pft
                SET droppable = %s
                FROM fantasyteams ft
                JOIN fantasyleagues fl 
                ON ft.fantasyleagueid = fl.fantasyleagueid 
                AND ft.gameid = fl.gameid
                WHERE pft.fantasyteamid = ft.fantasyteamid
                AND pft.playerid = %s
                AND fl.fantasyleagueid = %s
                AND fl.gameid = %s;
                """,
                (droppable_new, player_id, lg_manager.league_id, lg_manager.game_id)
            )

    connection.commit()
    cur.close()
    connection.close()
    print(f"Droppable flags updated for league {lg_manager.league_id}, game {lg_manager.game_id}")

def overwrite_myteamsheet_from_sql():
    """
    Fetch data from SQL view 'v_dashboard_myteam' and overwrite
    the Google Sheet tab 'v_dashboard_myteam'.
    """
    import pandas as pd
    import gspread
    import psycopg2
    from oauth2client.service_account import ServiceAccountCredentials
    from config import config  # your DB connection params

    # --- Connect to PostgreSQL ---
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)

    # --- Read data from SQL view ---
    query = "SELECT * FROM v_dashboard_myteam;"
    df = pd.read_sql(query, connection)  # requires psycopg2 + pandas

    # --- Google Sheets setup ---
    scope = ["https://spreadsheets.google.com/feeds",
             "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("fantasyService.json", scope)
    client = gspread.authorize(creds)

    # Open sheet & tab (hard-coded)
    sheet = client.open("FantasyApp").worksheet("v_dashboard_myteam")

    # --- Clear existing sheet ---
    sheet.clear()

    # --- Write headers ---
    sheet.append_row(list(df.columns))

    # --- Replace NaNs ---
    df = df.fillna('')

    # --- Write data rows ---
    rows = df.values.tolist()
    if rows:
        sheet.append_rows(rows)

        connection.close()
    print(f"Sheet 'v_dashboard_myteam' overwritten with {len(df)} rows from SQL view.")


    """
    Fetch data from SQL view 'v_dashboard_myteam' and overwrite
    the Google Sheet tab 'v_dashboard_myteam'.
    """
    import pandas as pd
    import gspread
    import psycopg2
    from oauth2client.service_account import ServiceAccountCredentials
    from config import config  # your DB connection params

    # --- Connect to PostgreSQL ---
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)

    # --- Read data from SQL view ---
    query = "SELECT * FROM v_dashboard_myteam;"
    df = pd.read_sql(query, connection)  # requires psycopg2 + pandas

    # --- Google Sheets setup ---
    scope = ["https://spreadsheets.google.com/feeds",
             "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("fantasyService.json", scope)
    client = gspread.authorize(creds)

    # Open sheet & tab (hard-coded)
    sheet = client.open("FantasyApp").worksheet("v_dashboard_myteam")

    # --- Clear existing sheet ---
    sheet.clear()

    # --- Write headers ---
    sheet.append_row(list(df.columns))

    # --- Replace NaNs ---
    df = df.fillna('')

    # --- Write data rows ---
    rows = df.values.tolist()
    if rows:
        sheet.append_rows(rows)

        connection.close()
    print(f"Sheet 'v_dashboard_myteam' overwritten with {len(df)} rows from SQL view.")

def overwrite_sheet_from_view(tab_name, view_name, sheet_name = "FantasyApp"):      
    """
    Fetch data from SQL view view_name and overwrite
    the Google Sheet sheet_name, tab_name with that data.
    """
    import pandas as pd
    import gspread
    import psycopg2
    from oauth2client.service_account import ServiceAccountCredentials
    from config import config  # your DB connection params

    # --- Connect to PostgreSQL ---
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)

    # --- Read data from SQL view ---
    query = f"SELECT * FROM {view_name};"
    df = pd.read_sql(query, connection)  # requires psycopg2 + pandas

    # --- Google Sheets setup ---
    scope = ["https://spreadsheets.google.com/feeds",
             "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("fantasyService.json", scope)
    client = gspread.authorize(creds)

    # Open sheet & tab (hard-coded)
    sheet = client.open(sheet_name).worksheet(tab_name)

    # --- Clear existing sheet ---
    sheet.clear()

    # --- Write headers ---
    sheet.append_row(list(df.columns))

    # --- Replace NaNs ---
    df = df.fillna('')
    #print(df.head())

    # Any column named with 'date' included will be cast to a string
    date_cols = [col for col in df.columns if "date" in col.lower()]

    for col in date_cols:
        if col in df.columns:
            df[col] = df[col].astype(str)

    # --- Write data rows ---
    rows = df.values.tolist()
    print(rows)
    if rows:
        sheet.append_rows(rows)
        connection.close()
    print(f"Sheet '{sheet_name}', tab '{tab_name}' overwritten with {len(df)} rows from {view_name}")

'''
#This part to establish connection for testing - connection will be established inside functions mostly
connection = None
params = config()
print("Connecting to the postgreSQL database ...")
connection = psycopg2.connect(**params)
#update_player_team(connection, 8279, "NJ")

update_player_stats(connection, 8279, 59666, 'nhl', 427)


#Connect to yahoo api
#can run up to here and then it will open a yahoo window with our access code
#this also automatically populated our oauth2.json with access token and refresh token
sc = OAuth2(None, None, from_file='oauth2.json')
#get game object
gm = yfa.Game(sc, 'nhl')
#leagues = gm.league_ids()
#print(leagues)
#im in multiple leagues but current hockey is 427.l.59666
#get league object
lg = gm.to_league('427.l.59666')

update_player_stats(conn, player_id, league_id, game_code, game_id, fill_null_only)

#update_fantasy_team_info(connection, 10, 61156, "tkatchuk updated", 453)
#update_all_fantasy_teams_info(lg, 61156, 453)
#update_player_fantasy_team(connection, 8279, 61156, 'Super Tkachuk')
#update_player_fantasy_team(connection, 8279, 61156, 'REMOVE')
#update_all_player_teams(lg)
'''
