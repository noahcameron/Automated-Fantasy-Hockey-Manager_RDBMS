from configparser import ConfigParser

'''
Essentially this function reads the file name, in the section given
it will create a dictionary with the values user: username password: password, etc...
'''
def config(filename="database.ini", section="postgresql"):
    # create parser
    parser = ConfigParser()
    # read config file
    parser.read(filename)
    # dictionary to be filled
    db = {}
    if parser.has_section(section):
        params = parser.items(section)
        # loop through params in the section
        for param in params:
            # for each dictionary[param name] = param value
            db[param[0]] = param[1]
    else:
        raise Exception('Section{0} is not found in the {1} file'.format(section, filename))
    return(db)

config()