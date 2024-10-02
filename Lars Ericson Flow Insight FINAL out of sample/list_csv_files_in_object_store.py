# region imports
from AlgorithmImports import *
# endregion

def list_csv_files_in_object_store(qb, folder: str) -> None:
    # Access the ObjectStore
    object_store = qb.object_store

    # Get all keys (file paths) in the ObjectStore
    all_keys = list(object_store.keys)

    # Filter keys to get files in the specified folder
    folder_files = [key for key in all_keys if key.startswith(folder) and key.endswith('.csv')]

    return folder_files
