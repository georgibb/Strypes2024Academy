import os
from flight_planner.storages.inmemory import InMemoryStorage
from flight_planner.storages.filebased import FileBasedStorage
from flight_planner.storages.sqlbased import SQLBasedStorage

def get_storage():
    """
    Determines and returns the appropriate storage mechanism based on the DATA_STORE environment variable.
    - If DATA_STORE is set to "file", returns an instance of FileBasedStorage.
    - If DATA_STORE is set to "sql", returns an instance of SQLBasedStorage.
    - If DATA_STORE is not set or is set to any other value, defaults to InMemoryStorage.
    :return: An instance of the appropriate storage class (InMemoryStorage, FileBasedStorage, or SQLBasedStorage).
    """
    store_type = os.environ.get("DATA_STORE", "inmemory").lower()

    if store_type == "file":
        from flight_planner.storages.filebased import FileBasedStorage
        return FileBasedStorage()
    elif store_type == "sql":
        from flight_planner.storages.sqlbased import SQLBasedStorage
        return SQLBasedStorage()
    else:
        return InMemoryStorage()
