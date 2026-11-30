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

from laeyerz.utils.KeyManager import KeyManager

from doqlets.datastores.mongo_node import MongoNode

class CardManager:

    def __init__(self, config={}):
        self.db = MongoNode("DoqletsDB", config={"MONGO_URI": self.km["MONGO_URI"], "MONGO_DB": self.km["MONGO_DB"]})

        self.storage_mode = config.get("storage_mode", "db")


    def add_document(self, project_id, title, cards):

        filename = title.strip().replace(" ", "_")
        with open(f"cards_{filename}.json", "w") as f:
            json.dump(cards, f)



    def find_cards(self, project_id, filename, card_ids):
        print("Finding cards ", project_id, filename, card_ids)



    def load_cards(self, project_id, doc_id):
        if(self.storage_mode == "db"):
            cards = self.db.load_documents("cards", {"project_id": project_id})
        elif(self.storage_mode == "file"):
            with open(f"cards_{doc_id}.json", "r") as f:
                cards = json.load(f)
        return cards