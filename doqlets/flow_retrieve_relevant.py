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

from laeyerz.flow.Flow import Flow
from laeyerz.flow.Node import Node
from laeyerz.utils.KeyManager import KeyManager

from doqlets.llms.openai_node import OpenAINode as LLM
from doqlets.datastores.mongo_node import MongoNode as Mongo
from doqlets.datastores.mongoasync_node import MongoAsyncNode as MongoAsync
from doqlets.config_model import ConfigModel
from doqlets.cost_model import UsageModel

import simplejson as json

from bson.objectid import ObjectId

km = KeyManager()

config = ConfigModel()

usage_model = UsageModel()

llm_config={
    "api_key":km['OPENAI_API_KEY'], 
    "model":config.config["workflow_llm"], 
}

llm_config_merge={
    "api_key":km['OPENAI_API_KEY'], 
    "model":config.config["card_matching_llm"], 
}

#db = Mongo("DoqletsDB", config={"MONGO_URI": km["MONGO_URI"], "MONGO_DB": km["MONGO_DB"]})
db = MongoAsync("DoqletsDB", config={"MONGO_URI": km["MONGO_URI"], "MONGO_DB": km["MONGO_DB"]})
findrelevantblocks_llm = LLM('FindRelevantBlocks', config=llm_config)

async def retrieve_relevant_blocks(project_id, query):
    #print("Load blocks ", project_id, query)

    #for page in page merge

    blocks_rules = await db.load_documents("block_rules",{"project_id": project_id})
    block_descriptions = []
    for block in blocks_rules:
        block_descriptions.append({
            "block_id": str(block["block_id"]),
            "block_description": block["rules"]
        })
        

    #print("Block descriptions: ", block_descriptions)

    messages = [
        {
            "role":"system",
            "content":"""Find the content blocks that are relevant to the query. You are given the block descriptions along with their ids
             and the query. You will respond with the block ids that are relevant to the query.

            
            Respond purely in the JSON format : 
            
            {
                "relevant_blocks": [block_id1, block_id2, block_id3, ...]
            }
            """
        },
        {
            "role":"user",
            "content":"The cards are: " + str(block_descriptions) 
        },
        {
            "role":"user",
            "content":"The query is: " + str(query)
        }
    ]

    response = findrelevantblocks_llm.call_llm(messages)
    content = response['message'].content
    #print("Response: ", content)
    relevant_blocks_json = json.loads(content)
    relevant_blocks = relevant_blocks_json["relevant_blocks"]

    relevant_blocks_ids = []
    for block in relevant_blocks:
        #block = ObjectId(block)
        relevant_blocks_ids.append(ObjectId(block))
    

    #print("Relevant block ids: ", relevant_blocks_ids)

    blocks =  await db.load_documents("blocks", {"_id": {"$in": relevant_blocks_ids}})
    
    related_blocks = []
    for block in blocks:
        related_blocks.append({
            "id": str(block["_id"]),
            "title": block["title"],
            "content": block["content"]
        })


    #print("related: ", related_blocks)


    return related_blocks

