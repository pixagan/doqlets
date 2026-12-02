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
from doqlets.datastores.chroma_node import ChromaNode

from doqlets.agent_block_update import block_update_agent
from doqlets.agent_block_update import block_search_related_agent



#from ttclient.FlowTracker import FlowTracker
#from ttclient.TaskTracker import TaskTracker


from doqlets.config_model import ConfigModel
from doqlets.cost_model import UsageModel

from laeyerz.observe.tower_connector import TowerConnector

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


db = Mongo("DoqletsDB", config={"MONGO_URI": km["MONGO_URI"], "MONGO_DB": km["MONGO_DB"]})



tc = TowerConnector("DoqletsTower", {
"tower_url": "http://localhost:6340"
})

findrelevantblocks_llm = LLM('FindRelevantBlocks', config=llm_config)



def load_block(block_id):
    block =  db.load_document_id("blocks", block_id)
    block_rules = db.load_document("block_rules", {"block_id": block_id})
    return {
        "block": block,
        "block_rules": block_rules
    }


loadBlocksNode = Node("LoadBlocks")

loadBlocksNode_inputs = [
    {
        "name": "block_id",
        "type": "string",
        "description": "The block id to find relevant block information for",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

loadBlocksNode_outputs = [
    {
        "name": "block", 
        "type": "dict",
        "description": "The block as a dictionary"
    },
    {
        "name": "block_rules", 
        "type": "dict",
        "description": "The block rules as a dictionary"
    }
]

loadBlocksNode.set_function("load_blocks", load_block, {}, loadBlocksNode_inputs, loadBlocksNode_outputs)




def find_relevant_cards(block_id, block, block_rules, project_id):

    vector_store_parameters = {
        "collection_name":"doqlets",
        "n_results":"10"
    }

    agent_response = block_search_related_agent.run_agent(task={
        "block_title": block_rules["title"],
        "block_instructions": block_rules["rules"],
        "vector_store_parameters": vector_store_parameters
    })

    usage_model.update_usage(project_id, "block_search",config.config["agent_llm"], agent_response["usage"]["prompt_tokens"], agent_response["usage"]["completion_tokens"])


    relevant_cards = agent_response["outputs"]

    relevant_cards = json.loads(relevant_cards)

    relevant_cards = relevant_cards["relevant_cards"]

    #print("Relevant cards : ", relevant_cards)

    find_relevant_cards_usage = {
        "action": "find_relevant_cards",
        "metadata" :{"block_id": block_id},
        "model": config.config["workflow_llm"], 
        "prompt_tokens": agent_response["usage"]["prompt_tokens"], 
        "completion_tokens": agent_response["usage"]["completion_tokens"]
    }


    return {
        "relevant_cards": relevant_cards,
        "block_matching_usage": find_relevant_cards_usage
    }

findRelevantCardsNode = Node("FindRelevantCards")

findRelevantCardsNode_inputs = [
    {
        "name": "block_id",
        "type": "string",
        "description": "The relevant block id",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "block",
        "type": "dict",
        "description": "The block as a dictionary",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "block_rules",
        "type": "dict",
        "description": "The block rules as a dictionary",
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

findRelevantCardsNode_outputs = [
    {
        "name": "relevant_cards", 
        "type": "array",
        "description": "The relevant card ids as an array"
    },
    {
        "name": "block_matching_usage",
        "type": "dict",
        "description": "The find relevant cards usage",
    }
]

findRelevantCardsNode.set_function("find_relevant_cards", find_relevant_cards, {}, findRelevantCardsNode_inputs, findRelevantCardsNode_outputs)






def load_project_cards_for_search(project_id):

    cards = db.load_documents("cards",{"project_id": project_id})

    card_info = []

    index = 0
    for card in cards:
        card_info.append({
            "card_id": str(card["_id"]),
            "card_type": card["card_type"],
            "card_keypoints": card["keypoints"],
            "card_title": card["title"],
            "key_metadata": card["key_metadata"]
        })

        #card_dict[str(card["_id"])] = index
        index = index + 1

    return {
        "cards": cards,
        "card_info": card_info
    }

loadProjectCardsForSearchNode = Node("LoadProjectCardsForSearch")

loadProjectCardsForSearchNode_inputs = [
    {
        "name": "project_id",
        "type": "string",
        "description": "The project id",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

loadProjectCardsForSearchNode_outputs = [
    {
        "name": "cards",
        "type": "array",
        "description": "The cards in the project",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "card_info",
        "type": "array",
        "description": "The card information",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

loadProjectCardsForSearchNode.set_function("load_project_cards_for_search", load_project_cards_for_search, {}, loadProjectCardsForSearchNode_inputs, loadProjectCardsForSearchNode_outputs)









def card_block_matching(cards, blocks, project_id):
    #print("Check for new additions : ", cards)
    #print("Blocks : ", blocks)

    messages = [
        {
            "role":"system",
            "content":"""Your job is to check if content cards are relevant to provided content blocks. 
            For this task, you are provided a list of the key points of each card with the card's id. You are also provided with the block's rules telling you what each block is about.
            Compare the card's keypoints with the block's rules and determine which cards are relevant to the block.
            You will respond with relevant cards for each block. If there are no relevant cards for the block, respond with an empty array. 

            Respond in the json format as shown below.
            
            Respond purely in the JSON format :
            {
                "relevant_cards": ["card1_id", "card2_id", "card3_id"],
            }
            """
        },
        {
            "role":"user",
            "content":"The cards are: " + str(cards) 
        },
        {
            "role":"user",
            "content":"the block rules are: " + str(blocks)
        }
    ]

    response = findrelevantblocks_llm.call_llm(messages)
    #print("LLM Response : ", response)
    content = response['message'].content
    merge_requests_json = json.loads(content)
    relevant_cards = merge_requests_json["relevant_cards"]

    #print("Relevant Cards LLM : ", relevant_cards)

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
        "relevant_cards": relevant_cards,
        "block_matching_usage": matching_usage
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
        "name": "relevant_cards",
        "type": "array",
        "description": "The relevant cards to be added",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "block_matching_usage",
        "type": "dict",
        "description": "The matching usage",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

cardBlockMatchingNode.set_function("card_block_matching", card_block_matching, {}, cardBlockMatchingNode_inputs, cardBlockMatchingNode_outputs)






def load_relevant_cards(card_list, all_cards):
    #print("Load relevant cards : ", card_list)

    #for page in page merge

    #cards = db.load_documents("cards",{"_id": {"$in": card_list}})

    selected_cards = []

    for card in all_cards:
        if str(card["_id"]) in card_list:
            selected_cards.append(card)


    #print("Relevant Cards : ", selected_cards)

    return {
        "cards": selected_cards
    }



loadRelevantCardsNode = Node("LoadRelevantCards")

loadRelevantCardsNode_inputs = [
    {
        "name": "card_list",
        "type": "array",
        "description": "The list of card ids to load",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "all_cards",
        "type": "array",
        "description": "The all cards in the project",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

loadRelevantCardsNode_outputs = [
    {
        "name": "cards", 
        "type": "array",
        "description": "The relevant blocks loaded from the database"
    },
    {
        "name": "all_cards",
        "type": "array",
        "description": "The all cards in the project",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

loadRelevantCardsNode.set_function("load_relevant_cards", load_relevant_cards, {}, loadRelevantCardsNode_inputs, loadRelevantCardsNode_outputs)






merge_blocks_llm = LLM('MergeBlocks_LLM', config=llm_config_merge)

def merge_blocks(cards, block, block_rules, project_id):
    #print("Merge blocks : ", cards, len(cards))

    merged_cards = []
   
    block_data = []

    merge_summary = {}

    merged_block_usage = []

    if(len(cards) > 0):

        merge_inputs = {
            "cards":cards,
            "block":block,
            "block_rules":block_rules
        }

        agent_response = block_update_agent.run_agent(task=merge_inputs, write_to_file=False)

        usage_model.update_usage(project_id, "merge_block_agent", config.config["agent_llm"], agent_response["usage"]["prompt_tokens"], agent_response["usage"]["completion_tokens"])


        
        updated_block = agent_response["outputs"]

       # print("Agent response : ", agent_response)

        

        #updated_block = json.loads(updated_block, strict=False)

        block["content"] = updated_block["content"]

        # for card in cards:
        #     print("Card : ", card)
        #     merged_cards.append({
        #         "card_title": card["title"],
        #         "card_id": str(card["_id"])
        #     })

        block["cards"].extend(merged_cards)

        #print("Updated block : ", block)

        db.update_document_id("blocks", str(block["_id"]), block)

        block_id = str(block["_id"])


        merge_summary = {
            "block_id":str(block["_id"]),
            "block_updated":updated_block["block_updated"],
            "changes_made":updated_block["changes_made"],
            "cards_merged":merged_cards
        }

   
        merged_block_usage.append({
            "action": "block_merge",
            "metadata" :{"block_id": str(block_id)},
            "model": config.config["workflow_llm"], 
            "prompt_tokens": agent_response["usage"]["prompt_tokens"], 
            "completion_tokens": agent_response["usage"]["completion_tokens"],
        })


    return {
        "merge_summary": merge_summary,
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
        "name":"block",
        "type":"dict",
        "description":"The block to be merged into",
        "inputType": "source",
        "source":"",
        "value": None
    },
    {
        "name": "block_rules",
        "type": "array",
        "description": "The block rules to be provided",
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
        "project_id": str(project_id),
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

dataToBlocksFlow = Flow("DataToBlocksFlow")

dataToBlocksFlow.add_node(loadBlocksNode)
dataToBlocksFlow.add_node(findRelevantCardsNode)
dataToBlocksFlow.add_node(loadRelevantCardsNode)
dataToBlocksFlow.add_node(mergeBlocksNode)
dataToBlocksFlow.add_node(collateAINode)


dataToBlocksFlow.add_node(loadProjectCardsForSearchNode)
dataToBlocksFlow.add_node(cardBlockMatchingNode)


dataToBlocksFlow.add_edge("START", "LoadBlocks|load_blocks")


#dataToBlocksFlow.add_edge("LoadBlocks|load_blocks", "FindRelevantCards|find_relevant_cards")
#dataToBlocksFlow.add_edge("FindRelevantCards|find_relevant_cards", "MergeBlocks|merge_blocks")


dataToBlocksFlow.add_edge("LoadBlocks|load_blocks", "LoadProjectCardsForSearch|load_project_cards_for_search")
dataToBlocksFlow.add_edge("LoadProjectCardsForSearch|load_project_cards_for_search", "CardBlockMatching|card_block_matching")
dataToBlocksFlow.add_edge("CardBlockMatching|card_block_matching", "LoadRelevantCards|load_relevant_cards")
dataToBlocksFlow.add_edge("LoadRelevantCards|load_relevant_cards", "MergeBlocks|merge_blocks")
dataToBlocksFlow.add_edge("MergeBlocks|merge_blocks", "CollateAIUsage|collate_ai_usage")

#dataToBlocksFlow.add_edge("MergeBlocks|merge_blocks", "CollateAIUsage|collate_ai_usage")
dataToBlocksFlow.add_edge("CollateAIUsage|collate_ai_usage", "END")





dataToBlocksFlow.add_data_source("LoadBlocks|load_blocks|block_id", "INPUTS|block_id")

dataToBlocksFlow.add_data_source("LoadProjectCardsForSearch|load_project_cards_for_search|project_id", "INPUTS|project_id")

dataToBlocksFlow.add_data_source("CardBlockMatching|card_block_matching|project_id", "INPUTS|project_id")
dataToBlocksFlow.add_data_source("CardBlockMatching|card_block_matching|cards", "LoadProjectCardsForSearch|load_project_cards_for_search|card_info")
dataToBlocksFlow.add_data_source("CardBlockMatching|card_block_matching|blocks", "LoadBlocks|load_blocks|block_rules")


# dataToBlocksFlow.add_data_source("FindRelevantCards|find_relevant_cards|block_id", "INPUTS|block_id")
# dataToBlocksFlow.add_data_source("FindRelevantCards|find_relevant_cards|block", "LoadBlocks|load_blocks|block")
# dataToBlocksFlow.add_data_source("FindRelevantCards|find_relevant_cards|block_rules", "LoadBlocks|load_blocks|block_rules")
# dataToBlocksFlow.add_data_source("FindRelevantCards|find_relevant_cards|project_id", "INPUTS|project_id")

#dataToBlocksFlow.add_data_source("LoadRelevantCards|load_relevant_cards|card_list", "FindRelevantCards|find_relevant_cards|relevant_cards")


dataToBlocksFlow.add_data_source("LoadRelevantCards|load_relevant_cards|card_list", "CardBlockMatching|card_block_matching|relevant_cards")
dataToBlocksFlow.add_data_source("LoadRelevantCards|load_relevant_cards|all_cards", "LoadProjectCardsForSearch|load_project_cards_for_search|cards")


dataToBlocksFlow.add_data_source("MergeBlocks|merge_blocks|cards", "LoadRelevantCards|load_relevant_cards|cards")
#dataToBlocksFlow.add_data_source("MergeBlocks|merge_blocks|cards", "FindRelevantCards|find_relevant_cards|relevant_cards")
dataToBlocksFlow.add_data_source("MergeBlocks|merge_blocks|block", "LoadBlocks|load_blocks|block")
dataToBlocksFlow.add_data_source("MergeBlocks|merge_blocks|block_rules", "LoadBlocks|load_blocks|block_rules")
dataToBlocksFlow.add_data_source("MergeBlocks|merge_blocks|project_id", "INPUTS|project_id")


dataToBlocksFlow.add_data_source("CollateAIUsage|collate_ai_usage|project_id", "INPUTS|project_id")
#dataToBlocksFlow.add_data_source("CollateAIUsage|collate_ai_usage|block_matching_usage", "FindRelevantCards|find_relevant_cards|block_matching_usage")
dataToBlocksFlow.add_data_source("CollateAIUsage|collate_ai_usage|block_matching_usage", "CardBlockMatching|card_block_matching|block_matching_usage")
dataToBlocksFlow.add_data_source("CollateAIUsage|collate_ai_usage|merge_block_usage", "MergeBlocks|merge_blocks|merged_block_usage")



dataToBlocksFlow.set_outputs(["MergeBlocks|merge_blocks|merge_summary", "CollateAIUsage|collate_ai_usage|usage_model"])
