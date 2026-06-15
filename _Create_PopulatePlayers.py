'''
This python program loops through all rostered and free agent players in yahoo api. Will fill out the playersInfo table in NHL_db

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

#Static values
# Differing from main branch - IDs for Victor's Leagues
leagueName = "Victor's League"
LID_global = '8674'
GID_global = '453'
leagueType = 'nhl'
managerEmail = 'noah7cameron@gmail.com'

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

#print(lg.stat_categories())
#print(lg.free_agents('C'))
#print(team.roster())


#Write now this adds all teams  
try:
    connection = None
    params = config()
    print("Connecting to the postgreSQL database ...")
    connection = psycopg2.connect(**params)

    #Create cursor
    crsr = connection.cursor()
    print('PostgreSQL database version: ')
    crsr.execute('SELECT version()')
    db_version = crsr.fetchone()
    print(db_version)

    teams = lg.teams()
    #loop through each roster
    for key in teams.keys():
        #find the team for that key
        team=lg.to_team(key)
        #find the roster of that key
        roster = team.roster()
        #For each player on roster create in player info
        for player in roster:
            #print(player['player_id'])
            #print(player['name'])
            sql = """INSERT INTO playerInfo (PlayerID, PlayerName) VALUES (%s, %s) ON CONFLICT DO NOTHING;"""
            print(sql)
            print(player['player_id'], player['name'])
            crsr.execute(sql, (player['player_id'], player['name']))

            #For each player create link between PI and their fantasy team in this league
            ...

            #For each player create link between PI and their position
            for position in player['eligible_positions']:
                for def_position in [['LW', 1],['C', 2],['RW', 3],['D', 4],['G', 5], ['IR', 6], ['IR+', 7], ['O', 8], ['DTD', 9], ['IR-LT', 10]]:
                    if position == def_position[0]:
                        sql = """INSERT INTO playerPositions (PlayerID, PositionID) VALUES (%s, %s) ON CONFLICT DO NOTHING;"""
                        print(sql)
                        print(player['player_id'], def_position[1])
                        crsr.execute(sql, (player['player_id'], def_position[1]))
    
    #loop through all positions
    for p in ['C', 'LW', 'RW', 'D', 'IR', 'IR+', 'O', 'DTD', 'IR-LT']:
        #query yahoo api and add to database in PlayerInfo
        for player in lg.free_agents(p):
            #print(player['player_id'])
            #print(player['name'])
            sql = """INSERT INTO playerInfo (PlayerID, PlayerName) VALUES (%s, %s) ON CONFLICT DO NOTHING;"""
            print(sql)
            print(player['player_id'], player['name'])
            crsr.execute(sql, (player['player_id'], player['name']))
            #For each player create link between PI and their position
            for position in player['eligible_positions']:
                for def_position in [['LW', 1],['C', 2],['RW', 3],['D', 4],['G', 5], ['IR', 6], ['IR+', 7], ['O', 8], ['DTD', 9], ['IR-LT', 10]]:
                    if position == def_position[0]:
                        sql = """INSERT INTO playerPositions (PlayerID, PositionID) VALUES (%s, %s) ON CONFLICT DO NOTHING;"""
                        print(sql)
                        print(player['player_id'], def_position[1])
                        crsr.execute(sql, (player['player_id'], def_position[1]))

    connection.commit()
#this is basically saying catch exception of type 'exception' or 'psycopg2.databaseError' and print them
except(Exception, psycopg2.DatabaseError) as error:
    print(error)
finally:
    #Close connection after were done (if connection was successful)
    if connection is not None:
        connection.close()
        print('Database connection terminated.')
