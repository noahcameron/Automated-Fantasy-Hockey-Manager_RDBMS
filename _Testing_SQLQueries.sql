--Create player info table
CREATE TABLE playerInfo (
    PlayerID INTEGER PRIMARY KEY,
    PlayerName VARCHAR(255) NOT NULL,
    PlayerPicture VARCHAR(255) NULL,
    PlayerLocalID SERIAL NOT NULL
);

--Insert into pi table
INSERT INTO playerInfo (PlayerID, PlayerName) VALUES (567, 'Test Player 567');

--Create player stats table
CREATE TABLE playerStats (
    PlayerID INTEGER PRIMARY KEY,
    Season VARCHAR(255) NOT NULL,
    Goals INTEGER NOT NULL,
    Assists INTEGER NOT NULL,
    Points INTEGER NOT NULL,
    PlusMinus INTEGER NULL,
    PIM INTEGER NULL,
    SOG INTEGER NULL,
    GWG INTEGER NULL,
    PPG INTEGER NULL,
    PPA INTEGER NULL,
    PPP INTEGER NULL,
    SHG INTEGER NULL,
    SHA INTEGER NULL,
    SHP INTEGER NULL,
    Hits INTEGER NULL,
    Blocks INTEGER NULL,
    PlayerLocalID SERIAL NOT NULL
);

--Add constraint to points
ALTER TABLE playerStats
ADD CONSTRAINT points_check
CHECK (Points = Goals + Assists);

--Add constraint to points
ALTER TABLE playerStats
ADD CONSTRAINT ppp_check
CHECK (PPP = PPG + PPA);

--Add constraint to points
ALTER TABLE playerStats
ADD CONSTRAINT shp_check
CHECK (SHP = SHG + SHA);

--Insert into ps table
INSERT INTO playerStats (PlayerID, Season, Goals, Assists, Points) VALUES (567, '2098-2099', 5, 6, 11);

Select * from playerStats;

--Join playerInfo and playerStats
Select playerInfo.PlayerName, playerStats.Goals, playerStats.Assists from playerStats 
inner join playerInfo on playerInfo.PlayerID = playerStats.PlayerID; 

--Create player stats table
CREATE TABLE playerStats (
    PlayerID INTEGER PRIMARY KEY,
    Season VARCHAR(255) NOT NULL,
    Goals INTEGER NOT NULL,
    Assists INTEGER NOT NULL,
    Points INTEGER NOT NULL,
    PlusMinus INTEGER NULL,
    PIM INTEGER NULL,
    SOG INTEGER NULL,
    GWG INTEGER NULL,
    PPG INTEGER NULL,
    PPA INTEGER NULL,
    PPP INTEGER NULL,
    SHG INTEGER NULL,
    SHA INTEGER NULL,
    SHP INTEGER NULL,
    Hits INTEGER NULL,
    Blocks INTEGER NULL,
    PlayerLocalID SERIAL NOT NULL
);

--remove primary key - in stats it should be foriegn key
ALTER TABLE playerStats DROP CONSTRAINT playerStats_pkey;

--set it as foreign key
ALTER TABLE playerStats
ADD CONSTRAINT fk_player
FOREIGN KEY (playerID) REFERENCES
playerInfo(playerID);

--Primary key is playerid, season
--ensures we dont have two entries per one player in same season
ALTER TABLE playerStats
ADD CONSTRAINT playerStats_pkey PRIMARY KEY (playerID, season);

--Delete duplicate so we can assign composite key
DELETE FROM playerStats
WHERE (points=11);

'''
Done up to here in SQL
'''

--Create player stats table
CREATE TABLE teams (
    TeamID INTEGER PRIMARY KEY,
    FullName VARCHAR(255) NOT NULL, 
    City VARCHAR(255) NOT NULL,
    TeamMascot VARCHAR(255) NOT NULL,
    Abbrevation VARCHAR(255) NOT NULL,
    AbbrevationsAll TEXT[] NULL
);

INSERT INTO teams (TeamID, FullName, City, TeamMascot, Abbrevation, AbbrevationsAll) VALUES (1, 'Anaheim Ducks', 'Anaheim', 'Ducks', 'ANA', '{"ANA"}');


--Create player stats table
CREATE TABLE playerTeams (
    PlayerID INTEGER REFERENCES playerInfo (PlayerID),
    TeamID INTEGER REFERENCES teams (TeamID), 
    StartDate DATE NOT NULL,
    EndDate DATE NULL,
    PlayerLocalID INTEGER NULL
);

--Should fail because no team with id 2 yet
INSERT INTO playerteams (PlayerID, TeamID, StartDate) VALUES (1234, 2, TO_DATE('08/08/2025', 'DD/MM/YYYY'));
--Should fail because no player id 2 yet
INSERT INTO playerteams (PlayerID, TeamID, StartDate) VALUES (2, 1, TO_DATE('08/08/2025', 'DD/MM/YYYY'));
--Should work
INSERT INTO playerteams (PlayerID, TeamID, StartDate) VALUES (1234, 1, TO_DATE('08/08/2025', 'DD/MM/YYYY'));

--Select all players with their current team
select pi.PlayerName, t.FullName
from playerInfo pi
left join PlayerTeams pt on pi.playerID = pt.playerID
left join teams t on pt.TeamID = t.TeamID
where pt.EndDate is Null;

--Update ducks to 101 (this was a test one)

update playerTeams 
set teamID = 101
where teamID = 1;

update teams 
set teamID = 101
where teamID = 1;

--set update on cascade? - drop first then re add
alter table playerTeams
DROP CONSTRAINT fk_player;
--readd
alter table playerTeams
ADD CONSTRAINT playerteams_teamid_fkey
FOREIGN KEY (teamID)
REFERENCES teams (teamID)
on update cascade
on Delete no action;

--Create player stats table
CREATE TABLE positions (
    PositionID INTEGER Primary Key,
    Position VARCHAR(255) NOT NULL, 
    PositionFull VARCHAR(255) NOT NULL 
);

INSERT INTO positions (PositionID, Position, PositionFull) VALUES (1, 'LW', 'Left Wing');
INSERT INTO positions (PositionID, Position, PositionFull) VALUES (2, 'C', 'Center');
INSERT INTO positions (PositionID, Position, PositionFull) VALUES (3, 'RW', 'Right Wing');
INSERT INTO positions (PositionID, Position, PositionFull) VALUES (4, 'D', 'Defense');
INSERT INTO positions (PositionID, Position, PositionFull) VALUES (5, 'G', 'Goalie');

--Create player stats table
CREATE TABLE playerPositions (
    PlayerID INTEGER NOT NULL,
    PositionID INTEGER NOT NULL
);

ALTER TABLE playerPositions
ADD CONSTRAINT playerPositions_pkey PRIMARY KEY (playerID, PositionID);

ALTER TABLE playerPositions
ADD CONSTRAINT fk_position
FOREIGN KEY (PositionID) REFERENCES positions(PositionID)
ON UPDATE CASCADE;

ALTER TABLE playerPositions
ADD CONSTRAINT fk_player
FOREIGN KEY (playerID) REFERENCES playerInfo(playerID)
ON UPDATE CASCADE;

update playerInfo
set playerID = 100568
where playerID = 568;

alter table playerStats
ADD CONSTRAINT fk_player
FOREIGN KEY (playerID)
REFERENCES playerInfo (playerID)
on update cascade
on Delete no action;

--set update on cascade? - drop first then re add
alter table playerTeams
DROP CONSTRAINT playerteams_playerid_fkey;
--readd
alter table playerTeams
ADD CONSTRAINT playerteams_playerid_fkey
FOREIGN KEY (playerID)
REFERENCES playerInfo (playerID)
on update cascade
on Delete no action;

select * from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
where pi.playerID < 5000 and pi.playerID > 4950; 

--check for injured players - hughes -  8279
INSERT INTO positions (PositionID, Position, PositionFull) VALUES (6, 'IR', 'Injured Reserve');
INSERT INTO positions (PositionID, Position, PositionFull) VALUES (7, 'IR+', 'Injured Reserve Plus');
INSERT INTO positions (PositionID, Position, PositionFull) VALUES (8, 'O', 'Out');
INSERT INTO positions (PositionID, Position, PositionFull) VALUES (9, 'DTD', 'Day to Day');
INSERT INTO positions (PositionID, Position, PositionFull) VALUES (10, 'IR-LT', 'Long Term Injured Reserve');

--Check jack hughes
select pi.PlayerName, p.Position, t.FullName
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
where pi.playerID =8279; 

--Check range
select pi.PlayerName, p.Position, t.FullName
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
where pi.playerID > 4900 and pi.playerID <5000; 

update teams
set teamID = 100568
where playerID = 568;

SELECT teamid
FROM teams
WHERE 'NJ' = ANY(abbreviationsall);

ALTER TABLE playerteams
DROP COLUMN endDate;

SELECT COUNT(playerid) AS player_count
FROM playerInfo;

--Check range
select pi.PlayerName, p.Position, t.FullName
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
where t.FullName is null;

UPDATE teams
SET abbreviationsall = '{"LA", "LAK"}'
WHERE teamID = 13;

--Create player stats table
CREATE TABLE fantasyLeague (
    fantasyLeagueID INTEGER NOT NULL,
    gameID INTEGER NOT NULL,
    fantasyLeagueName VARCHAR(255),
    pickupsPerWeek INTEGER NOT NULL
);

ALTER TABLE fantasyLeague
ADD CONSTRAINT fantasyLeague_pkey PRIMARY KEY (fantasyLeagueID, gameID);

--Create player stats table
CREATE TABLE fantasyTeams (
    fantasyTeamID INTEGER NOT NULL,
    fantasyLeagueID INTEGER NOT NULL,
    fantasyTeamName VARCHAR(255) NOT NULL,
    fantasyManagerName VARCHAR(255) NULL,
    fantasyManagerEmail VARCHAR(255) NULL
);

ALTER TABLE fantasyTeams
ADD CONSTRAINT fantasyTeams_pkey PRIMARY KEY (fantasyTeamID, fantasyLeagueID);

ALTER TABLE fantasyTeams
ADD CONSTRAINT fk_fantasyLeagueIDGameID
FOREIGN KEY (fantasyLeagueID, gameID) REFERENCES fantasyLeague(fantasyLeagueID, gameID)
ON UPDATE CASCADE;

ALTER TABLE fantasyTeams
ADD COLUMN gameID INT NOT NULL;

--Create playerFantasyTeam  table
CREATE TABLE playerFantasyTeams (
    playerID INTEGER NOT NULL,
    fantasyTeamID INTEGER NOT NULL,
    PlayerLocalID INTEGER NULL
);

ALTER TABLE playerFantasyTeams
ADD CONSTRAINT fk_fantasyTeamIDGameID
FOREIGN KEY (fantasyTeamID) REFERENCES fantasyTeams(fantasyTeamID)
ON UPDATE CASCADE;

ALTER TABLE fantasyTeams
ADD CONSTRAINT fantasyTeams_pkey PRIMARY KEY (fantasyTeamID);

ALTER TABLE playerFantasyTeams
ADD COLUMN gameID INT NOT NULL;

ALTER TABLE playerFantasyTeams
ADD CONSTRAINT playerFantasyTeams_pkey PRIMARY KEY (playerID, fantasyTeamID);

ALTER TABLE fantasyTeams
ADD COLUMN fantasyTeamYahooID int NOT NULL;

CREATE SEQUENCE fantasyteamid_seq;
ALTER TABLE fantasyTeams
ALTER COLUMN FantasyTeamID SET DEFAULT nextval('fantasyteamid_seq');

ALTER TABLE fantasyLeague RENAME TO fantasyLeagues;

INSERT INTO fantasyLeagues (fantasyLeagueID, gameID, fantasyLeagueName, pickupsPerWeek) VALUES (8674, 453, 'Victors League', 5);
INSERT INTO fantasyLeagues (fantasyLeagueID, gameID, fantasyLeagueName, pickupsPerWeek) VALUES (59666, 453, 'Legumes League', 4);
INSERT INTO fantasyLeagues (fantasyLeagueID, gameID, fantasyLeagueName, pickupsPerWeek) VALUES (56399, 465, 'Legumes League 2025', 4,);

--Check jack hughes
select pi.PlayerName, p.Position, t.FullName, ft.fantasyTeamName, ft.fantasyLeagueID, ps.season, ps.points, ps.goals, ps.assists
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
left join playerFantasyTeams pft on pft.playerID = pi.playerid
left join fantasyTeams ft on ft.fantasyTeamID = pft.fantasyTeamID 
left join playerStats ps on ps.playerID = pi.playerID
where pi.playerID = 8279; 
where pi.playerID <= 8279 and pi.playerID > 8225; 

UPDATE fantasyteams
SET fantasyLeagueID = 59666
WHERE fantasyLeagueID = 61156;

--Check lets get bedarded roster
select pi.PlayerName, p.Position, t.FullName, ft.fantasyTeamName, ft.fantasyLeagueID
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
left join playerFantasyTeams pft on pft.playerID = pi.playerid
left join fantasyTeams ft on ft.fantasyTeamID = pft.fantasyTeamID 
where fantasyTeamYahooID=8; 

ALTER TABLE playerFantasyTeams
ADD COLUMN droppable BOOLEAN NOT NULL DEFAULT FALSE;

--Create games  table
CREATE TABLE games (
    gameID SERIAL PRIMARY KEY,
    gamedate date NOT NULL,
    HomeTeamID INTEGER NOT NULL,
    AwayTeamID INTEGER NOT NULL,
    CONSTRAINT fk_hometeam FOREIGN KEY (HomeTeamID) REFERENCES teams(teamID) ON UPDATE CASCADE,
    CONSTRAINT fk_awayteam FOREIGN KEY (AwayTeamID) REFERENCES teams(teamID) ON UPDATE CASCADE
);

UPDATE teams
SET FullName = 'Utah Mammoth', TeamMascot = 'Mammoth'
WHERE TeamID = 28;

select g.gamedate, t.FullName, t2.FullName from games g
left join teams t on t.teamID = g.HomeTeamID
left join teams t2 on t2.teamID = g.AwayTeamID;

--Create games  table
CREATE TABLE playerStats (
    playerID Integer NOT NULL,
    season VARCHAR(255) NOT NULL,
    goals Integer NULL,
    assists Integer NULL,
    points Integer NULL,
    plusMinus Integer NULL,
    CONSTRAINT fk_hometeam FOREIGN KEY (HomeTeamID) REFERENCES teams(teamID) ON UPDATE CASCADE,
    CONSTRAINT fk_awayteam FOREIGN KEY (AwayTeamID) REFERENCES teams(teamID) ON UPDATE CASCADE
);

ALTER TABLE playerStats
ADD COLUMN fow INTEGER NULL;

ALTER TABLE playerStats
ADD COLUMN gamesPlayed Integer NULL;

SELECT
    playerid,
    STRING_AGG(colname, ', ') AS missing_columns
FROM (
    SELECT playerid, 'goals' AS colname FROM playerStats WHERE playerid = 6745 AND season = '2024' AND goals IS NULL
    UNION ALL
    SELECT playerid, 'assists' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND assists IS NULL
    UNION ALL
    SELECT playerid, 'points' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND points IS NULL
    UNION ALL
    SELECT playerid, 'plusminus' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND plusminus IS NULL
    UNION ALL
    SELECT playerid, 'pim' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND pim IS NULL
    UNION ALL
    SELECT playerid, 'sog' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND sog IS NULL
    UNION ALL
    SELECT playerid, 'gwg' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND gwg IS NULL
    UNION ALL
    SELECT playerid, 'ppg' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND ppg IS NULL
    UNION ALL
    SELECT playerid, 'ppa' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND ppa IS NULL
    UNION ALL
    SELECT playerid, 'ppp' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND ppp IS NULL
    UNION ALL
    SELECT playerid, 'shg' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND shg IS NULL
    UNION ALL
    SELECT playerid, 'sha' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND sha IS NULL
    UNION ALL
    SELECT playerid, 'shp' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND shp IS NULL
    UNION ALL
    SELECT playerid, 'hits' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND hits IS NULL
    UNION ALL
    SELECT playerid, 'blocks' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND blocks IS NULL
    UNION ALL
    SELECT playerid, 'fow' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND fow IS NULL
    UNION ALL
    SELECT playerid, 'gamesplayed' FROM playerStats WHERE playerid = 6745 AND season = '2024' AND gamesplayed IS NULL
) sub
GROUP BY playerid;

select * from playerstats where playerid = 6745 and season = '2024';

SELECT fantasyteamid FROM fantasyteams WHERE fantasyTeamName = 'Let"s Get Bedarded' AND fantasyleagueid = 61156;

SELECT fantasyteamname FROM fantasyteams WHERE fantasyTeamName = 'Let"s Get Bedarded' AND fantasyleagueid = 59666;

select * from playerinfo pi
left join playerFantasyTeams pft on pi.playerid = pft.playerid
left join fantasyTeams ft on pft.fantasyTeamID = ft.fantasyTeamID
where ft.fantasyTeamID = 21;

UPDATE fantasyLeagues
SET gameid = 427
WHERE fantasyLeagueID = 59666;

TRUNCATE TABLE playerFantasyTeams;

--Check my rosters
select pi.PlayerName, pi.playerID, p.Position, t.FullName, ft.fantasyTeamName, ft.fantasyLeagueID, ps.goals, ps.fow, ps.hits, ps.gamesPlayed, fl.fantasyLeagueID, ps.season
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
left join playerFantasyTeams pft on pft.playerID = pi.playerid
left join fantasyTeams ft on ft.fantasyTeamID = pft.fantasyTeamID
left join fantasyLeagues fl on ft.fantasyLeagueID = fl.fantasyLeagueID and ft.gameID = fl.gameID 
left join playerstats ps on ps.playerID = pi.playerID  
where fantasyTeamName='Kasperi Capybara-nen' and ps.season = '2024' --or fantasyTeamName = ; 
order by fl.fantasyLeagueID;

--Check my rosters
select pi.PlayerName, pi.playerID, p.Position, t.FullName, ft.fantasyTeamName, ft.fantasyLeagueID, ps.goals, ps.fow, ps.hits, ps.gamesPlayed, fl.fantasyLeagueID, ps.season
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
left join playerFantasyTeams pft on pft.playerID = pi.playerid
left join fantasyTeams ft on ft.fantasyTeamID = pft.fantasyTeamID
left join fantasyLeagues fl on ft.fantasyLeagueID = fl.fantasyLeagueID and ft.gameID = fl.gameID 
left join playerstats ps on ps.playerID = pi.playerID  
where fantasyTeamName='Washington Capy(bara)tals' and ps.season = '2024' --or fantasyTeamName = ; 
order by fl.fantasyLeagueID;

--Check specific player
select pi.PlayerName, pi.playerID, p.Position, t.FullName, ft.fantasyTeamName, ft.fantasyLeagueID, ps.goals, ps.fow, ps.hits, ps.gamesPlayed, fl.fantasyLeagueID, ps.season
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
left join playerFantasyTeams pft on pft.playerID = pi.playerid
left join fantasyTeams ft on ft.fantasyTeamID = pft.fantasyTeamID
left join fantasyLeagues fl on ft.fantasyLeagueID = fl.fantasyLeagueID and ft.gameID = fl.gameID 
left join playerstats ps on ps.playerID = pi.playerID  
where pi.playerid=5691 --or fantasyTeamName = ; 
order by fl.fantasyLeagueID;

--- 224 right now 9:34 thursday
select count(*) as null_games_played_count from playerstats where gamesplayed is null;

--Check null games playeds
select pi.PlayerName, pi.playerID, p.Position, t.FullName, ft.fantasyTeamName, ft.fantasyLeagueID, ps.goals, ps.fow, ps.hits, ps.gamesPlayed, fl.fantasyLeagueID, ps.season
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
left join playerFantasyTeams pft on pft.playerID = pi.playerid
left join fantasyTeams ft on ft.fantasyTeamID = pft.fantasyTeamID
left join fantasyLeagues fl on ft.fantasyLeagueID = fl.fantasyLeagueID and ft.gameID = fl.gameID 
left join playerstats ps on ps.playerID = pi.playerID  
where ps.gamesplayed is null and p.Position != 'G' and p.position not like '%IR%' --or fantasyTeamName = ; 
order by pi.playerID;


INSERT INTO fantasyLeagues (fantasyLeagueID, gameID, fantasyLeagueName, pickupsPerWeek) VALUES (4339, 465, 'Stats League 2025', 4);

CREATE VIEW playerstats_pergame as
select 
    playerid,
    season,
    gamesplayed,
    CAST(goals AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as goals_per_game,
    CAST(assists AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as assists_per_game,
    CAST(points AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as points_per_game,
    CAST(plusminus AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as plusminus_per_game,
    CAST(pim AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as pim_per_game,
    CAST(sog AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as sog_per_game,
    CAST(gwg AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as gwg_per_game,
    CAST(ppp AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as ppp_per_game,
    CAST(shp AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as shp_per_game,
    CAST(hits AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as hits_per_game,
    CAST(blocks AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as blocks_per_game,
    CAST(fow AS decimal(10, 2)) / NULLIF(gamesplayed, 0) as fow_per_game
from playerstats;

update fantasyleagues
set fantasyleaguename = 'Victors League 2024'
where fantasyleagueid=8674;

update fantasyleagues
set fantasyleaguename = 'Legumes League 2023'
where fantasyleagueid=59666;

alter table fantasyleagues
add column positions VARCHAR(255);

alter table fantasyleagues
add column statCategories VARCHAR(255);

update fantasyleagues
set positions = '["LW", "LW", "C", "C", "RW", "RW", "D", "D", "D", "D"]';

update fantasyleagues
set statCategories = '["goals", "assists", "points", "ppp", "gwg", "fow", "hits", "blocks"]'
where fantasyleagueid = 13543;

INSERT INTO
fantasyleagues (fantasyleagueid, gameid, fantasyleaguename, pickupsperweek, positions, statCategories)
VALUES
(56399, 465, 'Legumes League 2025', 5, '["LW", "LW", "C", "C", "RW", "RW", "D", "D", "D", "D"]', '["goals", "assists", "points", "plusminus", "ppp", "gwg", "hits", "blocks"]');


select p.position
from positions p
left join playerPositions pp on pp.positionid = p.positionid
where pp.playerid=5376;

select t.Abbrevation
from teams t
left join playerteams pt on pt.teamID = t.teamID
where pt.playerid = 5376;

select pft.playerID 
from playerFantasyTeams pft
left join fantasyteams ft on ft.fantasyteamid = pft.fantasyteamid and ft.gameID = pft.gameID
where fantasyteamid = 26;

select playerID from playerFantasyTeams pft
left join fantasyteams ft on ft.fantasyteamid = pft.fantasyteamid
where gameid = 453 and fantasyleagueid = 8674 and fantasyTeamYahooID = 9;

select fantasyteamname from fantasyTeams 
where gameid = 453 and fantasyleagueid = 8674 and fantasyTeamYahooID = 9;

--Create games  table
CREATE TABLE fantasyLeagueWeeks (
    weekNum Integer NOT NULL,
    fantasyLeagueID Integer NOT NULL,
    gameID Integer NOT NULL,
    StartDate date NOT NULL,
    EndDate date NOT NULL,
    pickupsRemaining Integer NOT NULL,
    CONSTRAINT fk_fantasyleagueID_gameID FOREIGN KEY (fantasyLeagueID, gameID) REFERENCES fantasyLeagues(fantasyLeagueID, gameID) ON UPDATE CASCADE
);

drop table fantasyLeagueWeeks;

--Create games  table
CREATE TABLE fantasyTeamWeeks (
    weekNum Integer NOT NULL,
    fantasyTeamID Integer NOT NULL,
    StartDate date NOT NULL,
    EndDate date NOT NULL,
    pickupsRemaining Integer NOT NULL,
    CONSTRAINT fk_fantasyteamID FOREIGN KEY (fantasyTeamID) REFERENCES fantasyTeams(fantasyTeamID) ON UPDATE CASCADE
);

ALTER TABLE fantasyTeams
ADD COLUMN determinePickups BOOLEAN;

ALTER TABLE fantasyTeams
ADD COLUMN automatePickups BOOLEAN;

---46
UPDATE fantasyteams
SET fantasyManagerEmail = 'noah7cameron@gmail.com'
WHERE fantasyteamid = 46;

SELECT startdate, enddate
FROM fantasyTeamWeeks
WHERE fantasyTeamID = 46
ORDER BY enddate DESC
LIMIT 1;
  --AND CURRENT_DATE BETWEEN startdate AND enddate;

insert into fantasyteamweeks (weeknum, fantasyteamid, startdate, endDate, pickupsRemaining) values (1, 26, '2025-10-07', '2025-10-12', 4);


-------------------------------
---VIEW FOR ZSCORES
-------------------------------

CREATE VIEW playerstats_zscores AS
SELECT *
FROM (
    WITH 
    -- Top 200 per stat
    TopGoals AS (
        SELECT * FROM (
            SELECT season, playerid, goals, ROW_NUMBER() OVER (PARTITION BY season ORDER BY goals DESC) AS rn
            FROM playerstats WHERE goals IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    GoalStats AS (
        SELECT season, AVG(goals) AS mean_goals, STDDEV(goals) AS std_goals
        FROM TopGoals GROUP BY season
    ),
    
    TopAssists AS (
        SELECT * FROM (
            SELECT season, playerid, assists, ROW_NUMBER() OVER (PARTITION BY season ORDER BY assists DESC) AS rn
            FROM playerstats WHERE assists IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    AssistStats AS (
        SELECT season, AVG(assists) AS mean_assists, STDDEV(assists) AS std_assists
        FROM TopAssists GROUP BY season
    ),
    
    TopPoints AS (
        SELECT * FROM (
            SELECT season, playerid, points, ROW_NUMBER() OVER (PARTITION BY season ORDER BY points DESC) AS rn
            FROM playerstats WHERE points IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PointStats AS (
        SELECT season, AVG(points) AS mean_points, STDDEV(points) AS std_points
        FROM TopPoints GROUP BY season
    ),
    
    TopPlusMinus AS (
        SELECT * FROM (
            SELECT season, playerid, plusminus, ROW_NUMBER() OVER (PARTITION BY season ORDER BY plusminus DESC) AS rn
            FROM playerstats WHERE plusminus IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PlusMinusStats AS (
        SELECT season, AVG(plusminus) AS mean_plusminus, STDDEV(plusminus) AS std_plusminus
        FROM TopPlusMinus GROUP BY season
    ),
    
    TopPIM AS (
        SELECT * FROM (
            SELECT season, playerid, pim, ROW_NUMBER() OVER (PARTITION BY season ORDER BY pim DESC) AS rn
            FROM playerstats WHERE pim IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PIMStats AS (
        SELECT season, AVG(pim) AS mean_pim, STDDEV(pim) AS std_pim
        FROM TopPIM GROUP BY season
    ),
    
    TopSOG AS (
        SELECT * FROM (
            SELECT season, playerid, sog, ROW_NUMBER() OVER (PARTITION BY season ORDER BY sog DESC) AS rn
            FROM playerstats WHERE sog IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    SOGStats AS (
        SELECT season, AVG(sog) AS mean_sog, STDDEV(sog) AS std_sog
        FROM TopSOG GROUP BY season
    ),
    
    TopGWG AS (
        SELECT * FROM (
            SELECT season, playerid, gwg, ROW_NUMBER() OVER (PARTITION BY season ORDER BY gwg DESC) AS rn
            FROM playerstats WHERE gwg IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    GWGStats AS (
        SELECT season, AVG(gwg) AS mean_gwg, STDDEV(gwg) AS std_gwg
        FROM TopGWG GROUP BY season
    ),
    
    TopPPG AS (
        SELECT * FROM (
            SELECT season, playerid, ppg, ROW_NUMBER() OVER (PARTITION BY season ORDER BY ppg DESC) AS rn
            FROM playerstats WHERE ppg IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PPGStats AS (
        SELECT season, AVG(ppg) AS mean_ppg, STDDEV(ppg) AS std_ppg
        FROM TopPPG GROUP BY season
    ),
    
    TopPPA AS (
        SELECT * FROM (
            SELECT season, playerid, ppa, ROW_NUMBER() OVER (PARTITION BY season ORDER BY ppa DESC) AS rn
            FROM playerstats WHERE ppa IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PPAStats AS (
        SELECT season, AVG(ppa) AS mean_ppa, STDDEV(ppa) AS std_ppa
        FROM TopPPA GROUP BY season
    ),
    
    TopPPP AS (
        SELECT * FROM (
            SELECT season, playerid, ppp, ROW_NUMBER() OVER (PARTITION BY season ORDER BY ppp DESC) AS rn
            FROM playerstats WHERE ppp IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PPPStats AS (
        SELECT season, AVG(ppp) AS mean_ppp, STDDEV(ppp) AS std_ppp
        FROM TopPPP GROUP BY season
    ),
    
    TopSHG AS (
        SELECT * FROM (
            SELECT season, playerid, shg, ROW_NUMBER() OVER (PARTITION BY season ORDER BY shg DESC) AS rn
            FROM playerstats WHERE shg IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    SHGStats AS (
        SELECT season, AVG(shg) AS mean_shg, STDDEV(shg) AS std_shg
        FROM TopSHG GROUP BY season
    ),
    
    TopSHA AS (
        SELECT * FROM (
            SELECT season, playerid, sha, ROW_NUMBER() OVER (PARTITION BY season ORDER BY sha DESC) AS rn
            FROM playerstats WHERE sha IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    SHAStats AS (
        SELECT season, AVG(sha) AS mean_sha, STDDEV(sha) AS std_sha
        FROM TopSHA GROUP BY season
    ),
    
    TopSHP AS (
        SELECT * FROM (
            SELECT season, playerid, shp, ROW_NUMBER() OVER (PARTITION BY season ORDER BY shp DESC) AS rn
            FROM playerstats WHERE shp IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    SHPStats AS (
        SELECT season, AVG(shp) AS mean_shp, STDDEV(shp) AS std_shp
        FROM TopSHP GROUP BY season
    ),
    
    TopHits AS (
        SELECT * FROM (
            SELECT season, playerid, hits, ROW_NUMBER() OVER (PARTITION BY season ORDER BY hits DESC) AS rn
            FROM playerstats WHERE hits IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    HitStats AS (
        SELECT season, AVG(hits) AS mean_hits, STDDEV(hits) AS std_hits
        FROM TopHits GROUP BY season
    ),
    
    TopBlocks AS (
        SELECT * FROM (
            SELECT season, playerid, blocks, ROW_NUMBER() OVER (PARTITION BY season ORDER BY blocks DESC) AS rn
            FROM playerstats WHERE blocks IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    BlockStats AS (
        SELECT season, AVG(blocks) AS mean_blocks, STDDEV(blocks) AS std_blocks
        FROM TopBlocks GROUP BY season
    ),
    
    TopFOW AS (
        SELECT * FROM (
            SELECT season, playerid, fow, ROW_NUMBER() OVER (PARTITION BY season ORDER BY fow DESC) AS rn
            FROM playerstats WHERE fow IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    FOWStats AS (
        SELECT season, AVG(fow) AS mean_fow, STDDEV(fow) AS std_fow
        FROM TopFOW GROUP BY season
    ),
    
    -- Per-game z-score stats (only players with >42 games)
    PerGameStats AS (
        SELECT p.season, 
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.goals::numeric / NULLIF(p.gamesplayed,0) END) AS mean_gpg,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.goals::numeric / NULLIF(p.gamesplayed,0) END) AS std_gpg,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.hits::numeric / NULLIF(p.gamesplayed,0) END) AS mean_hpg,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.hits::numeric / NULLIF(p.gamesplayed,0) END) AS std_hpg
        FROM playerstats p
        GROUP BY p.season
    )
    
    SELECT
        p.season,
        p.playerid,
        pi.playername,
        p.gamesplayed,
        
        -- z-scores for counting stats
        (p.goals - g.mean_goals) / NULLIF(g.std_goals,0) AS goals_z,
        (p.assists - a.mean_assists) / NULLIF(a.std_assists,0) AS assists_z,
        (p.points - pts.mean_points) / NULLIF(pts.std_points,0) AS points_z,
        (p.plusminus - pm.mean_plusminus) / NULLIF(pm.std_plusminus,0) AS plusminus_z,
        (p.pim - pim.mean_pim) / NULLIF(pim.std_pim,0) AS pim_z,
        (p.sog - sog.mean_sog) / NULLIF(sog.std_sog,0) AS sog_z,
        (p.gwg - gwg.mean_gwg) / NULLIF(gwg.std_gwg,0) AS gwg_z,
        (p.ppg - ppg.mean_ppg) / NULLIF(ppg.std_ppg,0) AS ppg_z,
        (p.ppa - ppa.mean_ppa) / NULLIF(ppa.std_ppa,0) AS ppa_z,
        (p.ppp - ppp.mean_ppp) / NULLIF(ppp.std_ppp,0) AS ppp_z,
        (p.shg - shg.mean_shg) / NULLIF(shg.std_shg,0) AS shg_z,
        (p.sha - sha.mean_sha) / NULLIF(sha.std_sha,0) AS sha_z,
        (p.shp - shp.mean_shp) / NULLIF(shp.std_shp,0) AS shp_z,
        (p.hits - h.mean_hits) / NULLIF(h.std_hits,0) AS hits_z,
        (p.blocks - b.mean_blocks) / NULLIF(b.std_blocks,0) AS blocks_z,
        (p.fow - fow.mean_fow) / NULLIF(fow.std_fow,0) AS fow_z,
        
        -- per-game stats
        p.goals / NULLIF(p.gamesplayed,0) AS g_per_gp,
        p.hits / NULLIF(p.gamesplayed,0) AS h_per_gp,
        (p.goals::numeric / NULLIF(p.gamesplayed,0) - pg.mean_gpg) / NULLIF(pg.std_gpg,0) AS g_per_gp_z,
        (p.hits::numeric / NULLIF(p.gamesplayed,0) - pg.mean_hpg) / NULLIF(pg.std_hpg,0) AS h_per_gp_z
        
    FROM playerstats p
    LEFT JOIN GoalStats g ON p.season = g.season
    LEFT JOIN AssistStats a ON p.season = a.season
    LEFT JOIN PointStats pts ON p.season = pts.season
    LEFT JOIN PlusMinusStats pm ON p.season = pm.season
    LEFT JOIN PIMStats pim ON p.season = pim.season
    LEFT JOIN SOGStats sog ON p.season = sog.season
    LEFT JOIN GWGStats gwg ON p.season = gwg.season
    LEFT JOIN PPGStats ppg ON p.season = ppg.season
    LEFT JOIN PPAStats ppa ON p.season = ppa.season
    LEFT JOIN PPPStats ppp ON p.season = ppp.season
    LEFT JOIN SHGStats shg ON p.season = shg.season
    LEFT JOIN SHAStats sha ON p.season = sha.season
    LEFT JOIN SHPStats shp ON p.season = shp.season
    LEFT JOIN HitStats h ON p.season = h.season
    LEFT JOIN BlockStats b ON p.season = b.season
    LEFT JOIN FOWStats fow ON p.season = fow.season
    LEFT JOIN PerGameStats pg ON p.season = pg.season
    LEFT JOIN playerinfo pi ON p.playerid = pi.playerid
) sub
WHERE g_per_gp IS NOT NULL
ORDER BY g_per_gp_z DESC;

---------------------------

---------------------------
SELECT playerid, playername, season, goals_z, goals_per_gp_z
FROM playerstats_zscores
ORDER BY goals_per_gp_z DESC
LIMIT 10;

---------------------------------------

----------------------------------------

CREATE VIEW playerstats_zscores AS
SELECT *
FROM (
    WITH 
    -- Top 200 per stat
    TopGoals AS (
        SELECT * FROM (
            SELECT season, playerid, goals, ROW_NUMBER() OVER (PARTITION BY season ORDER BY goals DESC) AS rn
            FROM playerstats WHERE goals IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    GoalStats AS (
        SELECT season, AVG(goals) AS mean_goals, STDDEV(goals) AS std_goals
        FROM TopGoals GROUP BY season
    ),
    
    TopAssists AS (
        SELECT * FROM (
            SELECT season, playerid, assists, ROW_NUMBER() OVER (PARTITION BY season ORDER BY assists DESC) AS rn
            FROM playerstats WHERE assists IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    AssistStats AS (
        SELECT season, AVG(assists) AS mean_assists, STDDEV(assists) AS std_assists
        FROM TopAssists GROUP BY season
    ),
    
    TopPoints AS (
        SELECT * FROM (
            SELECT season, playerid, points, ROW_NUMBER() OVER (PARTITION BY season ORDER BY points DESC) AS rn
            FROM playerstats WHERE points IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PointStats AS (
        SELECT season, AVG(points) AS mean_points, STDDEV(points) AS std_points
        FROM TopPoints GROUP BY season
    ),
    
    TopPlusMinus AS (
        SELECT * FROM (
            SELECT season, playerid, plusminus, ROW_NUMBER() OVER (PARTITION BY season ORDER BY plusminus DESC) AS rn
            FROM playerstats WHERE plusminus IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PlusMinusStats AS (
        SELECT season, AVG(plusminus) AS mean_plusminus, STDDEV(plusminus) AS std_plusminus
        FROM TopPlusMinus GROUP BY season
    ),
    
    TopPIM AS (
        SELECT * FROM (
            SELECT season, playerid, pim, ROW_NUMBER() OVER (PARTITION BY season ORDER BY pim DESC) AS rn
            FROM playerstats WHERE pim IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PIMStats AS (
        SELECT season, AVG(pim) AS mean_pim, STDDEV(pim) AS std_pim
        FROM TopPIM GROUP BY season
    ),
    
    TopSOG AS (
        SELECT * FROM (
            SELECT season, playerid, sog, ROW_NUMBER() OVER (PARTITION BY season ORDER BY sog DESC) AS rn
            FROM playerstats WHERE sog IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    SOGStats AS (
        SELECT season, AVG(sog) AS mean_sog, STDDEV(sog) AS std_sog
        FROM TopSOG GROUP BY season
    ),
    
    TopGWG AS (
        SELECT * FROM (
            SELECT season, playerid, gwg, ROW_NUMBER() OVER (PARTITION BY season ORDER BY gwg DESC) AS rn
            FROM playerstats WHERE gwg IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    GWGStats AS (
        SELECT season, AVG(gwg) AS mean_gwg, STDDEV(gwg) AS std_gwg
        FROM TopGWG GROUP BY season
    ),
    
    TopPPG AS (
        SELECT * FROM (
            SELECT season, playerid, ppg, ROW_NUMBER() OVER (PARTITION BY season ORDER BY ppg DESC) AS rn
            FROM playerstats WHERE ppg IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PPGStats AS (
        SELECT season, AVG(ppg) AS mean_ppg, STDDEV(ppg) AS std_ppg
        FROM TopPPG GROUP BY season
    ),
    
    TopPPA AS (
        SELECT * FROM (
            SELECT season, playerid, ppa, ROW_NUMBER() OVER (PARTITION BY season ORDER BY ppa DESC) AS rn
            FROM playerstats WHERE ppa IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PPAStats AS (
        SELECT season, AVG(ppa) AS mean_ppa, STDDEV(ppa) AS std_ppa
        FROM TopPPA GROUP BY season
    ),
    
    TopPPP AS (
        SELECT * FROM (
            SELECT season, playerid, ppp, ROW_NUMBER() OVER (PARTITION BY season ORDER BY ppp DESC) AS rn
            FROM playerstats WHERE ppp IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    PPPStats AS (
        SELECT season, AVG(ppp) AS mean_ppp, STDDEV(ppp) AS std_ppp
        FROM TopPPP GROUP BY season
    ),
    
    TopSHG AS (
        SELECT * FROM (
            SELECT season, playerid, shg, ROW_NUMBER() OVER (PARTITION BY season ORDER BY shg DESC) AS rn
            FROM playerstats WHERE shg IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    SHGStats AS (
        SELECT season, AVG(shg) AS mean_shg, STDDEV(shg) AS std_shg
        FROM TopSHG GROUP BY season
    ),
    
    TopSHA AS (
        SELECT * FROM (
            SELECT season, playerid, sha, ROW_NUMBER() OVER (PARTITION BY season ORDER BY sha DESC) AS rn
            FROM playerstats WHERE sha IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    SHAStats AS (
        SELECT season, AVG(sha) AS mean_sha, STDDEV(sha) AS std_sha
        FROM TopSHA GROUP BY season
    ),
    
    TopSHP AS (
        SELECT * FROM (
            SELECT season, playerid, shp, ROW_NUMBER() OVER (PARTITION BY season ORDER BY shp DESC) AS rn
            FROM playerstats WHERE shp IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    SHPStats AS (
        SELECT season, AVG(shp) AS mean_shp, STDDEV(shp) AS std_shp
        FROM TopSHP GROUP BY season
    ),
    
    TopHits AS (
        SELECT * FROM (
            SELECT season, playerid, hits, ROW_NUMBER() OVER (PARTITION BY season ORDER BY hits DESC) AS rn
            FROM playerstats WHERE hits IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    HitStats AS (
        SELECT season, AVG(hits) AS mean_hits, STDDEV(hits) AS std_hits
        FROM TopHits GROUP BY season
    ),
    
    TopBlocks AS (
        SELECT * FROM (
            SELECT season, playerid, blocks, ROW_NUMBER() OVER (PARTITION BY season ORDER BY blocks DESC) AS rn
            FROM playerstats WHERE blocks IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    BlockStats AS (
        SELECT season, AVG(blocks) AS mean_blocks, STDDEV(blocks) AS std_blocks
        FROM TopBlocks GROUP BY season
    ),
    
    TopFOW AS (
        SELECT * FROM (
            SELECT season, playerid, fow, ROW_NUMBER() OVER (PARTITION BY season ORDER BY fow DESC) AS rn
            FROM playerstats WHERE fow IS NOT NULL
        ) sub WHERE rn <= 200
    ),
    FOWStats AS (
        SELECT season, AVG(fow) AS mean_fow, STDDEV(fow) AS std_fow
        FROM TopFOW GROUP BY season
    ),
    
    -- Per-game z-score stats (all stats, only players with >42 games)
    PerGameStats AS (
        SELECT p.season,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.goals::numeric / NULLIF(p.gamesplayed,0) END) AS mean_goals,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.goals::numeric / NULLIF(p.gamesplayed,0) END) AS std_goals,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.assists::numeric / NULLIF(p.gamesplayed,0) END) AS mean_assists,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.assists::numeric / NULLIF(p.gamesplayed,0) END) AS std_assists,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.points::numeric / NULLIF(p.gamesplayed,0) END) AS mean_points,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.points::numeric / NULLIF(p.gamesplayed,0) END) AS std_points,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.plusminus::numeric / NULLIF(p.gamesplayed,0) END) AS mean_plusminus,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.plusminus::numeric / NULLIF(p.gamesplayed,0) END) AS std_plusminus,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.pim::numeric / NULLIF(p.gamesplayed,0) END) AS mean_pim,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.pim::numeric / NULLIF(p.gamesplayed,0) END) AS std_pim,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.sog::numeric / NULLIF(p.gamesplayed,0) END) AS mean_sog,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.sog::numeric / NULLIF(p.gamesplayed,0) END) AS std_sog,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.gwg::numeric / NULLIF(p.gamesplayed,0) END) AS mean_gwg,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.gwg::numeric / NULLIF(p.gamesplayed,0) END) AS std_gwg,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.ppg::numeric / NULLIF(p.gamesplayed,0) END) AS mean_ppg,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.ppg::numeric / NULLIF(p.gamesplayed,0) END) AS std_ppg,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.ppa::numeric / NULLIF(p.gamesplayed,0) END) AS mean_ppa,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.ppa::numeric / NULLIF(p.gamesplayed,0) END) AS std_ppa,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.ppp::numeric / NULLIF(p.gamesplayed,0) END) AS mean_ppp,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.ppp::numeric / NULLIF(p.gamesplayed,0) END) AS std_ppp,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.shg::numeric / NULLIF(p.gamesplayed,0) END) AS mean_shg,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.shg::numeric / NULLIF(p.gamesplayed,0) END) AS std_shg,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.sha::numeric / NULLIF(p.gamesplayed,0) END) AS mean_sha,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.sha::numeric / NULLIF(p.gamesplayed,0) END) AS std_sha,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.shp::numeric / NULLIF(p.gamesplayed,0) END) AS mean_shp,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.shp::numeric / NULLIF(p.gamesplayed,0) END) AS std_shp,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.hits::numeric / NULLIF(p.gamesplayed,0) END) AS mean_hits,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.hits::numeric / NULLIF(p.gamesplayed,0) END) AS std_hits,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.blocks::numeric / NULLIF(p.gamesplayed,0) END) AS mean_blocks,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.blocks::numeric / NULLIF(p.gamesplayed,0) END) AS std_blocks,
               AVG(CASE WHEN p.gamesplayed > 42 THEN p.fow::numeric / NULLIF(p.gamesplayed,0) END) AS mean_fow,
               STDDEV(CASE WHEN p.gamesplayed > 42 THEN p.fow::numeric / NULLIF(p.gamesplayed,0) END) AS std_fow
        FROM playerstats p
        GROUP BY p.season
    )
    
    SELECT
        p.season,
        p.playerid,
        pi.playername,
        p.gamesplayed,
        
        -- counting stat z-scores
        (p.goals - g.mean_goals) / NULLIF(g.std_goals,0) AS goals_z,
        (p.assists - a.mean_assists) / NULLIF(a.std_assists,0) AS assists_z,
        (p.points - pts.mean_points) / NULLIF(pts.std_points,0) AS points_z,
        (p.plusminus - pm.mean_plusminus) / NULLIF(pm.std_plusminus,0) AS plusminus_z,
        (p.pim - pim.mean_pim) / NULLIF(pim.std_pim,0) AS pim_z,
        (p.sog - sog.mean_sog) / NULLIF(sog.std_sog,0) AS sog_z,
        (p.gwg - gwg.mean_gwg) / NULLIF(gwg.std_gwg,0) AS gwg_z,
        (p.ppg - ppg.mean_ppg) / NULLIF(ppg.std_ppg,0) AS ppg_z,
        (p.ppa - ppa.mean_ppa) / NULLIF(ppa.std_ppa,0) AS ppa_z,
        (p.ppp - ppp.mean_ppp) / NULLIF(ppp.std_ppp,0) AS ppp_z,
        (p.shg - shg.mean_shg) / NULLIF(shg.std_shg,0) AS shg_z,
        (p.sha - sha.mean_sha) / NULLIF(sha.std_sha,0) AS sha_z,
        (p.shp - shp.mean_shp) / NULLIF(shp.std_shp,0) AS shp_z,
        (p.hits - h.mean_hits) / NULLIF(h.std_hits,0) AS hits_z,
        (p.blocks - b.mean_blocks) / NULLIF(b.std_blocks,0) AS blocks_z,
        (p.fow - fow.mean_fow) / NULLIF(fow.std_fow,0) AS fow_z,
        
        -- per-game z-scores
        (p.goals::numeric / NULLIF(p.gamesplayed,0) - pg.mean_goals) / NULLIF(pg.std_goals,0) AS goals_per_gp_z,
        (p.assists::numeric / NULLIF(p.gamesplayed,0) - pg.mean_assists) / NULLIF(pg.std_assists,0) AS assists_per_gp_z,
        (p.points::numeric / NULLIF(p.gamesplayed,0) - pg.mean_points) / NULLIF(pg.std_points,0) AS points_per_gp_z,
        (p.plusminus::numeric / NULLIF(p.gamesplayed,0) - pg.mean_plusminus) / NULLIF(pg.std_plusminus,0) AS plusminus_per_gp_z,
        (p.pim::numeric / NULLIF(p.gamesplayed,0) - pg.mean_pim) / NULLIF(pg.std_pim,0) AS pim_per_gp_z,
        (p.sog::numeric / NULLIF(p.gamesplayed,0) - pg.mean_sog) / NULLIF(pg.std_sog,0) AS sog_per_gp_z,
        (p.gwg::numeric / NULLIF(p.gamesplayed,0) - pg.mean_gwg) / NULLIF(pg.std_gwg,0) AS gwg_per_gp_z,
        (p.ppg::numeric / NULLIF(p.gamesplayed,0) - pg.mean_ppg) / NULLIF(pg.std_ppg,0) AS ppg_per_gp_z,
        (p.ppa::numeric / NULLIF(p.gamesplayed,0) - pg.mean_ppa) / NULLIF(pg.std_ppa,0) AS ppa_per_gp_z,
        (p.ppp::numeric / NULLIF(p.gamesplayed,0) - pg.mean_ppp) / NULLIF(pg.std_ppp,0) AS ppp_per_gp_z,
        (p.shg::numeric / NULLIF(p.gamesplayed,0) - pg.mean_shg) / NULLIF(pg.std_shg,0) AS shg_per_gp_z,
        (p.sha::numeric / NULLIF(p.gamesplayed,0) - pg.mean_sha) / NULLIF(pg.std_sha,0) AS sha_per_gp_z,
        (p.shp::numeric / NULLIF(p.gamesplayed,0) - pg.mean_shp) / NULLIF(pg.std_shp,0) AS shp_per_gp_z,
        (p.hits::numeric / NULLIF(p.gamesplayed,0) - pg.mean_hits) / NULLIF(pg.std_hits,0) AS hits_per_gp_z,
        (p.blocks::numeric / NULLIF(p.gamesplayed,0) - pg.mean_blocks) / NULLIF(pg.std_blocks,0) AS blocks_per_gp_z,
        (p.fow::numeric / NULLIF(p.gamesplayed,0) - pg.mean_fow) / NULLIF(pg.std_fow,0) AS fow_per_gp_z
        
    FROM playerstats p
    LEFT JOIN GoalStats g ON p.season = g.season
    LEFT JOIN AssistStats a ON p.season = a.season
    LEFT JOIN PointStats pts ON p.season = pts.season
    LEFT JOIN PlusMinusStats pm ON p.season = pm.season
    LEFT JOIN PIMStats pim ON p.season = pim.season
    LEFT JOIN SOGStats sog ON p.season = sog.season
    LEFT JOIN GWGStats gwg ON p.season = gwg.season
    LEFT JOIN PPGStats ppg ON p.season = ppg.season
    LEFT JOIN PPAStats ppa ON p.season = ppa.season
    LEFT JOIN PPPStats ppp ON p.season = ppp.season
    LEFT JOIN SHGStats shg ON p.season = shg.season
    LEFT JOIN SHAStats sha ON p.season = sha.season
    LEFT JOIN SHPStats shp ON p.season = shp.season
    LEFT JOIN HitStats h ON p.season = h.season
    LEFT JOIN BlockStats b ON p.season = b.season
    LEFT JOIN FOWStats fow ON p.season = fow.season
    LEFT JOIN PerGameStats pg ON p.season = pg.season
    LEFT JOIN playerinfo pi ON p.playerid = pi.playerid
) sub
WHERE gamesplayed IS NOT NULL
ORDER BY goals_per_gp_z DESC;

------------------------------------

SELECT playerid, playername, season, goals_z, goals_per_gp_z
FROM playerstats_zscores
where goals_per_gp_z is not null
ORDER BY goals_per_gp_z DESC
LIMIT 10;

SELECT playerid, playername, season, assists_z, assists_per_gp_z
FROM playerstats_zscores
WHERE assists_per_gp_z IS NOT NULL
ORDER BY assists_per_gp_z DESC
LIMIT 10;

select season, gamesplayed from playerstats where playerid = 6745;

CREATE VIEW playerRatings AS
SELECT
    playerid,
    season,
    playername,
    gamesplayed,
    -- sum of all regular z-scores
    (goals_z + assists_z + points_z + sog_z + gwg_z + ppp_z + hits_z + blocks_z + fow_z) AS rating_zscore,
    -- sum of all per-game z-scores
    (goals_per_gp_z + assists_per_gp_z + points_per_gp_z + sog_per_gp_z + gwg_per_gp_z + ppp_per_gp_z + hits_per_gp_z + blocks_per_gp_z + fow_per_gp_z) AS rating_zscore_per_gp
FROM playerstats_zscores
WHERE gamesplayed IS NOT NULL
ORDER BY rating_zscore_per_gp DESC;

select * from playerRatings 
where rating_zscore_per_gp is not null and gamesPlayed > 10 and season = '2024';

select * from playerteams pt 
left join teams t on t.teamid = pt.teamid
left join games g on t.teamid = g.HomeTeamID or t.teamid = g.AwayTeamID
where pt.playerid = 4240 and g.gamedate = %s;

CREATE VIEW playerstats_pergame AS
SELECT
    playerid,
    season,
    gamesplayed,
    -- per-game stats
    CASE WHEN gamesplayed > 0 THEN goals::float / gamesplayed ELSE 0 END AS goals_pergp,
    CASE WHEN gamesplayed > 0 THEN assists::float / gamesplayed ELSE 0 END AS assists_pergp,
    CASE WHEN gamesplayed > 0 THEN points::float / gamesplayed ELSE 0 END AS points_pergp,
    CASE WHEN gamesplayed > 0 THEN plusminus::float / gamesplayed ELSE 0 END AS plusminus_pergp,
    CASE WHEN gamesplayed > 0 THEN pim::float / gamesplayed ELSE 0 END AS pim_pergp,
    CASE WHEN gamesplayed > 0 THEN sog::float / gamesplayed ELSE 0 END AS sog_pergp,
    CASE WHEN gamesplayed > 0 THEN gwg::float / gamesplayed ELSE 0 END AS gwg_pergp,
    CASE WHEN gamesplayed > 0 THEN ppp::float / gamesplayed ELSE 0 END AS ppp_pergp,
    CASE WHEN gamesplayed > 0 THEN shp::float / gamesplayed ELSE 0 END AS shp_pergp,
    CASE WHEN gamesplayed > 0 THEN hits::float / gamesplayed ELSE 0 END AS hits_pergp,
    CASE WHEN gamesplayed > 0 THEN blocks::float / gamesplayed ELSE 0 END AS blocks_pergp,
    CASE WHEN gamesplayed > 0 THEN fow::float / gamesplayed ELSE 0 END AS fow_pergp
FROM playerstats;

SELECT startdate, enddate
FROM fantasyTeamWeeks
WHERE fantasyTeamID = 46
  AND enddate >= CURRENT_DATE
ORDER BY enddate ASC
LIMIT 1;

ALTER TABLE fantasyteamweeks
ADD COLUMN goals NUMERIC,
ADD COLUMN assists NUMERIC,
ADD COLUMN points NUMERIC,
ADD COLUMN plusminus NUMERIC,
ADD COLUMN pim NUMERIC,
ADD COLUMN sog NUMERIC,
ADD COLUMN gwg NUMERIC,
ADD COLUMN ppp NUMERIC,
ADD COLUMN ppg NUMERIC,
ADD COLUMN ppa NUMERIC,
ADD COLUMN shp NUMERIC,
ADD COLUMN shg NUMERIC,
ADD COLUMN sha NUMERIC,
ADD COLUMN hits NUMERIC,
ADD COLUMN blocks NUMERIC,
ADD COLUMN fow NUMERIC,
ADD COLUMN gamesplayed NUMERIC;

--Check my rosters
select pi.PlayerName, pi.playerID, p.Position, t.FullName, ft.fantasyTeamName, ft.fantasyLeagueID, ps.goals, ps.fow, ps.hits, ps.gamesPlayed, fl.fantasyLeagueID, ps.season
from playerInfo pi
left join playerPositions pp on pi.playerID = pp.playerID
left join positions p on p.PositionID = pp.PositionID
left join playerteams pt on pt.playerID = pi.playerID
left join teams t on t.teamID = pt.teamID
left join playerFantasyTeams pft on pft.playerID = pi.playerid
left join fantasyTeams ft on ft.fantasyTeamID = pft.fantasyTeamID
left join fantasyLeagues fl on ft.fantasyLeagueID = fl.fantasyLeagueID and ft.gameID = fl.gameID 
left join playerstats ps on ps.playerID = pi.playerID  
where ft.fantasyTeamID=46 and ps.season = '2025' --or fantasyTeamName = ; 
order by fl.fantasyLeagueID;

SELECT startdate, enddate FROM fantasyTeamWeeks WHERE fantasyTeamID = 46 AND enddate >= CURRENT_DATE ORDER BY enddate DESC LIMIT 1;

select * from playerFantasyTeams where fantasyteamid = 46;

update playerFantasyTeams set droppable = TRUE where fantasyteamid = 46 and playerid = 7321;

--Query players that are FA, not injured, not goalies, dont have 0 gp
select distinct(ps.playerid)
from playerstats ps
inner join playerPositions pp on ps.playerid = pp.playerid
-- Exclude players that are owned in this league
where ps.playerid not in (
    select distinct(pft.playerid) from playerFantasyTeams pft 
    inner join fantasyteams ft on ft.fantasyteamid = pft.fantasyteamid 
    where ft.fantasyLeagueID = 13543 and ft.gameid=465
)
--Exclude players that are injured or goalies
and ps.playerid not in(
    select distinct(pp.playerid) 
    from playerPositions pp
    inner join positions p on pp.positionid = p.positionid
    where p.position like '%IR%' or p.position = 'DTD' or p.position = 'O' or p.position = 'G'
)
and ps.playerid not in(
    SELECT playerid
    FROM playerstats
    GROUP BY playerid
    HAVING COALESCE(SUM(gamesplayed), 0) = 0
);


--Same as above but join to stats rating

SELECT DISTINCT ps.playerid
    FROM playerstats ps
    INNER JOIN playerPositions pp ON ps.playerid = pp.playerid
    -- Exclude players that are owned in this league
    WHERE ps.playerid NOT IN (
        SELECT DISTINCT pft.playerid
        FROM playerFantasyTeams pft
        INNER JOIN fantasyteams ft ON ft.fantasyteamid = pft.fantasyteamid
        WHERE ft.fantasyLeagueID = 13543 AND ft.gameid = 465
    )
    -- Exclude players that are injured or goalies
    AND ps.playerid NOT IN (
        SELECT DISTINCT pp.playerid
        FROM playerPositions pp
        INNER JOIN positions p ON pp.positionid = p.positionid
        WHERE p.position LIKE '%%IR%%' OR p.position = 'DTD' OR p.position = 'O' OR p.position = 'G'
    )
    -- Exclude players that never played (0 GP)
    AND ps.playerid NOT IN (
        SELECT playerid
        FROM playerstats
        GROUP BY playerid
        HAVING COALESCE(SUM(gamesplayed), 0) = 0
    );

--Create view
CREATE OR REPLACE VIEW playerRatingsOverall AS
WITH season_weights AS (
    SELECT
        playerid,
        season,
        playername,
        gamesplayed,
        rating_zscore,
        rating_zscore_per_gp,
        -- Rank seasons for each player: most recent = 1
        ROW_NUMBER() OVER (PARTITION BY playerid ORDER BY season DESC) AS season_rank
    FROM playerratings
),
weighted AS (
    SELECT
        playerid,
        playername,
        season,
        rating_zscore,
        rating_zscore_per_gp,
        gamesplayed,
        -- Weight = GP * recency factor
        -- GREATEST ensures weight is not negative
        GREATEST(gamesplayed * (1.0 - (season_rank - 1) * 0.1), 0) AS combined_weight
    FROM season_weights
),
aggregated AS (
    SELECT
        playerid,
        playername,
        SUM(rating_zscore * combined_weight) / NULLIF(SUM(combined_weight), 0) AS rating_zscore_weighted,
        SUM(rating_zscore_per_gp * combined_weight) / NULLIF(SUM(combined_weight), 0) AS rating_zscore_per_gp_weighted,
        SUM(gamesplayed) AS total_gamesplayed
    FROM weighted
    GROUP BY playerid, playername
)


SELECT *
FROM aggregated
WHERE rating_zscore_weighted IS NOT NULL
  AND rating_zscore_per_gp_weighted IS NOT NULL
ORDER BY rating_zscore_weighted DESC;



SELECT DISTINCT ps.playerid
FROM playerstats ps
INNER JOIN playerPositions pp ON ps.playerid = pp.playerid
INNER JOIN playerRatingsOverall pro ON ps.playerid = pro.playerid
-- Exclude players that are owned in this league
WHERE ps.playerid NOT IN (
    SELECT DISTINCT pft.playerid
    FROM playerFantasyTeams pft
    INNER JOIN fantasyteams ft ON ft.fantasyteamid = pft.fantasyteamid
    WHERE ft.fantasyLeagueID = %s AND ft.gameid = %s
)
-- Exclude players that are injured or goalies
AND ps.playerid NOT IN (
    SELECT DISTINCT pp.playerid
    FROM playerPositions pp
    INNER JOIN positions p ON pp.positionid = p.positionid
    WHERE p.position LIKE '%%IR%%' OR p.position = 'DTD' OR p.position = 'O' OR p.position = 'G'
)
-- Exclude players that never played (0 GP)
AND ps.playerid NOT IN (
    SELECT playerid
    FROM playerstats
    GROUP BY playerid
    HAVING COALESCE(SUM(gamesplayed), 0) = 0
)
-- Minimum total games played requirement
AND pro.total_gamesplayed >= 25;

INSERT INTO
fantasyleagues (fantasyleagueid, gameid, fantasyleaguename, pickupsperweek, positions, statCategories)
VALUES
(56399, 465, 'Legumes League 2025', 5, '["LW", "LW", "C", "C", "RW", "RW", "D", "D", "D", "D"]', '["goals", "assists", "points", "plusminus", "ppp", "gwg", "hits", "blocks"]');

INSERT INTO
fantasyleagues (fantasyleagueid, gameid, fantasyleaguename, pickupsperweek, positions, statCategories)
VALUES
(129743, 465, 'Grinders Game 2025', 5, '["F", "F", "F", "F", "F", "F", "F", "F", "F", "F", "D", "D", "D", "D", "D", "D", "D", "D", "D", "D", "Util", "Util", "Util", "Util", "Util"]', '["plusminus", "pim", "ppa", "shp", "gwg", "sog", "fow", "hits", "blocks"]');

INSERT INTO positions (positionid, position, positionfull)
VALUES (11, 'Util', 'Utility');

INSERT INTO positions (positionid, position, positionfull)
VALUES (12, 'F', 'Forward');


INSERT INTO positions (positionid, position, positionfull)
VALUES (13, 'D', 'Defense');



-- View roster and droppable players
SELECT 
  p.*, 
  f.droppable
FROM playerinfo p
JOIN playerfantasyteams f
  ON p.playerid = f.playerid
WHERE f.fantasyteamid = 54
ORDER BY f.droppable DESC;
--My teams 
-- 54 - my team legumes 
-- 64 - grinders - boahs bold team
-- 65 - bird, 
-- 46 - my team victor league
-- 42 - victors team
-- 55 whitelay in legume
-- 53 foxwells team in regular league

-- Set player to droppable T/F
UPDATE playerfantasyteams
SET droppable = FALSE
WHERE fantasyteamid = 46   -- replace with your team ID
  AND playerid = 30546;     -- replace 1234 with your player ID (y)

SELECT ft.fantasyteamid FROM playerFantasyTeams pft 
Left Join fantasyteams ft on pft.FantasyTeamID = ft.FantasyTeamID     
WHERE pft.playerid = 5387 and ft.fantasyLeagueID = 13543;

select * from fantasyteamweeks 
where (fantasyteamid = 64 or fantasyteamid = 54) and weeknum > 7
order by weeknum asc;

select * from fantasyteamweeks 
where (fantasyteamid = 64 or fantasyteamid = 54 or fantasyTeamID = 46)
order by weeknum asc;

UPDATE fantasyteamweeks
SET pickupsremaining = 5
WHERE fantasyteamid = 46
  AND weeknum = 7;

SELECT * FROM fantasyTeamWeeks WHERE weeknum = 1 AND fantasyteamid = 64;

select * from playerinfo pi
left join playerPositions pp on pp.playerid = pi.playerid
left join positions p on p.positionid = pp.positionid
where pi.playerid=5376;

SELECT *
FROM fantasyteamweeks
where weeknum <= 7
ORDER BY fantasyteamid, weeknum;

--DROP PLAYER
--TEST WE ARE GRABBING RIGHT PLAYER
SELECT *
FROM playerfantasyteams
WHERE playerid = 6459
  AND fantasyteamid = 64;
-- DROP


--Moving to sheets
COPY fantasyteamweeks
TO '/C:/Users/Noah/Desktop/Code/2025/tempMovingToSheets/fantasyteamweeks.csv'
WITH CSV HEADER;

\COPY fantasyleagues TO 'C:\Users\Noah\Desktop\Code\2025\tempMovingToSheets\fantasyteamweeks.csv' CSV HEADER;

SELECT 
    column_name, 
    data_type
FROM information_schema.columns
WHERE table_name = 'fantasyleagues'
  AND column_name = 'statcategories';


-- Re-create the view
CREATE VIEW v_dashboard_myteam AS
WITH latest_stats AS (
    SELECT DISTINCT ON (playerid) *
    FROM playerstats
    ORDER BY playerid, season DESC
)
SELECT
    pi.playerid,
    pi.playername,
    pi.playerpicture, -- just added this 02/27/2026

    -- IDs added
    ft.fantasyteamid,
    fl.fantasyleagueid,
    fl.gameid,

    ft.fantasyteamname,
    fl.fantasyleaguename,
    ft.fantasymanageremail,

    t.fullname AS nhlteamname,

    pft.droppable,

    -- Combine multiple positions into one string
    STRING_AGG(DISTINCT p.position, ', ') AS positions,

    -- Player stats (from latest_stats)
    ps.goals,
    ps.assists,
    ps.points,
    ps.plusminus,
    ps.pim,
    ps.sog,
    ps.gwg,
    ps.ppg,
    ps.ppa,
    ps.ppp,
    ps.shg,
    ps.sha,
    ps.shp,
    ps.hits,
    ps.blocks

FROM playerinfo pi

LEFT JOIN playerteams pt
    ON pi.playerid = pt.playerid
LEFT JOIN teams t
    ON pt.teamid = t.teamid

JOIN playerfantasyteams pft
    ON pi.playerid = pft.playerid
JOIN fantasyteams ft
    ON pft.fantasyteamid = ft.fantasyteamid
JOIN fantasyleagues fl
    ON ft.fantasyleagueid = fl.fantasyleagueid
   AND ft.gameid = fl.gameid

-- Positions
LEFT JOIN playerpositions pp
    ON pi.playerid = pp.playerid
LEFT JOIN positions p
    ON pp.positionid = p.positionid

-- Latest season stats
LEFT JOIN latest_stats ps
    ON pi.playerid = ps.playerid

GROUP BY
    pi.playerid,
    pi.playername,
    ft.fantasyteamid,
    fl.fantasyleagueid,
    fl.gameid,
    ft.fantasyteamname,
    fl.fantasyleaguename,
    ft.fantasymanageremail,
    t.fullname,
    pft.droppable,
    ps.goals,
    ps.assists,
    ps.points,
    ps.plusminus,
    ps.pim,
    ps.sog,
    ps.gwg,
    ps.ppg,
    ps.ppa,
    ps.ppp,
    ps.shg,
    ps.sha,
    ps.shp,
    ps.hits,
    ps.blocks;

\copy v_dashboard_myteam TO 'C:\Users\Noah\Desktop\Code\2025\tempMovingToSheets\v_dashboard_myteam.csv' WITH CSV HEADER;

\copy (SELECT * FROM v_dashboard_myteam) 
TO 'C:\Users\Noah\Desktop\Code\2025\tempMovingToSheets\v_dashboard_myteam.csv' 
WITH CSV HEADER

\copy (SELECT * FROM v_dashboard_myteam_goalies) TO 'C:\Users\Noah\Desktop\Code\2025\tempMovingToSheets\v_dashboard_myteam_goalies.csv' WITH CSV HEADER;

select * from v_dashboard_myteam where fantasyteamname = 'Washington Capy(bara)tals' and fantasyleaguename = 'Grinders Game 2025';

---CREATE VIEW BUT FOR GOALIE
CREATE OR REPLACE VIEW v_dashboard_myteam_goalies AS
WITH latest_goalie_stats AS (
    SELECT DISTINCT ON (playerid) *
    FROM goaliestats
    ORDER BY playerid, season DESC
)
SELECT
    pi.playerid,
    pi.playername,
    pi.playerpicture,

    -- IDs
    ft.fantasyteamid,
    fl.fantasyleagueid,
    fl.gameid,

    ft.fantasyteamname,
    fl.fantasyleaguename,
    ft.fantasymanageremail,

    t.fullname AS nhlteamname,

    pft.droppable,

    -- Positions (goalies only pass WHERE EXISTS)
    STRING_AGG(DISTINCT p.position, ', ') AS positions,

    -- Goalie stats (latest season)
    gs.gamesplayed,
    gs.gamesstarted,
    gs.wins,
    gs.losses,
    gs.ga,
    gs.gaa,
    gs.sa,
    gs.sv,
    gs.svpct,
    gs.sho

FROM playerinfo pi

-- NHL team
LEFT JOIN playerteams pt
    ON pi.playerid = pt.playerid
LEFT JOIN teams t
    ON pt.teamid = t.teamid

-- Fantasy ownership
JOIN playerfantasyteams pft
    ON pi.playerid = pft.playerid
JOIN fantasyteams ft
    ON pft.fantasyteamid = ft.fantasyteamid
JOIN fantasyleagues fl
    ON ft.fantasyleagueid = fl.fantasyleagueid
   AND ft.gameid = fl.gameid

-- Positions
LEFT JOIN playerpositions pp
    ON pi.playerid = pp.playerid
LEFT JOIN positions p
    ON pp.positionid = p.positionid

-- Latest goalie stats
LEFT JOIN latest_goalie_stats gs
    ON pi.playerid = gs.playerid

-- ✅ Only include true goalies
WHERE EXISTS (
    SELECT 1
    FROM playerpositions pp2
    JOIN positions p2
        ON pp2.positionid = p2.positionid
    WHERE pp2.playerid = pi.playerid
      AND p2.position = 'G'
)

GROUP BY
    pi.playerid,
    pi.playername,
    pi.playerpicture,
    ft.fantasyteamid,
    fl.fantasyleagueid,
    fl.gameid,
    ft.fantasyteamname,
    fl.fantasyleaguename,
    ft.fantasymanageremail,
    t.fullname,
    pft.droppable,
    gs.gamesplayed,
    gs.gamesstarted,
    gs.wins,
    gs.losses,
    gs.ga,
    gs.gaa,
    gs.sa,
    gs.sv,
    gs.svpct,
    gs.sho;


CREATE VIEW v_playersSummary AS
SELECT
    -- Player info
    pi.playername,
    pi.playerpicture,

    -- Position (1 row per position)
    pos.position,

    -- NHL team
    t.fullname AS nhlteamname,

    -- Fantasy team info
    ft.fantasyteamid,
    ft.fantasyteamname,
    ft.fantasymanageremail,

    -- Fantasy league info
    fl.fantasyleaguename,

    -- Player stats (all columns)
    ps.*

FROM playerinfo pi

-- Player stats
LEFT JOIN playerstats ps
    ON ps.playerid = pi.playerid

-- Player - fantasy team link
LEFT JOIN playerfantasyteams pft
    ON pft.playerid = pi.playerid

LEFT JOIN fantasyteams ft
    ON ft.fantasyteamid = pft.fantasyteamid

LEFT JOIN fantasyleagues fl
    ON fl.fantasyleagueid = ft.fantasyleagueid
   AND fl.gameid = ft.gameid

-- Player - positions (1-to-many)
LEFT JOIN playerpositions pp
    ON pp.playerid = pi.playerid

LEFT JOIN positions pos
    ON pos.positionid = pp.positionid

-- Player - NHL team
LEFT JOIN playerteams pt
    ON pt.playerid = pi.playerid

LEFT JOIN teams t
    ON t.teamid = pt.teamid;


--Add goalie columns to fantasy weeks
ALTER TABLE fantasyteamweeks
ADD COLUMN wins INT,
ADD COLUMN losses INT,
ADD COLUMN GA INT,
ADD COLUMN GAA DECIMAL,
ADD COLUMN SA INT,
ADD COLUMN SV INT,
ADD COLUMN SVPCT DECIMAL,
ADD COLUMN SHO INT;

ALTER TABLE fantasyleagues
ADD COLUMN goaliepositions TEXT;

UPDATE fantasyleagues
SET  goaliepositions = '["G", "G"]'
WHERE fantasyleagueid IN (13543, 56399, 129743);

UPDATE fantasyleagues
SET 
    goaliepositions = '["G", "G"]',
    goaliecategories = '["GA", "SV", "SVPCT", "SHO"]'
WHERE fantasyleagueid IN (13543, 56399);

--Create goalie rating table
CREATE OR REPLACE VIEW v_goalie_ratings AS
WITH base AS (
    SELECT
        playerid,
        season,
        gamesplayed,
        gamesstarted,
        gaa,
        svpct,

        wins::float / gamesstarted AS win_pct,
        sho::float  / gamesstarted AS sho_pct
    FROM goaliestats
    WHERE
        gamesplayed  > 0
        AND gamesstarted > 0
),

ranked AS (
    SELECT
        *,
        RANK() OVER (PARTITION BY season ORDER BY win_pct DESC) AS win_pct_rank,
        RANK() OVER (PARTITION BY season ORDER BY sho_pct DESC) AS sho_pct_rank,
        RANK() OVER (PARTITION BY season ORDER BY svpct DESC)  AS svpct_rank,
        RANK() OVER (PARTITION BY season ORDER BY gaa ASC)     AS gaa_rank
    FROM base
),

scored AS (
    SELECT
        *,
        (
            win_pct_rank +
            sho_pct_rank +
            svpct_rank +
            gaa_rank
        ) / 4.0 AS raw_rating
    FROM ranked
)

SELECT
    playerid,
    season,
    gamesplayed,
    gamesstarted,
    gaa,
    svpct,
    win_pct,
    sho_pct,

    win_pct_rank,
    sho_pct_rank,
    svpct_rank,
    gaa_rank,

    raw_rating,

    CASE
        WHEN MAX(raw_rating) OVER (PARTITION BY season)
           = MIN(raw_rating) OVER (PARTITION BY season)
        THEN 1.0
        ELSE
            1.0 -
            (
                (raw_rating - MIN(raw_rating) OVER (PARTITION BY season))
                /
                (MAX(raw_rating) OVER (PARTITION BY season)
                 - MIN(raw_rating) OVER (PARTITION BY season))
            )
    END AS rating

FROM scored;


    --------------------------



---Query players played yesterday
SELECT count(DISTINCT pi.playerid)
FROM playerinfo pi
JOIN playerteams pt ON pi.playerid = pt.playerid
WHERE EXISTS (
    SELECT 1
    FROM games g
    WHERE 
        (g.hometeamid = pt.teamid OR g.awayteamid = pt.teamid)
        AND g.gamedate = CURRENT_DATE - INTERVAL '1 day'
);


-- Select leagues
select * from fantasyleagues where fantasyleagueid = 56399;

CREATE TABLE leaguestats (
    fantasyleagueid INT NOT NULL,
    gameid INT NOT NULL,
    statid TEXT NOT NULL,

    -- Composite primary key
    CONSTRAINT pk_leaguestats PRIMARY KEY (fantasyleagueid, gameid, statid),

    -- Foreign key to fantasyleagues (composite key)
    CONSTRAINT fk_leaguestats_league
        FOREIGN KEY (fantasyleagueid, gameid)
        REFERENCES fantasyleagues (fantasyleagueid, gameid)
);

CREATE TABLE stats (
    statid TEXT PRIMARY KEY,
    statname TEXT NOT NULL,
    displayorder INT NOT NULL
);

ALTER TABLE leaguestats
ADD CONSTRAINT fk_leaguestats_stat
FOREIGN KEY (statid)
REFERENCES stats(statid);

INSERT INTO stats (statid, statname, displayorder) VALUES
('goals', 'goals', 1),
('assists', 'assists', 2),
('points', 'points', 3),
('plusminus', 'plusminus', 4),
('pim', 'pim', 5),
('sog', 'sog', 6),
('gwg', 'gwg', 7),
('ppg', 'ppg', 8),
('ppa', 'ppa', 9),
('ppp', 'ppp', 10),
('shg', 'shg', 11),
('sha', 'sha', 12),
('shp', 'shp', 13),
('hits', 'hits', 14),
('blocks', 'blocks', 15),
('fow', 'fow', 16),
('gamesplayed', 'gamesplayed', 17),
('gamesstarted', 'gamesstarted', 18),
('wins', 'wins', 19),
('losses', 'losses', 20),
('ga', 'ga', 21),
('gaa', 'gaa', 22),
('sa', 'sa', 23),
('sv', 'sv', 24),
('svpct', 'svpct', 25),
('sho', 'sho', 26);

-- Corrected population of leaguestats
INSERT INTO leaguestats (fantasyleagueid, gameid, statid)
SELECT
    f.fantasyleagueid,
    f.gameid,
    s.value::text AS statid
FROM fantasyleagues f,
     json_array_elements_text(f.statcategories::json) AS s
JOIN stats st ON st.statid = s.value::text;

-- Corrected population of leaguestats
INSERT INTO leaguestats (fantasyleagueid, gameid, statid)
SELECT
    f.fantasyleagueid,
    f.gameid,
    s.value::text AS statid
FROM fantasyleagues f,
     json_array_elements_text(f.goaliecategories::json) AS s
JOIN stats st ON st.statid = s.value::text;

INSERT INTO leaguestats (fantasyleagueid, gameid, statid) VALUES
-- Fantasyleague 13543
(13543, 465, 'wins'),
(13543, 465, 'gaa'),
(13543, 465, 'svpct'),
(13543, 465, 'sho'),

-- Fantasyleague 129743
(129743, 465, 'ga'),
(129743, 465, 'sv'),
(129743, 465, 'sho'),

-- Fantasyleague 56399
(56399, 465, 'wins'),
(56399, 465, 'gaa'),
(56399, 465, 'svpct'),
(56399, 465, 'sho');

UPDATE fantasyleagues
SET goaliecategories = '["wins", "gaa", "svpct", "sho"]'
WHERE fantasyleagueid = 56399;

UPDATE fantasyleagues
SET goaliecategories = '["ga", "sv", "sho"]'
WHERE fantasyleagueid = 129743;

COPY (
    SELECT *
    FROM v_fantasyweekspredictions_latest
) TO 'C:\Users\Noah\Desktop\Code\2025\SQL Export\fantasy_predictions.csv'
WITH CSV HEADER;

-- 1️⃣ Drop the old view if it exists
DROP VIEW IF EXISTS v_fantasyweekspredictions_latest;

-- 2️⃣ Recreate the view with pickup difference columns (overwritten by new version)
CREATE VIEW v_fantasyweekspredictions_latest AS
SELECT
    t.*,
    -- Difference between projected stats with and without pickups
    COALESCE(projwithpickups,0) - COALESCE(projnopickups,0) AS increasefrompickups,
    -- Difference for opponent projections
    COALESCE(opponentprojwithpickups,0) - COALESCE(opponentprojnopickups,0) AS opponentincreasefrompickups,
    COALESCE(ft.fantasymanageremail, '') AS fantasymanageremail
FROM (
    SELECT
        fwp.*,
        MAX(dategenerated) OVER (PARTITION BY fantasyteamid) AS max_date
    FROM fantasyweekspredictions fwp
) t
LEFT JOIN fantasyteams ft
    ON t.fantasyteamid = ft.fantasyteamid
WHERE t.dategenerated = t.max_date;


-- 2️⃣ Recreate the view with pickup difference columns NEW
CREATE OR REPLACE VIEW v_fantasyweekspredictions_latest AS
SELECT
    t.fantasyteamid,
    ROUND(t.projnopickups, 2) AS projnopickups,
    ROUND(t.projwithpickups, 2) AS projwithpickups,
    ROUND(COALESCE(t.projwithpickups,0) - COALESCE(t.projnopickups,0), 2) AS increasefrompickups,
    ROUND(t.opponentprojnopickups, 2) AS opponentprojnopickups,
    ROUND(t.opponentprojwithpickups, 2) AS opponentprojwithpickups,
    ROUND(COALESCE(t.opponentprojwithpickups,0) - COALESCE(t.opponentprojnopickups,0), 2) AS opponentincreasefrompickups,
    COALESCE(ft.fantasymanageremail, '') AS fantasymanageremail,
    COALESCE(ft.fantasyteamname, '') AS fantasyteamname,
    COALESCE(fl.fantasyleaguename, '') AS fantasyleaguename,
    t.statid,
    COALESCE(s.displayorder, 0) AS displayorder,
    t.dategenerated
FROM (
    SELECT
        fwp.*,
        MAX(dategenerated) OVER (PARTITION BY fantasyteamid) AS max_date
    FROM fantasyweekspredictions fwp
) t
LEFT JOIN fantasyteams ft
    ON t.fantasyteamid = ft.fantasyteamid
LEFT JOIN fantasyleagues fl
    ON ft.fantasyleagueid = fl.fantasyleagueid
    AND ft.gameid = fl.gameid
LEFT JOIN leaguestats ls
    ON fl.fantasyleagueid = ls.fantasyleagueid
    AND fl.gameid = ls.gameid
    AND t.statid = ls.statid
LEFT JOIN stats s
    ON ls.statid = s.statid
WHERE t.dategenerated = t.max_date
ORDER BY t.fantasyteamid, s.displayorder;




--- add this so that we have test data where difference in stats is +1/2
INSERT INTO fantasyweekspredictions (
    weeknum,
    fantasyteamid,
    dategenerated,
    statid,
    projnopickups,
    projwithpickups,
    opponentprojnopickups,
    opponentprojwithpickups
)
SELECT
    weeknum,
    fantasyteamid,
    dategenerated + INTERVAL '1 day',
    statid,
    projnopickups,

    CASE
        WHEN statid IN ('wins','gaa','svpct','sho','ga','sv','sa','gamesplayed','gamesstarted','losses')
            THEN projwithpickups
        WHEN random() < 0.5
            THEN projwithpickups + 1
        ELSE projwithpickups + 2
    END,

    opponentprojnopickups,
    opponentprojwithpickups
FROM fantasyweekspredictions
WHERE DATE(dategenerated) = CURRENT_DATE;


CREATE TABLE pickups (
    weeknum INT NOT NULL,
    fantasyteamid INT NOT NULL,
    dategenerated DATE NOT NULL,
    adddate DATE,
    playeraddid INT NOT NULL,
    playerdropid INT,

    CONSTRAINT pk_pickups 
        PRIMARY KEY (fantasyteamid, dategenerated, playeraddid),

    CONSTRAINT fk_pickups_fantasyteamweeks
        FOREIGN KEY (weeknum, fantasyteamid)
        REFERENCES fantasyteamweeks (weeknum, fantasyteamid)
);

UPDATE playerfantasyteams
SET droppable = True
WHERE playerid = 30221
AND fantasyteamid = 46;

DROP VIEW IF EXISTS v_pickups_latest;

CREATE VIEW v_pickups_latest AS
WITH ranked_pickups AS (
    SELECT
        p.*,
        MAX(p.dategenerated) OVER (
            PARTITION BY p.fantasyteamid
        ) AS latest_dategenerated
    FROM pickups p
),
player_positions_csv AS (
    SELECT
        pp.playerid,
        STRING_AGG(pos.position, ', ' ORDER BY pos.position) AS positions
    FROM playerpositions pp
    JOIN positions pos
        ON pp.positionid = pos.positionid
    GROUP BY pp.playerid
)
SELECT
    rp.weeknum,
    rp.fantasyteamid,
    rp.dategenerated,
    rp.adddate,
    rp.playeraddid,
    rp.playerdropid,

    -- Fantasy team info
    ft.fantasymanageremail,
    ft.fantasyteamname,
    fl.fantasyleaguename,

    -- Player names
    pa.playername AS playeraddname,
    pd.playername AS playerdropname,

    -- Positions (CSV)
    ppos_add.positions AS playeraddpositions,
    ppos_drop.positions AS playerdroppositions,

    -- NHL team info
    t_add.abbrevation AS playeradd_teamabbreviation,
    t_add.fullname AS playeradd_teamfullname,
    t_drop.abbrevation AS playerdrop_teamabbreviation,
    t_drop.fullname AS playerdrop_teamfullname

FROM ranked_pickups rp

-- Fantasy team / league
JOIN fantasyteams ft
    ON rp.fantasyteamid = ft.fantasyteamid
JOIN fantasyleagues fl
    ON ft.fantasyleagueid = fl.fantasyleagueid
   AND ft.gameid = fl.gameid

-- Player info
LEFT JOIN playerinfo pa
    ON rp.playeraddid = pa.playerid
LEFT JOIN playerinfo pd
    ON rp.playerdropid = pd.playerid

-- Positions
LEFT JOIN player_positions_csv ppos_add
    ON rp.playeraddid = ppos_add.playerid
LEFT JOIN player_positions_csv ppos_drop
    ON rp.playerdropid = ppos_drop.playerid

-- NHL teams
LEFT JOIN playerteams pt_add
    ON rp.playeraddid = pt_add.playerid
LEFT JOIN teams t_add
    ON pt_add.teamid = t_add.teamid

LEFT JOIN playerteams pt_drop
    ON rp.playerdropid = pt_drop.playerid
LEFT JOIN teams t_drop
    ON pt_drop.teamid = t_drop.teamid

WHERE rp.dategenerated = rp.latest_dategenerated;

UPDATE pickups
SET playeraddid = 7143,
    playerdropid = 7535
WHERE playerdropid = 30221;


--Update determine pickups = True
select * from fantasyteams where fantasyteamid = 53 or fantasyteamid = 62;

UPDATE fantasyteams
SET determinepickups = TRUE
WHERE fantasyteamid = 53
   OR fantasyteamid = 62;

--set positions as unique

--Create lineups
CREATE TABLE lineups (
    weeknum         INTEGER NOT NULL,
    fantasyteamid   INTEGER NOT NULL,
    dategenerated   DATE NOT NULL,
    date            DATE NOT NULL,
    playerid        INTEGER NOT NULL,
    position        TEXT NOT NULL,

    PRIMARY KEY (weeknum, fantasyteamid, dategenerated, date, playerid, position),

    FOREIGN KEY (weeknum, fantasyteamid)
        REFERENCES fantasyteamweeks (weeknum, fantasyteamid),

    FOREIGN KEY (playerid)
        REFERENCES playerinfo (playerid),

    FOREIGN KEY (position)
        REFERENCES positions (position)
);

CREATE OR REPLACE VIEW v_dashboard_mylineup AS
SELECT
    -- lineups
    l.weeknum,
    l.fantasyteamid,
    l.dategenerated,
    l.date,
    l.playerid,
    l.position,

    -- playerinfo
    p.playername,
    p.playerpicture,

    -- fantasyteams
    ft.fantasymanageremail,
    ft.fantasyteamname,

    -- fantasyleagues
    fl.fantasyleaguename,

    -- team info
    t.fullname AS teamname,
    t.abbrevation AS teamabbreviation,

    -- opponent info
    opp.fullname AS opponentteamname,
    opp.abbrevation AS opponentteamabbreviation,

    -- Home / Away flag
    CASE
        WHEN g.hometeamid = t.teamid THEN 'Home'
        WHEN g.awayteamid = t.teamid THEN 'Away'
        ELSE NULL
    END AS MatchupHomeOrAway

FROM lineups l

-- player info
JOIN playerinfo p
    ON l.playerid = p.playerid

-- fantasy team
JOIN fantasyteams ft
    ON l.fantasyteamid = ft.fantasyteamid

-- fantasy league
JOIN fantasyleagues fl
    ON ft.fantasyleagueid = fl.fantasyleagueid

-- player -> team
JOIN playerteams pt
    ON p.playerid = pt.playerid

JOIN teams t
    ON pt.teamid = t.teamid

-- game for that date
LEFT JOIN games g
    ON l.date = g.gamedate
   AND (g.hometeamid = t.teamid OR g.awayteamid = t.teamid)

-- opponent team
LEFT JOIN teams opp
    ON opp.teamid =
        CASE
            WHEN g.hometeamid = t.teamid THEN g.awayteamid
            WHEN g.awayteamid = t.teamid THEN g.hometeamid
        END;

-------------------------------------------------------------------------------------------------------------------

-- Common queries to reuse

    -- View roster and droppable players
SELECT 
  pi.*, 
  f.droppable,
  p.position
FROM playerinfo pi
JOIN playerfantasyteams f
  ON pi.playerid = f.playerid
JOIN playerpositions pp 
  ON pp.playerid = pi.playerid
JOIN positions p 
  ON p.positionid = pp.positionid
WHERE f.fantasyteamid = 64
ORDER BY f.droppable DESC;

SELECT 
  pi.playerid,
  pi.playername,
  f.droppable,
  STRING_AGG(DISTINCT p.position, ', ' ORDER BY p.position) AS positions
FROM playerinfo pi
JOIN playerfantasyteams f
  ON pi.playerid = f.playerid
JOIN playerpositions pp 
  ON pp.playerid = pi.playerid
JOIN positions p 
  ON p.positionid = pp.positionid
WHERE f.fantasyteamid = 64
GROUP BY pi.playerid, pi.playername, f.droppable
ORDER BY f.droppable DESC, pi.playername;
--My teams 
-- 54 - my team legumes 
-- 64 - grinders - boahs bold team
-- 65 - bird, 
-- 46 - my team victor league
-- 42 - victors team
-- 55 whitelay in legume
-- 53 foxwells team in regular league
-- 66 foxwells team in grinders


--positions included in my team
SELECT 
    pi.*,
    f.droppable,
    STRING_AGG(p.position, ', ') AS positions
FROM playerinfo pi
JOIN playerfantasyteams f
    ON pi.playerid = f.playerid
JOIN playerpositions pp 
    ON pp.playerid = pi.playerid
JOIN positions p 
    ON p.positionid = pp.positionid
WHERE f.fantasyteamid = 54
GROUP BY pi.playerid, f.droppable
ORDER BY f.droppable DESC;


-- Set player to droppable T/F
UPDATE playerfantasyteams
SET droppable = FALSE
WHERE fantasyteamid = 54   -- replace with your team ID
  AND playerid = 30546;     -- replace 1234 with your player ID (y)
  
--TEST WE ARE GRABBING RIGHT PLAYER
SELECT *
FROM playerfantasyteams
WHERE playerid = 6132
AND fantasyteamid = 64;

-- remove / delete / drop player
DELETE FROM playerfantasyteams
WHERE playerid = 6132
AND fantasyteamid = 64;

-- view for league settings
SELECT
    fl.fantasyleagueid,
    fl.gameid,
    fl.fantasyleaguename,
    fl.pickupsperweek,
    fl.leaguetype,
    fl.pickupdelay,

    ls.statid,

    s.statname,
    s.displayorder

FROM fantasyleagues fl

LEFT JOIN leaguestats ls
    ON fl.fantasyleagueid = ls.fantasyleagueid

LEFT JOIN stats s
    ON ls.statid = s.statid

ORDER BY
    fl.fantasyleaguename,
    s.displayorder;

ALTER TABLE stats
ADD COLUMN stattype TEXT DEFAULT 'Skater';

UPDATE stats
SET stattype = 'Goalie'
WHERE displayorder >= 18;

ALTER TABLE lineups
ALTER COLUMN playerid DROP NOT NULL;

CREATE OR REPLACE VIEW V_lineups_latest as
WITH latest_dates AS (
    SELECT
        fantasyteamid,
        MAX(dategenerated) AS max_dategenerated
    FROM lineups
    GROUP BY fantasyteamid
)

SELECT
    l.weeknum,
    l.fantasyteamid,
    l.dategenerated,
    l.date,
    l.playerid,
    l.position,

    pi.playername,
    pi.playerpicture,

    ft.fantasyleagueid,
    ft.fantasyteamname,
    ft.fantasymanageremail,

    CASE 
        WHEN p.playeraddid IS NOT NULL THEN TRUE
        ELSE FALSE
    END AS ispickup,

    spg.goals_per_game,
    spg.assists_per_game,
    spg.points_per_game,
    spg.plusminus_per_game,
    spg.pim_per_game,
    spg.sog_per_game,
    spg.gwg_per_game,
    spg.ppg_per_game,
    spg.ppa_per_game,
    spg.ppp_per_game,
    spg.shg_per_game,
    spg.sha_per_game,
    spg.shp_per_game,
    spg.hits_per_game,
    spg.blocks_per_game

FROM lineups l

JOIN latest_dates ld
    ON l.fantasyteamid = ld.fantasyteamid
   AND l.dategenerated = ld.max_dategenerated

LEFT JOIN playerinfo pi
    ON l.playerid = pi.playerid

LEFT JOIN fantasyteams ft
    ON l.fantasyteamid = ft.fantasyteamid

LEFT JOIN v_pickups_latest p
    ON p.playeraddid = l.playerid 
   AND p.fantasyteamid = l.fantasyteamid

LEFT JOIN playerstats_pergame spg
    ON spg.playerid = l.playerid;


--Queit days

CREATE VIEW vw_fantasyteam_quiet_days AS

WITH week_games AS (
    SELECT
        ftw.fantasyteamid,
        ftw.weeknum,
        g.gameid,
        g.gamedate,
        g.hometeamid,
        g.awayteamid
    FROM fantasyteamweeks ftw
    JOIN games g
        ON g.gamedate BETWEEN ftw.startdate AND ftw.enddate
),

daily_game_counts AS (
    SELECT
        fantasyteamid,
        weeknum,
        gamedate,
        COUNT(*) AS games_that_day
    FROM week_games
    GROUP BY
        fantasyteamid,
        weeknum,
        gamedate
),

quiet_games AS (
    SELECT
        wg.*
    FROM week_games wg
    JOIN daily_game_counts d
        ON wg.fantasyteamid = d.fantasyteamid
        AND wg.weeknum = d.weeknum
        AND wg.gamedate = d.gamedate
    WHERE d.games_that_day <= 7
),

team_games AS (
    SELECT
        fantasyteamid,
        weeknum,
        gamedate,
        hometeamid AS teamid,
        awayteamid AS opponentid
    FROM quiet_games

    UNION ALL

    SELECT
        fantasyteamid,
        weeknum,
        gamedate,
        awayteamid,
        hometeamid
    FROM quiet_games
)

SELECT
    tg.fantasyteamid,
    tg.weeknum,
    tg.teamid,
    t.fullname AS teamname,

    COUNT(*) AS quiet_game_count,

    STRING_AGG(
        opp.fullname || ' (' || tg.gamedate || ')',
        ', '
        ORDER BY tg.gamedate
    ) AS quiet_games

FROM team_games tg

JOIN teams t
    ON tg.teamid = t.teamid

JOIN teams opp
    ON tg.opponentid = opp.teamid

GROUP BY
    tg.fantasyteamid,
    tg.weeknum,
    tg.teamid,
    t.fullname;

    -----------

SELECT *
FROM vw_fantasyteam_quiet_days
WHERE fantasyteamid = 54
AND weeknum = 9
ORDER BY quiet_game_count DESC, teamname;

------------------

CREATE VIEW v_fantasyteams_gamesbydate AS

WITH week_games AS (
    SELECT
        ftw.fantasyteamid,
        ftw.weeknum,
        g.gamedate,
        g.hometeamid,
        g.awayteamid
    FROM fantasyteamweeks ftw
    JOIN games g
        ON g.gamedate BETWEEN ftw.startdate AND ftw.enddate
)

SELECT
    wg.fantasyteamid,
    wg.weeknum,
    wg.gamedate,

    COUNT(*) AS game_count,

    STRING_AGG(
        away.fullname || ' @ ' || home.fullname,
        ', '
        ORDER BY away.fullname
    ) AS games

FROM week_games wg

JOIN teams away
    ON wg.awayteamid = away.teamid

JOIN teams home
    ON wg.hometeamid = home.teamid

GROUP BY
    wg.fantasyteamid,
    wg.weeknum,
    wg.gamedate

ORDER BY
    fantasyteamid,
    weeknum,
    gamedate;

CREATE VIEW v_fantasyteams_gamesbydate_latestweek AS

WITH current_week AS (
    SELECT
        ftw.fantasyteamid,
        CASE
            WHEN CURRENT_DATE BETWEEN ftw.startdate AND ftw.enddate
                THEN ftw.weeknum
            ELSE (
                SELECT MAX(ftw2.weeknum)
                FROM fantasyteamweeks ftw2
                WHERE ftw2.fantasyteamid = ftw.fantasyteamid
            )
        END AS weeknum
    FROM fantasyteamweeks ftw
    GROUP BY ftw.fantasyteamid, ftw.weeknum, ftw.startdate, ftw.enddate
),

base AS (
    SELECT *
    FROM v_fantasyteams_gamesbydate
)

SELECT b.*
FROM base b
JOIN current_week cw
    ON b.fantasyteamid = cw.fantasyteamid
   AND b.weeknum = cw.weeknum;

   ---

CREATE VIEW v_fantasyteams_teamsbyquietgames_latestweek AS

WITH current_week AS (
    SELECT
        ftw.fantasyteamid,
        CASE
            WHEN CURRENT_DATE BETWEEN ftw.startdate AND ftw.enddate
                THEN ftw.weeknum
            ELSE (
                SELECT MAX(ftw2.weeknum)
                FROM fantasyteamweeks ftw2
                WHERE ftw2.fantasyteamid = ftw.fantasyteamid
            )
        END AS weeknum
    FROM fantasyteamweeks ftw
    GROUP BY ftw.fantasyteamid, ftw.weeknum, ftw.startdate, ftw.enddate
),

base AS (
    SELECT *
    FROM v_fantasyteams_teamsbyquietgames
)

SELECT b.*
FROM base b
JOIN current_week cw
    ON b.fantasyteamid = cw.fantasyteamid
   AND b.weeknum = cw.weeknum;