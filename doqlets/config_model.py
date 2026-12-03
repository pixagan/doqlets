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

class ConfigModel:

    def __init__(self):
        #print("Config Model")

        self.config = {
            "block_llm":"gpt-6.1-terra", #"gpt-5.1",
            "workflow_llm":"gpt-6.1-terra", #"gpt-5.1",
            "card_matching_llm":"gpt-6.1-sol", #"gpt-6.1-terra", #"gpt-5.5",
            "agent_llm":"gpt-5.1" #"gpt-6.1-terra" #"gpt-5.1"
        }

        self.vendors = ["OPENAI"]

    def load_config(self):

        return self.config


    def update_config(self):
        print("Update Config")