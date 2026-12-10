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


from doqlets.sample_cards import cards as sample_cards
from doqlets.card_types import card_types

from doqlets.llms.openai_node import OpenAINode as LLM
from doqlets.datastores.mongo_node import MongoNode as Mongo
#from doqlets.datastores.chroma_node import ChromaNode

from doqlets.agent_block_update import block_update_agent


from doqlets.config_model import ConfigModel
from doqlets.cost_model import UsageModel

from laeyerz.observe.tower_connector import TowerConnector

#from ttclient.FlowTracker import FlowTracker
#from ttclient.TaskTracker import TaskTracker



import simplejson as json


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


llm_model = config.config["workflow_llm"]
llm_model_merge = config.config["card_matching_llm"]


db = Mongo("DoqletsDB", config={"MONGO_URI": km["MONGO_URI"], "MONGO_DB": km["MONGO_DB"]})

tc = TowerConnector("DoqletsTower", {
"tower_url": "http://localhost:6340"
})


# LLM Init
relevantpage_llm = LLM('FinRelevantPage', config=llm_config)
findrelevantblocks_llm = LLM('FindRelevantBlocks', config=llm_config)

merge_blocks_llm = LLM('MergeBlocks_LLM', config=llm_config_merge)


def extract_doc_search_criteron(cards):

    card_info = []
    card_dict = {}

    index = 0
    for card in cards:
        card_info.append({
            "card_id": str(card["_id"]),
            "card_type": card["card_type"],
            "card_keypoints": card["keypoints"],
            "card_title": card["title"],
            "key_metadata": card["key_metadata"]
        })

        card_dict[str(card["_id"])] = index
        index = index + 1


    return {
        "card_info": card_info,
        "card_dict": card_dict
    }

cardInfoExtractionNode = Node("CardInfoExtraction")

cardInfoExtractionNode_inputs = [
    {
        "name": "cards",
        "type": "array",
        "description": "The cards to be loaded",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

cardInfoExtractionNode_outputs = [
    {
        "name": "card_info", 
        "type": "array",
        "description": "The relevant card_details as an array"
    },
    {
        "name": "card_dict",
        "type": "dict",
        "description": "A dictionary of the card ids with the card index"
    }
]

cardInfoExtractionNode.set_function("card_info_extraction", extract_doc_search_criteron, {}, cardInfoExtractionNode_inputs, cardInfoExtractionNode_outputs)






def load_relevant_blocks(project_id):
    #print("Load blocks ")

    #for page in page merge

    blocks_rules = db.load_documents("block_rules",{"project_id": project_id})
    for block in blocks_rules:
        block["_id"]= str(block["_id"])
    


    return {
        "block_rules": blocks_rules
    }



loadRelevantBlocksNode = Node("LoadRelevantBlocks")

loadRelevantBlocksNode_inputs = [
    {
        "name": "project_id",
        "type": "string",
        "description": "The project id",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

loadRelevantBlocksNode_outputs = [
    {
        "name": "block_rules", 
        "type": "array",
        "description": "The relevant blocks loaded from the database"
    }
]

loadRelevantBlocksNode.set_function("load_relevant_blocks", load_relevant_blocks, {}, loadRelevantBlocksNode_inputs, loadRelevantBlocksNode_outputs)




def card_block_matching(cards, blocks, project_id):
    #print("Check for new additions : ", cards)
    #print("Blocks : ", blocks)

    messages = [
        {
            "role":"system",
            "content":"""Your job is to check if content cards are relevant to smart blocks, which are extracted and processed information. 
            For this task, you are provided a list of the key points of each card with the card's id. You are also provided with a list of blocks which containing the block's id and the block's rules telling you what each block is about.
            Compare the card's keypoints, title and any metadata provided with the block's rules and determine which cards are relevant to which blocks.
            You will respond with relevant card for each block. You can have blocks that don't have a relevant card. 

            Respond in the json format as shown below.
            

            Respond purely in the JSON format :
            {
                "merge_requests": [
                {
                    "block": "block_id1",
                    "relevant_cards": ["card1_id", "card2_id", "card3_id"],
                },
                {
                    "block": "block_id3",
                    "relevant_cards": ["card1_id", "card2_id", "card3_id"],
                },
                ... for all blocks that require cards to be added
                ]
            }
            """
        },
        {
            "role":"user",
            "content":"The cards are: " + str(cards) 
        },
        {
            "role":"user",
            "content":"the blocks to be updated  are: " + str(blocks)
        }
    ]

    response = findrelevantblocks_llm.call_llm(messages)
    content = response['message'].content
    merge_requests_json = json.loads(content)
    merge_requests = merge_requests_json["merge_requests"]


    #print("Merge Requests : ", content)

    usage_model.update_usage(project_id, "card_block_matching", config.config["workflow_llm"], response["tokens"]["prompt_tokens"], response["tokens"]["completion_tokens"])

    #print("Merge Requests : ", merge_requests)
    tracker_llm_model = {
        "model":config.config["workflow_llm"],
        "vendor":"openai",
    }
    params = {
      "project_id": km["TT_PROJECT_ID"]
    }
    tracker_res = tc.trace_llm(tracker_llm_model, messages, response, params)
    #print("Tracker Response : ", tracker_res)


    matching_usage = {
        "action": "card_block_matching",
        "model": config.config["workflow_llm"], 
        "prompt_tokens": response["tokens"]["prompt_tokens"], 
        "completion_tokens": response["tokens"]["completion_tokens"],
        "metadata": {}
    }

    return {
        "merge_requests": merge_requests,
        "matching_usage": matching_usage
    }

cardBlockMatchingNode = Node("CardBlockMatching")

cardBlockMatchingNode_inputs = [
    {
        "name": "cards",
        "type": "array",
        "description": "The cards to be merged",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "blocks",
        "type": "array",
        "description": "The blocks card already added to",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "project_id",
        "type": "string",
        "description": "The project id",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

cardBlockMatchingNode_outputs = [
    {
        "name": "merge_requests",
        "type": "array",
        "description": "The merge requests to be added",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "matching_usage",
        "type": "dict",
        "description": "The matching usage",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

cardBlockMatchingNode.set_function("card_block_matching", card_block_matching, {}, cardBlockMatchingNode_inputs, cardBlockMatchingNode_outputs)







def merge_blocks(cards, card_dict, merge_requests, project_id):
    #print("Merge blocks : ", merge_requests, len(merge_requests))
    #print("Card Dict : ", card_dict)

    block_data = []

    #agent_response = block_update_agent.run_agent(input_data)

    merge_summary = []

    merged_blocks = []

    merged_block_usage = []

    print("Found ", len(merge_requests), " blocks to update")

    for req in merge_requests:

        if(len(req["relevant_cards"]) > 0):

            rel_cards = []
            merged_card_info = []
            for cid in req["relevant_cards"]:
                ccard = {
                    "content":cards[card_dict[cid]]["content"]
                }
                rel_cards.append(ccard)
                merged_card_info.append({
                    "card_title": cards[card_dict[cid]]["title"],
                    "card_id": str(cid)
                })



                
            block_id = req["block"]
            cblock = db.load_document_id("blocks", block_id)
            block_rules = db.load_document("block_rules", {"block_id": block_id})
            block_rules["_id"] = str(block_rules["_id"])

            

            merge_inputs = {
                "cards":rel_cards,
                "block":cblock,
                "block_rules":block_rules
            }

            agent_response = block_update_agent.run_agent(merge_inputs)

            updated_block = agent_response["outputs"]


            merged_block_usage.append({
                "action": "block_merge",
                "metadata": {
                    "block_id": block_id,
                },
                "model": config.config["workflow_llm"], 
                "prompt_tokens": agent_response["usage"]["prompt_tokens"], 
                "completion_tokens": agent_response["usage"]["completion_tokens"]
            })



            usage_model.update_usage(project_id, "merge_block_agent", config.config["workflow_llm"], agent_response["usage"]["prompt_tokens"], agent_response["usage"]["completion_tokens"])

            #updated_block = json.loads(updated_block, strict=False)

            cblock["content"] = updated_block["content"]
            cblock["cards"].extend(merged_card_info)

            req["block_title"] = cblock["title"]

            #cblock["card_ids"] = set(req["relevant_cards"], cblock["card_ids"])

            merge_summary.append({
                "block_id":block_id,
                "block_updated":updated_block["block_updated"],
                "changes_made":updated_block["changes_made"],
                "cards_merged":req["relevant_cards"],
            })

            merged_block_detail = {
                "block_title": cblock["title"],
                "changes_made":updated_block["changes_made"]
            }

            merged_blocks.append(merged_block_detail)

            db.update_document_id("blocks", block_id, cblock)


    return {
        "merge_summary": merge_summary,
        "merged_blocks":merged_blocks,
        "merged_block_usage": merged_block_usage
    }



mergeBlocksNode = Node("MergeBlocks")

mergeBlocksNode_inputs = [
    {
        "name": "cards",
        "type": "dict",
        "description": "The card to be merged",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name":"card_dict",
        "type":"dict",
        "description":"A dictionary of card ids with index",
        "inputType": "source",
        "source":"",
        "value": None
    },
    {
        "name": "merge_requests",
        "type": "array",
        "description": "The merge requests to be merged",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "project_id",
        "type": "string",
        "description": "The project id",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

mergeBlocksNode_outputs = [
    {
        "name": "merge_summary",
        "type": "array",
        "description": "Summary of the merges",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "merged_blocks",
        "type": "array",
        "description": "The merged blocks",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "merged_block_usage",
        "type": "dict",
        "description": "The merged block usage",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

mergeBlocksNode.set_function("merge_blocks", merge_blocks, {}, mergeBlocksNode_inputs, mergeBlocksNode_outputs)






def collate_ai_usage(project_id, block_matching_usage, merge_block_usage):

    usage_model = {
        "project_id": project_id,
        "usage": []
    }

    usage_model["usage"].append(block_matching_usage)


    # for usage in block_matching_usage:
    #     usage_model["usage"].append(usage)

    for usage in merge_block_usage:
        usage_model["usage"].append(usage)


    return {
        "usage_model": usage_model
    }

collateAINode = Node("CollateAIUsage")

collateAINode_inputs = [
    {
        "name": "project_id",
        "type": "dict",
        "description": "The card to be merged",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name":"block_matching_usage",
        "type":"dict",
        "description":"A dictionary of card ids with index",
        "inputType": "source",
        "source":"",
        "value": None
    },
    {
        "name": "merge_block_usage",
        "type": "array",
        "description": "The merge requests to be merged",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

collateAINode_outputs = [
    {
        "name": "usage_model",
        "type": "array",
        "description": "Summary of the merges",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

collateAINode.set_function("collate_ai_usage", collate_ai_usage, {}, collateAINode_inputs, collateAINode_outputs)



#----------------- Flow 1 ---------------------------------------
# Data  -> Pages -> Blocks -> Merge Blocks -> Update Blocks to DB

addToPagesFlow = Flow("AddToPagesFlow")

addToPagesFlow.add_node(cardInfoExtractionNode)
addToPagesFlow.add_node(loadRelevantBlocksNode)
addToPagesFlow.add_node(cardBlockMatchingNode)
addToPagesFlow.add_node(mergeBlocksNode)
addToPagesFlow.add_node(collateAINode)


addToPagesFlow.add_edge("START", "CardInfoExtraction|card_info_extraction")
addToPagesFlow.add_edge("CardInfoExtraction|card_info_extraction", "LoadRelevantBlocks|load_relevant_blocks")
addToPagesFlow.add_edge("LoadRelevantBlocks|load_relevant_blocks", "CardBlockMatching|card_block_matching")

#addToPagesFlow.add_edge("CardBlockMatching|card_block_matching", "END")

addToPagesFlow.add_edge("CardBlockMatching|card_block_matching", "MergeBlocks|merge_blocks")
addToPagesFlow.add_edge("MergeBlocks|merge_blocks", "CollateAIUsage|collate_ai_usage")
addToPagesFlow.add_edge("CollateAIUsage|collate_ai_usage", "END")



addToPagesFlow.add_data_source("CardInfoExtraction|card_info_extraction|cards", "INPUTS|cards")

addToPagesFlow.add_data_source("LoadRelevantBlocks|load_relevant_blocks|project_id", "INPUTS|project_id")

addToPagesFlow.add_data_source("CardBlockMatching|card_block_matching|cards", "CardInfoExtraction|card_info_extraction|card_info")
addToPagesFlow.add_data_source("CardBlockMatching|card_block_matching|blocks", "LoadRelevantBlocks|load_relevant_blocks|block_rules")
addToPagesFlow.add_data_source("CardBlockMatching|card_block_matching|project_id", "INPUTS|project_id")

addToPagesFlow.add_data_source("MergeBlocks|merge_blocks|cards", "INPUTS|cards")
addToPagesFlow.add_data_source("MergeBlocks|merge_blocks|card_dict", "CardInfoExtraction|card_info_extraction|card_dict")
addToPagesFlow.add_data_source("MergeBlocks|merge_blocks|merge_requests", "CardBlockMatching|card_block_matching|merge_requests")
addToPagesFlow.add_data_source("MergeBlocks|merge_blocks|project_id", "INPUTS|project_id")

#addToPagesFlow.set_outputs(["CardBlockMatching|card_block_matching|merge_requests"])

addToPagesFlow.add_data_source("CollateAIUsage|collate_ai_usage|project_id", "INPUTS|project_id")
addToPagesFlow.add_data_source("CollateAIUsage|collate_ai_usage|block_matching_usage", "CardBlockMatching|card_block_matching|matching_usage")
addToPagesFlow.add_data_source("CollateAIUsage|collate_ai_usage|merge_block_usage", "MergeBlocks|merge_blocks|merged_block_usage")

addToPagesFlow.set_outputs(["MergeBlocks|merge_blocks|merge_summary", "MergeBlocks|merge_blocks|merged_blocks", "CollateAIUsage|collate_ai_usage|usage_model"])

