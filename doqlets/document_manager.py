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
        print("Document Manager")
        #self.km = km["FileStore"]

        self.db = MongoNode("DoqletsDB", config={"MONGO_URI": config["MONGO_URI"], "MONGO_DB": config["MONGO_DB"]})
        self.file_store_path = config["FILE_STORE"]



    def add_document(self, project_id, title, data, storage_mode="file", keep_document=True):
        print("Add Document")

        if(storage_mode == "db"):

            doc = {
                "title": title,
                "data": data,
            }

            created_document = self.db.create_document("document_data", doc)

            new_document = {
            "project_id":project_id,
            "title": storage_mode,
            "source": source_mode,   #db, file, cloud, web.
            "doc_id": str(created_document.inserted_id),
            "keep_document": keep_document,
            "metadata":{
                "db_id": str(created_document.inserted_id),
                }
            }


        created_doc = self.db.create_document("documents", new_document)

        doc_id = str(created_doc.inserted_id)


        elif(storage_mode == "file"):

            document_name = title.strip().replace(" ", "_")
            file_path = os.path.join(self.file_store_path, document_name + ".txt")

            with open(file_path, "w") as f:
                json.dump(data, f)

            new_document = {
                "project_id":project_id,
                "title": storage_mode,
                "source": source_mode,   #db, file, cloud, web.
                "doc_id": str(created_document.inserted_id),
                "keep_document": keep_document,
                "metadata":{
                    "filename": document_name + ".txt",
                    "file_path": file_path,
                    }
            }


            created_doc = self.db.create_document("documents", new_document)

            doc_id = str(created_doc.inserted_id)





    def load_document(self, doc_id):

        doc      = self.db.load_document_id("documents", doc_id)

        print("doc ", doc)

        if(doc["source"] == "db"):

            document = self.db.load_document_id("document_data", doc["doc_id"])
            
            print("document ", document)

        elif(doc["source"] == "file"):
            pass

    


    def delete_document(self, doc_id):

        doc      = self.db.load_document_id("documents", doc_id)

        if(doc["source"] == "db"):
            self.db.delete_document_id("document_data", doc["doc_id"])
            
        elif(doc["source"] == "file"):
            pass


        self.db.delete_document_id("documents", doc_id)

