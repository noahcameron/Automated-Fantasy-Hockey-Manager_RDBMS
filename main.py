
import psycopg2

#from config file import config function
from config import config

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
        crsr.close()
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
    connect()


#connection = psycopg2.connect(host="localhost", port="5432", database="NHL_db", password ="Itnol.p.323811794")