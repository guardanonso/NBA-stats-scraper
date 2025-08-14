import requests
import pandas as pd
from bs4 import BeautifulSoup
import time
import os 
import argparse

def csv_creation(start, finish):
    # Create directory where to store .csv we are gonna create later
    output_dir = "seasons_stats"
    os.makedirs(output_dir, exist_ok=True)

    for n in range(start, finish + 1):
        print(f"Scraping data from season: {n}")
        MAIN_URL = f"https://www.basketball-reference.com/leagues/NBA_{n}_per_game.html"

        try:
            response = requests.get(MAIN_URL, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"  -> ERROR: It was note possible to load the page for the year: {n}. Details: {e}")
            # If the request fails, go parse next season
            continue  

        soup = BeautifulSoup(response.text, "html.parser")
        
        # HTML SCRAPING
        try:
            # extracting columns
            stats_name = soup.find("thead").find_all("th")
            headers = [stat.get("aria-label") for stat in stats_name]

            # remove first element
            if headers:
                headers.pop(0)

            # extracting rows
            rows = soup.find("tbody").find_all("tr")
            lst_of_totals = []

            for row in rows:
                if 'thead' in row.get('class', []):
                    continue
                stats = [stat.text for stat in row.find_all("td")]
                if stats: # Add only is the list is not empty
                    lst_of_totals.append(stats)
        
        except AttributeError:
            print(f"  -> ERROR: Misfit with webpage structure for the year {n}. Skipping this season.")
            continue
            
        # Controlling if we got the data
        if not lst_of_totals:
            print(f"  -> No data was found for the season: {n}. could be that there's no data stored for that season")
            continue

        # make DataFrame
        df = pd.DataFrame(lst_of_totals, columns=headers)
        # removing empty rows from the df just in case
        df.dropna(how='all', inplace=True)
        
        # FOR SAVING FILE  
        try:
            # using os.path.join to make a new valid path to store file
            file_path = os.path.join(output_dir, f"NBAstats_season_{n}.csv")
            df.to_csv(file_path, index=False)
            print(f"  -> File saved successfully {file_path}")
        except (IOError, OSError) as e:
            print(f"  -> ERROR: Impossible to save file for the year {n}. Details: {e}")
            continue

        # a lil pause so they dont ban y'all IP addresses
        time.sleep(5)

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Scrape NBA player per-game stats for a given range of seasons from Basketball-Reference.com."
    )

    parser.add_argument(
        "start_year", 
        type=int, 
        help="The first season to scrape (e.g., 1991 for the 1990-91 season)."
    )
    parser.add_argument(
        "end_year", 
        type=int, 
        help="The last season to scrape (e.g., 2023 for the 2022-23 season)."
    )

    args = parser.parse_args()

    if args.start_year > args.end_year:
        print("Error: The start year cannot be greater than the end year.")
    else:
        csv_creation(args.start_year, args.end_year)