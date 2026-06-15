'''
This python program loops through and creates the games table using nhl schedule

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
import pandas as pd

# Read Excel file (first sheet by default)
df = pd.read_excel('C:/Users/Noah/Desktop/Code/SQLTutorial/Data/nhl-202526-asplayed.xlsx', sheet_name='Original Schedule')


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

    i = 0
    # Loop through rows as Series
    for index, row in df.iterrows():
        print(f"Row {index}:")
        #print(row['Date'].date(), row['Home'], row['Visitor'])  # access columns by name

        #Query team ID of home team
        crsr.execute("SELECT teamid FROM teams WHERE %s = FullName", (row['Home'],))
        HomeTeamID = crsr.fetchone()[0] #note this will throw error for query with no results
        #query team ID of away team
        crsr.execute("SELECT teamid FROM teams WHERE %s = FullName", (row['Visitor'],))
        AwayTeamID = crsr.fetchone()[0] #note this will throw error for query with no results

        crsr.execute("INSERT INTO games (gamedate, hometeamid, awayteamid) VALUES (%s, %s, %s);", (row['Date'], HomeTeamID, AwayTeamID))

        print(row['Home'], HomeTeamID, row['Visitor'], AwayTeamID)


    connection.commit()
#this is basically saying catch exception of type 'exception' or 'psycopg2.databaseError' and print them
except(Exception, psycopg2.DatabaseError) as error:
    print(error)
finally:
    #Close connection after were done (if connection was successful)
    if connection is not None:
        connection.close()
        print('Database connection terminated.')
        