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

from doqlets.llms.openai_node import OpenAINode
from doqlets.cost_model import UsageModel


class LLMModel(Node):

    def __init__(self, node_name='LLMModel', vendors=["OPENAI"], api_keys={}):
        super().__init__(node_name=node_name, description='LLM Nodes Wrapper')
        print("LLM Model")

        self.keys = api_keys
        self.models = {}
        self.model_vendor_map = {
            "gpt-5.1":"OPENAI",
            "gpt-5-mini":"OPENAI",
            "gpt-5.5":"OPENAI"
        }
        self.usage_model = UsageModel()

        self.setup(vendors, api_keys)


    def setup(self, vendors=["OPENAI"], api_keys={}):
        print("Setup")

        for vendor in vendors:

            if(vendor == "OPENAI"):
                llm_config={
                    "api_key":self.keys['OPENAI_API_KEY'], 
                }
                self.models["OPENAI"] = OpenAINode("OpenAILLM", config=llm_config)


    def determine_vendor(self, model):

        vendor = self.model_vendor_map[model]

        return vendor


    def check_model_allowed(self, model):
        print("Check Model Allowed")



    def call_llm(self, model, messages, tools=[], metadata={}):
        print("Calling LLM : ", model, messages, metadata)

        vendor = self.determine_vendor(model)

        response = self.models[vendor].call_llm(messages, tools, model)

        tokens = response["tokens"]

        self.usage_model.update_usage(metadata['project_id'],model, tokens["prompt_tokens"], tokens["completion_tokens"])

        return response





        



        