from langchain_community.utilities import SQLDatabase
from langchain.tools import tool


db = SQLDatabase.from_uri('sqlite:///playlist.db')


@tool
def query_playlist(query: str) -> str:
    """ Query the database for playlist information """
    try:
        return db.run(query)
    except Exception as err:
        return f'Error query database: {err}'