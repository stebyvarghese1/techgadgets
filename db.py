import os
from pymongo import MongoClient

_client = None

def get_db(app):
    global _client
    if _client is None:
        uri = app.config.get('MONGO_URI', os.environ.get('MONGO_URI', 'mongodb://localhost:27017'))
        _client = MongoClient(uri)
    name = app.config.get('MONGO_DB', os.environ.get('MONGO_DB', 'tech_gadgets'))
    return _client[name]
