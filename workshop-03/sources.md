# Sources

## Think first

Fill in each blank yourself, in plain words, before you look at the
request. Your agent leaves this section alone.

Section 2, the Census API. The request must name:

- the dataset and year: ACS 5-year survey 2024
- the fields: total population and median household income
- the places: every county in California
- who is asking: myself using my Census API key

Section 3, the USAFacts connector. You expect the request to name:

- the source: BLS
- the places: California and the United States
- the years: 2024 through 2026

## Template

Leave this template as it is. Each source note is a copy of it, added
under "Source notes".

1. Which method did the pull use?
2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?
3. Why did this method fit this data?
4. Did the rows pass through your agent on the way to the file?
5. What did you compare to check the data, and what were the two
   values?

## Source notes

### Unemployment rate, California and United States

File: `workshop-03/data/usafacts_unemployment.csv`

1. Which method did the pull use?

   The USAFacts connector, using its BLS source (`bls`).

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: U.S. Bureau of Labor Statistics. California is series
     `LASST060000000000003` (Local Area Unemployment Statistics). The
     United States is series `LNS14000000` (Labor Force Statistics from
     the Current Population Survey). Both are seasonally adjusted.
   - URL: <https://data.bls.gov/pdq/SurveyOutputServlet?series_id=LASST060000000000003&series_id=LNS14000000&years_option=specific_years&from_year=2024&to_year=2026>
   - Date accessed: 2026-12-19, as given in the connector's citation.
   - Request, sent with the connector's `call_source_tool`:

     ```json
     {
       "source_id": "bls",
       "tool_name": "getSeriesData",
       "arguments": {
         "seriesid": ["LASST060000000000003", "LNS14000000"],
         "startyear": "2024",
         "endyear": "2026",
         "catalog": true
       }
     }
     ```

   - The request returns whole years. The file keeps only December 2024
     to November 2026. A later repeat may return newer months or revised
     values.

3. Why did this method fit this data?
This method fit because I didn't know which agency had the monthly unemployment rate. The connector searched many government sources and gave me two options, BLS and FRED. I chose BLS because it's easier to defend, since BLS produces the number and FRED only republishes it.
4. Did the rows pass through your agent on the way to the file?
Yes, The rows went from BLS, through the connector, to Claude before they reached the file. That means I need to compare the file with the BLS website because I need to see if we did it right, since Claude typed the numbers in and could have made a mistake. If this were private client data, I would ask Claude to write a script and run it myself, so that Claude never sees the rows.
5. What did you compare to check the data, and what were the two
   values?
   I compared the whole California column with the BLS website, and all 24 months matched. For November 2025, my file says 5.5 and BLS says 5.5. October 2025 is blank because of the government shutdown. I would leave it blank because BLS never published a number, so anything I put there would be a guess.

### Largest public companies in the United States by revenue

File: `workshop-03/data/largest_companies.csv`

1. Which method did the pull use?

   Firecrawl, using its scrape tool (`firecrawl_scrape`).

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: Wikipedia, "List of largest companies in the United States
     by revenue", first table. The page credits the *Fortune* 500 list
     and says the figures are mostly for fiscal year 2024.
   - URL: <https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue>
   - Date: Firecrawl returned a cached copy of the page, saved at
     2026-12-19T03:29:15.881Z (UTC), not a live fetch.
   - Request, the full arguments sent to `firecrawl_scrape`:

     ```json
     {
       "url": "https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue",
       "formats": ["markdown"],
       "onlyMainContent": true,
       "objective": "Get the table of the largest US public companies by revenue from a Wikipedia page"
     }
     ```

   - The result is saved as
     `workshop-03/data/largest_companies_scrape.json`. To rebuild the
     CSV from it, run `python workshop-03/pulls/largest_companies.py`.
     A later scrape may return a newer version of the page.

3. Why did this method fit this data?

   The list was in a table on a Wikipedia page. Wikipedia has an API and downloads, but they don't give you a clean table, so for one page a scrape was a fair choice because it was quick.

4. Did the rows pass through your agent on the way to the file?

   Claude didn't retype them. Firecrawl's result was saved to a file, and a script turned it into the CSV. Claude did see some of the rows while checking it, which is fine because the data is public.

5. What did you compare to check the data, and what were the two
   values?

   I compared Costco's 2024 revenue. My file says 254,453 million and Costco's 10-K says 254,453 million. I also scanned the Revenue column against the Wikipedia page and it matched.

### Population and median household income, California counties

File: `workshop-03/data/census_counties.csv`

1. Which method did the pull use?

   The Census Data API, called from a Python script
   (`workshop-03/pulls/census_counties.py`).

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: U.S. Census Bureau, American Community Survey (ACS) 5-year
     estimates, 2024 dataset. The fields are `B01003_001E` (total
     population) and `B19013_001E` (median household income in the past
     12 months, in 2024 inflation-adjusted dollars).
   - URL: <https://api.census.gov/data/2024/acs/acs5>
   - Date pulled: 2026-12-20
   - Request, with the key replaced by KEY:

     ```
     https://api.census.gov/data/2024/acs/acs5?get=NAME,B01003_001E,B19013_001E&for=county:*&in=state:06&key=KEY
     ```

   - To repeat it, put `CENSUS_API_KEY` in `.env`, install
     `workshop-03/requirements.txt` in `.venv`, and run
     `.venv/Scripts/python workshop-03/pulls/census_counties.py`. The
     script uses the newest ACS 5-year dataset, so a later run may
     return a newer year. The request above always asks for 2024.
   - Key check, 2026-12-20: `workshop-03/pulls/check_key.py` searched for the exact Census key in all 38 files Git would commit and in the full local Git history (20 commits), and found it in none of them.

3. Why did this method fit this data?

   I already knew the Census Bureau had this data, and it offers an API. Using a script is better than copying and pasting because I can rerun it every year to get the newest data.

4. Did the rows pass through your agent on the way to the file?

   Not on the way to the file. The script saved the rows straight from the Census to the CSV, so Claude didn't type them. Claude did look at the file afterward to check it, which would not be OK with private client data.

5. What did you compare to check the data, and what were the two
   values?

   I compared the median household income for Los Angeles County. My file says 90,112 and the Census website says 90,112. The file also has 58 rows, one for each California county.

## A source I checked

Company and question: the Los Angeles Lakers. Which players give the most value for their salary?

Data I wanted: NBA player stats and salaries.

Source: "NBA Player Stats and Salaries 2010-2025" by Ratin21 on Kaggle, (https://www.kaggle.com/datasets/ratin21/nba-player-stats-and-salaries-2010-2025). It was scraped from HoopsHype and Basketball-Reference.

Form: one CSV file to download, covering the 2009-10 to 2024-25 seasons.

My decision: I would use the Kaggle file because it's one CSV and I don't have to scrape. I also looked at Basketball-Reference and ESPN, but both only have web tables and their terms limit scraping. The Kaggle file is missing the last two seasons, so players values may be different now.

## Which method first

For the Lakers, I would need player stats and salaries to see which players give the most value for their salary. I'd download the CSV file off Kaggle first because it's one file and I don't have to scrape. The Kaggle data comes from HoopsHype and Basketball-Reference. To check it, I would compare the salary and points of 5 players with what's on ESPN, and if one didn't match, I'd check more. It's missing the last two seasons, so players could have gotten better or worse, been injured, or be out of the league. Instead of just telling the Lakers the data is old, I would look up the current salaries and stats on ESPN, because there is a way to find the new data. I'd keep medical records and trade talks from Claude. If those leaked, another team could use them as leverage against the Lakers, and it could affect a signing or trade.