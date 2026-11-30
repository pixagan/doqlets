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


from laeyerz.utils.KeyManager import KeyManager

from doqlets.datastores.mongo_node import MongoNode

#The context relevant to a project that can be references by a block
class ContextModel:

    def __init__(self, context):
        self.km = km["FileStore"]
        self.db = MongoNode("DoqletsDB", config={"MONGO_URI": self.km["MONGO_URI"], "MONGO_DB": self.km["MONGO_DB"]})


    def add_context(self, project_id, context):
        self.db.add_document(project_id, context)

    def get_context(self):
        return self.context

    def set_context(self, context):
        self.context = context