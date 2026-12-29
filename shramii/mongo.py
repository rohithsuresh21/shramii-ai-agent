from pymongo import MongoClient


class MongoAudit:
    def __init__(self, uri, database):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.collection = self.client[database]["call_audit"]
        self.collection.create_index("event_id", unique=True)
        self.collection.create_index("outcome.human_handoff")

    def write(self, document):
        self.collection.update_one(
            {"event_id": document["event_id"]}, {"$setOnInsert": document}, upsert=True
        )

    def escalations(self):
        return list(self.collection.find({"outcome.human_handoff": True}, {"_id": 0}))
