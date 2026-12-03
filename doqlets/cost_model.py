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

from doqlets.datastores.mongo_node import MongoNode

from laeyerz.utils.KeyManager import KeyManager


class UsageModel:

    def __init__(self):
        #print("Usage Model")

        self.km            = KeyManager()

        self.db = MongoNode("DoqletsDB", config={"MONGO_URI": self.km["MONGO_URI"], "MONGO_DB": self.km["MONGO_DB"]})
        
        self.cost_table = {}



    def update_usage(self, project_id, tag, model, tokens_in, tokens_out, metadata={}):
      
        cost_model = self.db.load_document("cost", {"project_id": project_id})

        if cost_model is not None:

            if(model in cost_model["usage"].keys()):
                cost_model["usage"][model]["input_tokens"] += tokens_in
                cost_model["usage"][model]["output_tokens"] += tokens_out
            else:
                cost_model["usage"][model] = {
                    "input_tokens": tokens_in,
                    "output_tokens": tokens_out,
                }

            self.db.update_document_id("cost", str(cost_model["_id"]), cost_model)

        else:
            print("Cost model not found for project ", project_id)

        

    def get_costs(self, project_id):
        #print("Load Cost Estimate")

        cost_model = self.db.load_documents("cost", {"project_id": project_id})

        cost_model["_id"] = str(cost_model["_id"])

        return cost_model
        

