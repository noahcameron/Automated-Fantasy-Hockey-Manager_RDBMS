
import yahoo_fantasy_api as yfa
from pathlib import Path
from yfpy.query import YahooFantasySportsQuery
from yahoo_oauth import OAuth2
import time
import _Update_Functions

# api_manager.py
class LeagueManager:
    def __init__(self, oauth_sc, game_code, game_id, league_id, token_file):
        '''
        Now we dont need to pass all these items as variables 
        League Manager will maintain all these 
        We just need to create and pass the LeagueManager item
        '''
        self.oauth_sc = oauth_sc
        if oauth_sc is not None:
            self.oauth_sc.refresh_access_token()
        self.game_code = game_code
        self.game_id = game_id
        self.league_id = league_id
        self.token_file = token_file

        if oauth_sc is not None:
            #Connect based on the above inside of lg
            self.gm = yfa.Game(self.oauth_sc, self.game_code) 
            yahooConnectionString = str(self.game_id) + ".l." + str(self.league_id)
            try:
                # lightweight API call to check token validity
                self.lg = self.gm.to_league(yahooConnectionString)
            except RuntimeError as e:
                err_text = str(e).lower()
                #If these errors we need to refresh
                if "token_expired" in err_text or "invalid_grant" in err_text or "oauth" in err_text or "cookie" in err_text:
                    print("Token expired — refreshing...")
                    self.oauth_sc.refresh_access_token()
                    gm = yfa.Game(self.oauth_sc, self.game_code) 
                    yahooConnectionString = str(self.game_id) + ".l." + str(self.league_id)
                    self.lg = gm.to_league(yahooConnectionString)
                #If denied or rating limit -exponential backoff (wait 1, 2, 4, 8, 16, 32 mins then retry)
                elif "denied" in err_text or "rating" in err_text:
                    for i in range(6):
                        print("Request denied, pausing for ", 2**i, " minutes")
                        time.sleep(2**i * 60)
                        try:
                            self.oauth_sc.refresh_access_token()
                            gm = yfa.Game(self.oauth_sc, self.game_code) 
                            yahooConnectionString = str(self.game_id) + ".l." + str(self.league_id)
                            self.lg = gm.to_league(yahooConnectionString)
                            self.lg.settings()  # retry
                            break  # success, exit the loop
                        except RuntimeError:
                            continue  # try again on failure
                else:
                    raise  # re-raise if it’s a different error

    def refresh_if_needed(self):
        '''
        This will refresh the token if needed
        '''
        try:
            # lightweight API call to check token validity
            self.lg.settings()
        except RuntimeError as e:
            err_text = str(e).lower()
            #If these errors we need to refresh
            if "token_expired" in err_text or "invalid_grant" in err_text or "oauth" in err_text or "cookie" in err_text:
                print("Token expired — refreshing...")
                self.oauth_sc.refresh_access_token()
                gm = yfa.Game(self.oauth_sc, self.game_code) 
                yahooConnectionString = str(self.game_id) + ".l." + str(self.league_id)
                self.lg = gm.to_league(yahooConnectionString)
            #If denied or rating limit -exponential backoff (wait 1, 2, 4, 8, 16, 32 mins then retry)
            elif "denied" in err_text or "rating" in err_text:
                for i in range(6):
                    print("Request denied, pausing for ", 2**i, " minutes")
                    time.sleep(2**i * 60)
                    try:
                        self.oauth_sc.refresh_access_token()
                        gm = yfa.Game(self.oauth_sc, self.game_code) 
                        yahooConnectionString = str(self.game_id) + ".l." + str(self.league_id)
                        self.lg = gm.to_league(yahooConnectionString)
                        self.lg.settings()  # retry
                        break  # success, exit the loop
                    except RuntimeError:
                        continue  # try again on failure
            else:
                _Update_Functions.send_email(email_body ="Failed", email_subject = "Failed")
                raise  # re-raise if it’s a different error
        

    def get_lg(self):
        '''
        Run this to always get a fresh token
        It will update token if needed then return the lg item
        '''
        self.refresh_if_needed()
        return self.lg

    def __getattr__(self, name):
        """
        Called when an attribute/method is accessed that doesn't exist
        on LeagueManager — we forward it to `self.lg` after refreshing.
        """
        self.refresh_if_needed()
        return getattr(self.lg, name)
    
def exp_cooldown(lg_manager, f, *args, **kwargs):
    '''
    This will exponentially cooldown and continually try rerunning a function that seems to be failing

    EVERYTHING IS WRAPPED IN THIS:
    Using this to essentially wrap any api call in my whole program for the try, except logic.
    Even non direct api calls can get denied after ive already called an pulled json data???
    ex player[player_id] or team[team_id]?? when im looping through JSON results

    you can use it to run any line in this format even if it doesnt require a function with input by using lambda to set that line as a function:
    
    api_manager.exp_cooldown(
                lg_manager,
                lambda: print("Update all player fantasy teams - FA ", str(count), p, player['player_id'], player['name'])
            )

    OR with an actual function call:

    api_manager.exp_cooldown(
                lg_manager,
                lambda: update_player_fantasy_team(connection, player['player_id'], lg_manager.league_id, teamdet['name'])
            )
    '''
    try:
        # lightweight API call to check token validity
        output = f(*args, **kwargs)
        return(output)
    except RuntimeError as e:
        err_text = str(e).lower()
        #If these errors we need to refresh
        if "token_expired" in err_text or "invalid_grant" in err_text or "oauth" in err_text or "cookie" in err_text:
            '''
            print("Token expired — refreshing...")
            lg_manager.oauth_sc.refresh_access_token()
            gm = yfa.Game(lg_manager.oauth_sc, lg_manager.game_code) 
            yahooConnectionString = str(lg_manager.game_id) + ".l." + str(lg_manager.league_id)
            lg_manager.lg = gm.to_league(yahooConnectionString)
            '''

            for i in range(5):
                print("Token Expired, pausing for ", 2**i-1, " minutes, refresh then retry")
                time.sleep(2**i * 60)
                try:
                    lg_manager.oauth_sc.refresh_access_token()
                    gm = yfa.Game(lg_manager.oauth_sc, lg_manager.game_code) 
                    yahooConnectionString = str(lg_manager.game_id) + ".l." + str(lg_manager.league_id)
                    lg_manager.lg = gm.to_league(yahooConnectionString)
                    #Retry
                    output = f(*args, **kwargs)
                    return(output)
                except Exception as e:
                    print(str(e))
                    continue  # try again on failure

            #Should never reach here now actually as long as error fixed within loop
            #Refresh should fix these errors - then retry
            output = f(*args, **kwargs)
            return(output)

        #If denied or rating limit -exponential backoff (wait 1, 2, 4, 8, 16, 32 mins then retry)
        elif "denied" in err_text or "rating" in err_text:
            for i in range(6):
                print("Request denied, pausing for ", 2**i, " minutes")
                time.sleep(2**i * 60)
                try:
                    lg_manager.oauth_sc.refresh_access_token()
                    gm = yfa.Game(lg_manager.oauth_sc, lg_manager.game_code) 
                    yahooConnectionString = str(lg_manager.game_id) + ".l." + str(lg_manager.league_id)
                    lg_manager.lg = gm.to_league(yahooConnectionString)
                    #Retry
                    output = f(*args, **kwargs)
                    return(output)
                #except RuntimeError:
                except Exception as e:
                    continue  # try again on failure

        #For some reason error is saying 'must be logged in' but appears to be a rating limit error - treat the same using exponential backoff (wait 1, 2, 4, 8, 16, 32 mins then retry)
        elif "logged in" in err_text:
            for i in range(6):
                print("Request denied due to login (think this is actually a rating limit error), pausing for ", 2**i, " minutes")
                time.sleep(2**i * 60)
                try:
                    lg_manager.oauth_sc.refresh_access_token()
                    gm = yfa.Game(lg_manager.oauth_sc, lg_manager.game_code) 
                    yahooConnectionString = str(lg_manager.game_id) + ".l." + str(lg_manager.league_id)
                    lg_manager.lg = gm.to_league(yahooConnectionString)
                    #Retry
                    output = f(*args, **kwargs)
                    return(output)
                #except RuntimeError:
                except Exception as e:
                    continue  # try again on failure

        else:
            raise  # re-raise if it’s a different error