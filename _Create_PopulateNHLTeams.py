
import psycopg2
import json

'''
This python program loops through the team info below (produced by ChatGPT) and will fill out the teams table in
our database NHL_db. 

Created 08/09/2025 by Noah Cameron
'''

#from config file import config function
from config import config

teams = [
    ["Anaheim Ducks", "Anaheim", "Ducks", ["ANA"]],
    #["Arizona Coyotes", "Arizona", "Coyotes", ["ARI"]],
    ["Boston Bruins", "Boston", "Bruins", ["BOS"]],
    ["Buffalo Sabres", "Buffalo", "Sabres", ["BUF"]],
    ["Calgary Flames", "Calgary", "Flames", ["CGY"]],
    ["Carolina Hurricanes", "Carolina", "Hurricanes", ["CAR"]],
    ["Chicago Blackhawks", "Chicago", "Blackhawks", ["CHI"]],
    ["Colorado Avalanche", "Colorado", "Avalanche", ["COL"]],
    ["Columbus Blue Jackets", "Columbus", "Blue Jackets", ["CBJ"]],
    ["Dallas Stars", "Dallas", "Stars", ["DAL"]],
    ["Detroit Red Wings", "Detroit", "Red Wings", ["DET"]],
    ["Edmonton Oilers", "Edmonton", "Oilers", ["EDM"]],
    ["Florida Panthers", "Florida", "Panthers", ["FLA"]],
    ["Los Angeles Kings", "Los Angeles", "Kings", ["LAK"]],
    ["Minnesota Wild", "Minnesota", "Wild", ["MIN"]],
    ["Montreal Canadiens", "Montreal", "Canadiens", ["MTL"]],
    ["Nashville Predators", "Nashville", "Predators", ["NSH"]],
    ["New Jersey Devils", "New Jersey", "Devils", ["NJD", "NJ"]],
    ["New York Islanders", "New York", "Islanders", ["NYI"]],
    ["New York Rangers", "New York", "Rangers", ["NYR"]],
    ["Ottawa Senators", "Ottawa", "Senators", ["OTT"]],
    ["Philadelphia Flyers", "Philadelphia", "Flyers", ["PHI"]],
    ["Pittsburgh Penguins", "Pittsburgh", "Penguins", ["PIT"]],
    ["San Jose Sharks", "San Jose", "Sharks", ["SJS", "SJ"]],
    ["Seattle Kraken", "Seattle", "Kraken", ["SEA"]],
    ["St. Louis Blues", "St. Louis", "Blues", ["STL"]],
    ["Tampa Bay Lightning", "Tampa Bay", "Lightning", ["TBL", "TB"]],
    ["Toronto Maple Leafs", "Toronto", "Maple Leafs", ["TOR"]],
    ["Utah Hockey Club", "Utah", "Hockey Club", ["UTA"]],
    ["Vancouver Canucks", "Vancouver", "Canucks", ["VAN"]],
    ["Vegas Golden Knights", "Vegas", "Golden Knights", ["VGK"]],
    ["Washington Capitals", "Washington", "Capitals", ["WSH"]],
    ["Winnipeg Jets", "Winnipeg", "Jets", ["WPG"]]
]

#Connect to SQL DB
def connect():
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
    #this is basically saying catch exception of type 'exception' or 'psycopg2.databaseError' and print them
    except(Exception, psycopg2.DatabaseError) as error:
        print(error)
    finally:
        #Close connection after were done (if connection was successful)
        if connection is not None:
            connection.close()
            print('Database connection terminated.')

#Write now this adds all teams  
def populateTeamsTable():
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
        for n in range(len(teams)):
            sql = """INSERT INTO teams (TeamID, FullName, City, TeamMascot, Abbrevation, AbbrevationsAll) VALUES (%s, %s, %s, %s, %s, %s);"""
            print(sql)
            print("INSERT INTO teams (TeamID, FullName, City, TeamMascot, Abbrevation, AbbrevationsAll) VALUES ({0}, '{1}', '{2}', '{3}', '{4}', {5}');".format(n+1, teams[n][0],teams[n][1],teams[n][2],teams[n][3][0], json.dumps(teams[n][3])))
            crsr.execute(sql, (n+1, teams[n][0],teams[n][1],teams[n][2],teams[n][3][0], teams[n][3]))
        connection.commit()
    #this is basically saying catch exception of type 'exception' or 'psycopg2.databaseError' and print them
    except(Exception, psycopg2.DatabaseError) as error:
        print(error)
    finally:
        #Close connection after were done (if connection was successful)
        if connection is not None:
            connection.close()
            print('Database connection terminated.')

#this means only run if this script is run directly, not when imported in another script
#doesnt actually matter if the python file is main or not - this is just convention for its run directly
if __name__ == "__main__":
    #populateTeamsTable()
    ...

