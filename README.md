# Letterboxd movies enriched with TMDB data and posters

## Description

A small dataset of **324 film posters**, one poster per film in (`data/`) one row per film in (`data/data.csv`). Each row combines my own Letterboxd rating with metadata from The Movie Database (TMDB, https://www.themoviedb.org/).

**Motivation.** I made this dataset to get more insights into my movies I watched. It can help answer questions such as: Do I rate films higher or lower than other (TMDB) users? Which genres, languages or decades do I watch the most?

## Dataset structure

```
diary.csv               # a (my) diary exported from Letterboxd
check_dataset.ipynb     # a quick inspection of the dataset with pandas
tmdb_metadata.py        # script created with Claude to collect the TMDB metadata
requirements.txt        # the required libraries
data/tmdb_data.csv      # the TMDB metadata retrieved by the script for the movies from the diary
data/data.csv           # the dataset (one row per film)
data/poster_n           # the movie poster for each film (n = index)
```

### Data fields

| Column              | Meaning                    | Type    | Format / allowed values     | Missing values | Source     | 
| ------------------- | -------------------------- | ------- | --------------------------- | -------------- | ---------- | 
| `TMDB ID`           | Unique ID (TMDB film ID)   | integer | unique                      | never missing  | TMDB       | 
| `Title`             | Film title                 | string  | English title               | empty          | Letterboxd | 
| `Year`              | Release year               | integer | YYYY                        | empty          | Letterboxd | 
| `Director`          | Director(s)                | string  | names separated by `; `     | empty          | TMDB       | 
| `Genre`             | Genre(s)                   | string  | names separated by `; `     | empty          | TMDB       | 
| `Language`          | Original language          | string  | ISO 639-1 (e.g. `en`, `fr`) | `xx`           | TMDB       | 
| `TMDB rating`       | Average TMDB user rating   | float   | 0–10                        | empty          | TMDB       | 
| `My rating`         | My rating, doubled         | float   | 2–10 from 1-5               | empty          | Letterboxd | 
| `Rating difference` | My rating - TMDB rating    | float   | 0–10                        | empty          | Own        | 
| `File`              | Filepath to the poster     | string  | text                        | never missing  | Own        | 
| `Poster source`     | TMDB page of the film      | string  | URL                         | never missing  | TMDB       | 

## Dataset creation

**Selection.** The dataset represents my personal taste only, not that of a general audience. Films I have not logged or not rated are missing. I started logging movies on Letterboxd in December 2022.

**Collection.** I exported my diary from Letterboxd on December 8 2026 and looked up each film in the TMDB API on the same day using `tmdb_metadata.py` (no scraping). The script was created with the assistence of Claude (Sonnet 5.5).

**Cleaning.**
- Films logged more than once appear once, with my most recent rating.
- Letterboxd ratings (0.5–5) were doubled to a 1–10 scale.
- TMDB's code `cn` (Cantonese) was changed to `zh`, since ISO 639-1 groups all Chinese languages under the 'Chinese' macrolanguage. `zh` here therefore includes Cantonese-language films.

## Uses and limitations

Suitable for small-scale exploration of rating differences and for personal use. Not suitable for conclusions about film quality or audience taste in general: the sample is small and reflects one person's choices. TMDB ratings come from its own user base, with a different rating culture from mine (however, my median rating difference was very close to zero).

## Ethical and legal aspects

- **Source terms:** TMDB data is available through its API for non-commercial use with attribution (https://www.themoviedb.org/api-terms-of-use). 
- **Posters** are copyrighted artwork and not the property of me or TMDB.
- **Personal data:** the ratings are my own. The data contains the names of directors, who are public figures. The TMDB metadata also includes actors and other figures related to the movies.

This product uses the TMDB API but is not endorsed or certified by TMDB.

## Licence and citation

Everything but the TMDB metadata and movieposters can be reused under CC0 licence.

```
Jelle van der Meer (2026). Letterboxd movies enriched with TMDB data and posters. GitHub. https://github.com/Jelle-DH26/daml-database
```
