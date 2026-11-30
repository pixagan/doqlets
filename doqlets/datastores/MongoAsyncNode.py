# Copyright 2025 Pixagan Technologies
#
# This file originally sourced from Laeyerz Nodes which is 
# licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
MongoNode module for MongoDB database operations
in the Laeyerz framework.
"""

from datetime import datetime

from bson import ObjectId
from pymongo import AsyncMongoClient

from laeyerz.flow.Node import Node


class MongoAsyncNode(Node):
    """Async MongoDB node using PyMongo."""

    def __init__(self, node_name, config=None):
        if config is None:
            config = {}
        super().__init__(node_name, config)
        self.client = AsyncMongoClient(config.get("MONGO_URI"))
        self.db = self.client[config.get("MONGO_DB")]

    def create_collection(self, collection_name):
        """Return a handle; collection creation is implicit."""
        return self.db[collection_name]

    def get_collection(self, collection_name):
        return self.db[collection_name]

    async def count_documents(self, collection_name, params=None):
        if params is None:
            params = {}
        return await self.db[collection_name].count_documents(params)

    async def create_document(self, collection_name, data):
        now = datetime.now()
        data["created_at"] = now
        data["updated_at"] = now
        return await self.db[collection_name].insert_one(data)

    async def create_many(self, collection_name, data_list):
        now = datetime.now()
        for document in data_list:
            document.setdefault("created_at", now)
            document.setdefault("updated_at", now)
        return await self.db[collection_name].insert_many(data_list)

    async def load_all_documents(self, collection_name):
        cursor = self.db[collection_name].find().sort("created_at", -1)
        return await cursor.to_list(length=None)

    async def load_documents(self, collection_name, query):
        cursor = self.db[collection_name].find(query).sort("created_at", -1)
        return await cursor.to_list(length=None)

    async def load_document_id(self, collection_name, id_):
        document_id = ObjectId(id_) if isinstance(id_, str) else id_
        return await self.db[collection_name].find_one({"_id": document_id})

    async def check_document_exists(self, collection_name, query):
        doc = await self.db[collection_name].find_one(query)
        return doc is not None

    async def load_document(self, collection_name, query):
        return await self.db[collection_name].find_one(query)

    async def update_document_id(self, collection_name, document_id, new_values):
        new_values["updated_at"] = datetime.now()
        query = {"_id": ObjectId(document_id)}
        return await self.db[collection_name].update_one(query, {"$set": new_values})

    async def update_document(self, collection_name, query, new_values):
        return await self.db[collection_name].update_one(query, {"$set": new_values})

    async def delete_document_id(self, collection_name, document_id):
        return await self.db[collection_name].delete_one({"_id": ObjectId(document_id)})

    async def delete(self, collection_name, query):
        return await self.db[collection_name].delete_many(query)

    async def close(self):
        await self.client.close()
