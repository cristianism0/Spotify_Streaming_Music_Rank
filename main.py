import pandas as pd
from pathlib import Path
import json

# Where the JSON files are.
DATA_PATH = Path('path/to/your/jasonfiles')

# Where the .csv will be. IF NOT EXISTS WILL BE CREATED
CSV_PATH = Path('csv_files')

def json_path(data_path: Path = DATA_PATH):
    """Iterate over the dir with JSON files and get the Path"""
    json_files = [j for j in data_path.glob('*.json')]
    return json_files

def parameters_collect(json_open) -> dict:
    """
    Get the parameters required:
    'ms_played',
    'master_metadata_track_name',
    'master_metadata_album_artist_name',
    'master_metadata_album_album_name'  
    """
    parameters = []

    for subdict in json_open:
        chunks = {
            "master_metadata_album_artist_name" : subdict.get("master_metadata_album_artist_name"),
            'ms_played' : subdict.get('ms_played'),
            'master_metadata_track_name': subdict.get('master_metadata_track_name'),
            "master_metadata_album_album_name" : subdict.get("master_metadata_album_album_name"),
        }

        parameters.append(chunks)

    return parameters

def json_reader(json_file):
    """Iterate over the json, load the content and collect parameters."""
    with json_file.open() as jf:
        opened_json = json.load(jf)

        # Call the parameters directily
        return parameters_collect(opened_json)

def table_construct(parameters) -> pd.DataFrame:
    """Parser over parameters and create a DataFrame"""
    # pandas can create a DF directly for a list of dict, and we have it.

    table = pd.DataFrame(parameters, columns=['master_metadata_album_artist_name',
                                             'ms_played',
                                             'master_metadata_track_name',
                                             'master_metadata_album_album_name'
                                             ])

    # could've return pd.DataFrame directly.
    return table

def prettify_df(dataframe) -> pd.DataFrame:
    """Use Pandas functions to make a DF pretty."""
    
    # Clean
    # We will clean because artists and album are null for ep's in Spotify
    non_null_df = dataframe.dropna().copy()

    # transform ms in seconds -> divide by 1000.
    # set to float for make a division
    
    non_null_df['ms_played'] = non_null_df['ms_played'].astype('float64')

    non_null_df.loc[:, 'ms_played'] = non_null_df['ms_played'] / 1000.0 # -> return in seconds

    # Rename each value for better visualization and manipulation
    df_renamed = non_null_df.rename(columns={
        'master_metadata_album_artist_name': 'Artist',
        'master_metadata_track_name': 'Song',
        'ms_played': 'Time',
        'master_metadata_album_album_name': 'Album'
    })

    grouping_columns = ['Artist', 'Song', 'Album']

    # Get the total play times
    total_plays = df_renamed.groupby(grouping_columns).size()

    # Create a new colum with the total_plays according to the index
    df_renamed['Play_Count'] = df_renamed.set_index(grouping_columns).index.map(total_plays)

    # Get the total time a music was played
    total_time_df = df_renamed.groupby(['Artist', 'Song','Play_Count', 'Album'])['Time'].sum().reset_index()

    reorganize_colums = ['Artist', 'Song', 'Time','Play_Count', 'Album']

    reorganized_df = total_time_df[reorganize_colums]

    # sort by time
    pretty_df = reorganized_df.sort_values(by=['Time'], ascending=False)

    # Get a formatted timestamp 
    pretty_df['Time'] = pd.to_timedelta(pretty_df['Time'], unit='s')

    return pretty_df

def csv_creator(df: pd.DataFrame, name: str, csv_path: Path = CSV_PATH):
    """Create de CSV"""
    csv_path.mkdir(parents=True, exist_ok=True)
    file_name = name + '.csv'

    return df.to_csv(csv_path / Path(file_name), index=False)

def main():
    """Coordenation of the Script"""
    # Creta a empty DF to collect the others on the iteration
    main_dataframe = pd.DataFrame()

    files = json_path()

    # If there's only 1 JSON, its came with Path value, a non iterable
    # This conditional filter's it.
    if len(files) > 1:
        for json_file in files:
            parameter = json_reader(json_file)
            df = table_construct(parameter)
            main_dataframe = pd.concat([main_dataframe,df])
    else:
        parameter = json_reader(json_file)
        df = table_construct(parameter)
        main_dataframe.concat(df)

    # Aplly all the formats and stamps to the main.
    pretty_main = prettify_df(main_dataframe)

    # Create a .csv file with the pretty)main dataframe.
    csv_creator(pretty_main, 'rank_formatted')

# Call main.
if __name__ == '__main__':
    main()