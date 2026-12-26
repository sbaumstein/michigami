import csv
import sqlite3
from bs4 import BeautifulSoup
import requests
import re
from datetime import datetime

def scrape_historical():
    """ Scrapes all historical football data """

    res = requests.get('http://www.jhowell.net/cf/scores/Michigan.htm')
    soup = BeautifulSoup(res.content, 'html.parser') 
    years = soup.find_all('table')
    year_data = {}

    #  hardcoded data

    games2024 = {}

    game = {
        'opponent_name': "Fresno State",
        'conference_game': False,
        'date': '8/31/2024',
        'michigan_score': '30',
        'opponent_score': '10',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Texas",
        'conference_game': False,
        'date': '9/7/2024',
        'michigan_score': '12',
        'opponent_score': '31',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Arkansas State",
        'conference_game': False,
        'date': '9/14/2024',
        'michigan_score': '28',
        'opponent_score': '18',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Southern California",
        'conference_game': True,
        'date': '9/21/2024',
        'michigan_score': '27',
        'opponent_score': '24',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Minnesota",
        'conference_game': True,
        'date': '9/28/2024',
        'michigan_score': '27',
        'opponent_score': '24',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Washington",
        'conference_game': True,
        'date': '10/5/2024',
        'michigan_score': '17',
        'opponent_score': '27',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Illinois",
        'conference_game': True,
        'date': '10/19/2024',
        'michigan_score': '7',
        'opponent_score': '21',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Michigan State",
        'conference_game': True,
        'date': '10/26/2024',
        'michigan_score': '24',
        'opponent_score': '27',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Oregon",
        'conference_game': True,
        'date': '11/2/2024',
        'michigan_score': '38',
        'opponent_score': '17',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Indiana",
        'conference_game': True,
        'date': '11/9/2024',
        'michigan_score': '15',
        'opponent_score': '20',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Northwestern",
        'conference_game': True,
        'date': '11/23/2024',
        'michigan_score': '50',
        'opponent_score': '6',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Ohio State",
        'conference_game': True,
        'date': '11/30/2024',
        'michigan_score': '13',
        'opponent_score': '10',
        'event_type': 'Regular Season Game'
    }
    games2024[game['opponent_name']] = game

    game = {
        'opponent_name': "Alabama",
        'conference_game': False,
        'date': '12/31/2024',
        'michigan_score': '19',
        'opponent_score': '13',
        'event_type': 'ReliaQuest Bowl'
    }
    games2024[game['opponent_name']] = game

    year_data['2024'] = games2024

    games2025 = {}
    game = {
        'opponent_name': "New Mexico",
        'conference_game': False,
        'date': '8/30/2025',
        'michigan_score': '34',
        'opponent_score': '17',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game
    game = {
        'opponent_name': "Oklahoma",
        'conference_game': False,
        'date': '9/6/2025',
        'michigan_score': '13',
        'opponent_score': '24',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game
    game = {
        'opponent_name': "Central MI",
        'conference_game': False,
        'date': '9/13/2025',
        'michigan_score': '63',
        'opponent_score': '3',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Nebraska",
        'conference_game': True,
        'date': '9/20/2025',
        'michigan_score': '30',
        'opponent_score': '27',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Wisconsin",
        'conference_game': True,
        'date': '10/04/2025',
        'michigan_score': '24',
        'opponent_score': '10',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Southern California",
        'conference_game': True,
        'date': '10/11/2025',
        'michigan_score': '13',
        'opponent_score': '31',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Washington",
        'conference_game': True,
        'date': '10/18/2025',
        'michigan_score': '24',
        'opponent_score': '7',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Michigan State",
        'conference_game': True,
        'date': '10/25/2025',
        'michigan_score': '31',
        'opponent_score': '20',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Purdue",
        'conference_game': True,
        'date': '11/1/2025',
        'michigan_score': '21',
        'opponent_score': '16',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Northwestern",
        'conference_game': True,
        'date': '11/15/2025',
        'michigan_score': '24',
        'opponent_score': '22',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Maryland",
        'conference_game': True,
        'date': '11/22/2025',
        'michigan_score': '45',
        'opponent_score': '20',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Ohio State",
        'conference_game': True,
        'date': '11/29/2025',
        'michigan_score': '9',
        'opponent_score': '27',
        'event_type': 'Regular Season Game'
    }
    games2025[game['opponent_name']] = game

    game = {
        'opponent_name': "Texas",
        'conference_game': True,
        'date': '12/31/2025',
        'michigan_score': '27',
        'opponent_score': '41',
        'event_type': 'Citrus Bowl'
    }
    games2025[game['opponent_name']] = game

    year_data['2025'] = games2025

    # scraping all historical data from 1892-2013
    for year in years[1:-2]:
        season = year.find('a').text[:4]
        game_data = {}
        games = year.find_all('tr')
        for game in games[1:-1]:
            game_stats = {}
            values = game.find_all('td')
            opponent_name = None
            for value in values:
                if value.find('a') != None:
                    opponent_name = value.find('a').text
                    game_stats['opponent_name'] = opponent_name
                    game_stats['conference_game'] = False
                    if game_stats['opponent_name'].startswith('*'):
                        game_stats['conference_game'] = True
                        opponent_name = game_stats['opponent_name'][1:]
            if opponent_name == None:
                game_stats['opponent_name'] = values[2].text
                opponent_name = values[2].text
            cleaned_name = re.sub(r'\s?\(.*\)$', '', opponent_name)
            game_stats['opponent_name'] = cleaned_name
            opponent_name = cleaned_name

            game_stats['date'] = values[0].text
            # January bowl games belong to the season that started the year before
            year_played = int(season) + 1 if game_stats['date'].startswith(('1/', '01/')) else int(season)
            game_stats['date'] = game_stats['date'] + f"/{year_played}"
            game_stats['michigan_score'] = values[4].text
            game_stats['opponent_score'] = values[5].text
            game_stats['event_type'] = 'Regular Season Game'
            if len(values) > 7:
                game_stats['event_type'] = values[7].text

            # keep both games when Michigan played a team twice in a season
            game_data[(game_stats['date'], opponent_name)] = game_stats

        year_data[season] = game_data

        
    return year_data

def early_games():
    """Games from 1879-1891, which the scraped page does not cover."""
    games = {}
    with open('Loaders/michigan_football_early.csv', encoding='utf-8') as file:
        for row in csv.DictReader(file):
            games[(row['Date'], row['Opponent Name'])] = {
                'opponent_name': row['Opponent Name'],
                'conference_game': False,
                'date': row['Date'],
                'michigan_score': row['Michigan Score'],
                'opponent_score': row['Opponent Score'],
                'event_type': 'Regular Season Game',
            }
    return games

def load_db(db_file, year_data):
    """Loads the scraped year_data into the football table in the SQLite database."""

    connection = sqlite3.connect(db_file)
    cursor = connection.cursor()

    # Insert each game's data into the database
    for season, games in year_data.items():
        print(season)
        for game_stats in games.values():
            game_date = datetime.strptime(game_stats['date'], "%m/%d/%Y").date()
            try:
                cursor.execute("""
                INSERT INTO football (MichiganScore, OpponentScore, OpponentName, EventType, ConferenceGame, GameDate)
                VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    int(game_stats['michigan_score']),
                    int(game_stats['opponent_score']),
                    game_stats['opponent_name'],
                    game_stats['event_type'],
                    "Yes" if game_stats.get('conference_game') else "No",
                    game_date
                ))
            except sqlite3.IntegrityError:
                continue

    connection.commit()
    connection.close()
    print(f"Data successfully loaded.")

def main():
    """ Main Function """

    db_file = "michigami.db"
    print("Scraping Michigan football data...")
    year_data = scrape_historical()
    year_data['1879-1891'] = early_games()
    load_db(db_file, year_data)
    print("All data loaded successfully.")
    
    #print(year_data['2024'])

if __name__ == "__main__":
    main()