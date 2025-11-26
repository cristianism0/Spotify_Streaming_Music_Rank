# Spotify Extended Streaming Data - Music Rank

This script can be cloned and used for parser over Spotify Extended Streaming Data. 
You can get your data directly from Spotify.

The script will parser through `JSON` files and get only the data necessary to make our rank.
- Song Name
- Artist Name
- Album Name
- Time played

### Requisites:
- Pandas -> For create the DF and export the .csv file.
```bash
pip install pandas
```
- Directory with *Spotify Extended Streaming Data* with `JSON` files.
- Python

### How to use
1. Clone the repository:
```bash
git clone https://github.com/cristianism0/Spotify_Streaming_Music_Rank.git
```
2. Open the `main.py` file and set: 
- Your PATH to JSON FILES. **MUST EXIST ALREADY**.
- Your PATH to create the CSV FILES.

3. Use the script
```bash
python main.py
```

