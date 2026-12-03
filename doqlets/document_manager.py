# Copyright (c) 2026 Pixagan Technologies Private Limited.
#
# Licensed under the Apache License, Version 2.0 (the "License");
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
# Created: Anil Variyar

from laeyerz.flow.Node import Node

#from laeyerz.utils.KeyManager import KeyManager
from doqlets.datastores.mongo_node import MongoNode


class DocumentManager(Node):

    def __init__(self, name='DocManager', config={}):
        super().__init__(name, config)
        #print("Document Manager")
        #self.km = km["FileStore"]

        self.db = MongoNode("DoqletsDB", config={"MONGO_URI": config["MONGO_URI"], "MONGO_DB": config["MONGO_DB"]})
        self.file_store_path = config["FILE_STORE"]



    def add_document(self, project_id, doc_id, data, title, storage_mode="file", metadata={}):
        #print("Add Document")


        if(storage_mode == "db"):

            #created_document = self.store_db(project_id, data, title)

            doc = {
                "title": title,
                "data": data,
                "document_id": str(doc_id),
            }

            created_document = self.db.create_document("document_data", doc)

            return created_document


        elif(storage_mode == "file"):

            #self.store_file(project_id, data, title)

            document_name = title.strip().replace(" ", "_")
            file_path = os.path.join(self.file_store_path, document_name + ".txt")

            with open(file_path, "w") as f:
                json.dump(data, f)

            created_document = {

            }

            return created_document




    def load_document(self, project_id, document_id, storage_mode="db"):


        if(storage_mode == "db"):

            #self.retrieve_db(doc["doc_id"])

            #print("document_id ", project_id, document_id, storage_mode)

            document = self.db.load_document("document_data", {"document_id": document_id})
            
            #print("document ", document)

            return document


        elif(storage_mode == "file"):

            self.retrieve_file(doc["file_path"])
            

    

    def delete_document(self, project_id, document_id, storage_mode="db"):


        if(storage_mode == "db"):

            document = self.db.load_document("document_data", {"document_id": document_id})
            self.db.delete_document_id("document_data", str(document["_id"]))
            
        elif(storage_mode == "file"):
            pass


        self.db.delete_document_id("documents", doc_id)






    def store_file(self, project_id, data, title):

        document_name = title.strip().replace(" ", "_")
        file_path = os.path.join(self.file_store_path, document_name + ".txt")

        with open(file_path, "w") as f:
            json.dump(data, f)

        return file_path


    def store_db(self, project_id, data, title):

        doc = {
            "title": title,
            "data": data,
        }

        created_document = self.db.create_document("document_data", doc)

        return created_document




    def retrieve_file(self, file_path):

        document_name = title.strip().replace(" ", "_")
        file_path = os.path.join(self.file_store_path, document_name + ".txt")
        
        with open(file_path, "r") as f:
            data = json.load(f)
        return data


    def retrieve_db(self, doc_id):
        document = self.db.load_document_id("document_data", doc_id)
        return document["data"]