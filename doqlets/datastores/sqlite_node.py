from laeyerz.flow.Node import Node
import sqlite3



class SqliteNode(Node):

    def __init__(self, name, config={}):
        super().__init__(name, config)

        self.root_path = config['root_path']
        self.db_name = config['db_name']

         # Connect to an SQLite database (or create it if it doesn't exist)
        self.conn = sqlite3.connect(self.root_path + self.db_name)

        # Create a cursor object using the cursor() method
        self.cursor = self.conn.cursor()



    def create_tables(self):
        print("Creating Tables")

        #projects
        #documents
        #cards
        #blocks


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
    

