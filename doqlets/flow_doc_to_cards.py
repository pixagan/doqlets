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
from doqlets.config_model import ConfigModel
from doqlets.llm_model import LLMModel
from doqlets.datastores.mongo_node import MongoNode as Mongo
from doqlets.datastores.chroma_node import ChromaNode

from doqlets.config_model import ConfigModel
#from ttclient.FlowTracker import FlowTracker
#from ttclient.TaskTracker import TaskTracker
from doqlets.cost_model import UsageModel


import simplejson as json



config = ConfigModel()
usage_model = UsageModel()

km = KeyManager()

llm_config={
    "api_key":km['OPENAI_API_KEY'], 
    "model":config.config["workflow_llm"], 
}


db = Mongo("DoqletsDB", config={"MONGO_URI": km["MONGO_URI"], "MONGO_DB": km["MONGO_DB"]})
vector_store = ChromaNode("ChromaNode", config={"db_path": km["CHROMA_PATH"]})


cleanup_llm = LLM('Cleanup_LLM', config=llm_config)

def data_to_cards(data, project_id):
    #print("Convert data into cards")

    #print(data)

    messages = [
        {
            "role":"system",
            "content":"""Your job is to clean up the information provided and convert into structured content cards. 
            Do not make the cards too small however. 
            
            For small pieces of information is provided (one paragraph or a few small paragrpah) and it feels logical to keep it in one card, do so. You can then add relevant tags and update the card summary to make search clear.  A card can have multiple paragrpah.
            Keep card size max limit to about 150 words. You may exceed marginally.
            If the provided information is a small paragraph but logically it does make sense to have separate cards because the information deserves to be indexed separately, then you may separate into different cards.

            For large pieces of info, with multiple paragraphs, break into multiple cards as appropriate. 
            The different types of cards are shown below. Breaking the information into cards is to break large documents or pieces of information into
            smaller pieces of information.

            The different card types are : """ +  str(card_types) + """

            Respond in the JSON format shown below: 
            {"cards":[
                {
                    "card_type":"text",
                    "title":"The header of the card",
                    "uid":"title with spaces replaced with underscores and specical character if any removed in lower case",
                    "card_topic":"What the card is about. This helps figure out which page the card should be added to and where to add new data."
                    "content":"The content of the card",
                    "keypoints":"A summary/description of what the card contains in less than 20 words",
                    "key_metadata":"Key document level parameters like what the document is about, any key dates etc that keep the card connected to the document for RAG purposes. Keep it minimal",
                    "source":"Which lines of the document the card is from by line numbers"
                },
                {
                    "card_type":"image",
                    "title":"The header of the card",
                    "uid":"title with spaces replaced with underscores and specical character if any removed in lower case ",
                    "content":"A description of the image",
                    "card_topic":"What the card is about",
                    "url":"The url of the image",
                    "keypoints":"A summary/description of what the card contains in less than 20 words",
                    "key_metadata":"Key document level parameters like what the document is about, any key dates etc that keep the card connected to the document for RAG purposes. Keep it minimal",
                    "source":"Which lines of the document the card is from by line numbers"
                },
                {
                    "card_type":"table",
                    "title":"The header of the card",
                    "uid":"title with spaces replaced with underscores and specical character if any removed in lower case",
                    "content":"A description of the table",
                    "card_topic":"What the card is about",
                    "data":"the data of the table in csv format",
                    "keypoints":"A summary/description of what the card contains in less than 20 words",
                    "key_metadata":"Key document level parameters like what the document is about, any key dates etc that keep the card connected to the document for RAG purposes. Keep it minimal",
                    "source":"Which lines of the document the card is from by line numbers"
                }
            ]}
            """
        },
        {
            "role":"user",
            "content":"The information to be converted into cards is: " + str(data)
        }
    ]

    response = cleanup_llm.call_llm(messages)

    content = response['message'].content

    #print("Cards : ", content)

    usage_model.update_usage(project_id, "doc_chunking",config.config["workflow_llm"], response["tokens"]["prompt_tokens"], response["tokens"]["completion_tokens"])


    content = json.loads(content)

    cards = content['cards']

    d2c_usage = {
        "action": "data_to_cards",
        "model": config.config["workflow_llm"], 
        "prompt_tokens": response["tokens"]["prompt_tokens"], 
        "completion_tokens": response["tokens"]["completion_tokens"],
        "metadata": {}
    }

    return {
        "cards":cards,
        "d2c_usage": d2c_usage
    }
    
dataToCardsNode = Node("DataToCards")

dataToCardsNode_inputs = [  
    {
        "name": "data",
        "type": "text",
        "description": "The data to be converted into cards",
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

dataToCardsNode_outputs = [
    {
        "name": "cards", 
        "type": "array",
        "description": "The cards converted from the data"
    },
    {
        "name": "d2c_usage",
        "type": "dict",
        "description": "The usage model for the data to cards conversion"
    }
]

dataToCardsNode.set_function("data_to_cards", data_to_cards, {}, dataToCardsNode_inputs, dataToCardsNode_outputs)






classify_llm = LLM('Classify_LLM', config=llm_config)

def determine_connections(cards, project_id):
    print("Classify cards")

    messages = [
        {
            "role":"system",
            "content":"""You are a Wiki Manager. Given the content cards, you need to figure out which pages they will show up in.
            Ideally, a card should show up only in one page. Use the pages provided to figure out which page the card belongs to.
            If the card has dependencies to other cards, then use the connections field to link the cards to the other cards.
            Use the uid field of the cards provided to link the cards to the other cards.
            Also populate the tags field with any relevant tags for the card's content so a search engine can find relevant cards.
            
            """
            + str(pages)

            + """ Respond in the JSON format below, with the card title and the tage. Do not write out the content of the card.
            {
            "cards":{
                "card_title":{
                    "card_uid":"The uid of the card",
                    "page":"The uid of the page the card should be added to",
                    "connections":[
                        "uid1",
                        "uid2",
                        "uid3"
                    ],
                    "tags":[
                        "tag1",
                        "tag2",
                        "tag3"
                    ]
                }
              }
            }
            """
        },
        {
            "role":"user",
            "content":"The cards to be classified are: " + str(cards)
        }
    ]

    response = classify_llm.call_llm(messages)

    content = response['message'].content

    usage_model.update_usage(project_id, "determining_card_connections",config.config["workflow_llm"], response["tokens"]["prompt_tokens"], response["tokens"]["completion_tokens"])


    content = json.loads(content)

    cards = content['cards']

    #print("Cards : ", cards)

    return {
        "tag_cards":cards
    }



determineConnectionsNode = Node("DetermineConnections")

determineConnectionsNode_inputs = [
    {
        "name": "cards",
        "type": "array",
        "description": "The cards to be tagged",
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

determineConnectionsNode_outputs = [
    {
        "name": "tag_cards", 
        "type": "dict", 
        "description": "The cards tagged"
    },
    
]

determineConnectionsNode.set_function("determine_connections", determine_connections, {}, determineConnectionsNode_inputs, determineConnectionsNode_outputs)





def merge_cards_to_tags(cards, project_id, document_id):
    #print("Merge cards to pages")

    for card in cards:
        #card_title = card["title"]
        #page = tag_cards[card_title]["page"]
        #tags = tag_cards[card_title]["tags"]
        #connections = tag_cards[card_title]["connections"]

        #card["page"] = page
        #card["tags"] = tags
        #card["connections"] = connections
        card["project_id"] = project_id
        card["document_id"] = document_id

    return {
        "merged_cards":cards
    }

mergeCardsToTagsNode = Node("MergeCardsToTags")

mergeCardsToTagsNode_inputs = [
    {
        "name": "cards",
        "type": "array",
        "description": "The cards to be merged to pages",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "project_id",
        "type": "text",
        "description": "The relevant project id",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "document_id",
        "type": "text",
        "description": "The relevant document id",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

mergeCardsToTagsNode_outputs = [
    {
        "name": "merged_cards", 
        "type": "array", 
        "description": "The cards merged to pages"
    },
]

mergeCardsToTagsNode.set_function("merge_cards_to_tags", merge_cards_to_tags, {}, mergeCardsToTagsNode_inputs, mergeCardsToTagsNode_outputs)




def push_cards_to_db(cards):
    #print("Push cards to db")
    #print(cards)

    card_id_maps = {}

    card_ids = []
    for card in cards:
        created_card = db.create_document("cards", card)
        card_ids.append({
            "id": str(created_card.inserted_id),
            "title": card["title"],
            "uid": card["uid"],
        })

        card_id_maps[card["uid"]] = {
            "id": str(created_card.inserted_id),
            "title": card["title"],
        }

    return {
        "card_ids":card_ids,
        "card_id_maps":card_id_maps
    }

pushCardsToDBNode = Node("PushCardsToDB")

pushCardsToDBNode_inputs = [
    {
        "name": "cards",
        "type": "array",
        "description": "The cards to be pushed to the database",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

pushCardsToDBNode_outputs = [
    {
        "name": "card_ids", 
        "type": "array", 
        "description": "The ids of the cards pushed to the database"
    },
    {
        "name": "card_id_maps",
        "type": "dict",
        "description": "The maps of the cards pushed to the database"
    }
]

pushCardsToDBNode.set_function("push_cards_to_db", push_cards_to_db, {}, pushCardsToDBNode_inputs, pushCardsToDBNode_outputs)




def prep_vectorstore_cards(cards):

    #print("Vectorize cards")

    documents = []
    metadatas = []

    for card in cards:
        documents.append(card["content"])
        metadatas.append({
            "uid": card["uid"],
            "title": card["title"],
        })

    return {
        "documents":documents,
        "metadatas":metadatas
    }

prepVectorstoreCardsNode = Node("PrepVectorstoreCards")

prepVectorstoreCardsNode_inputs = [
    {
        "name": "cards",
        "type": "array",
        "description": "The cards to be vectorized",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

prepVectorstoreCardsNode_outputs = [
    {
        "name": "documents", 
        "type": "array", 
        "description": "The documents to be vectorized"
    },
    {
        "name": "metadatas",
        "type": "array",
        "description": "The metadatas to be vectorized"
    }
]

prepVectorstoreCardsNode.set_function("prep_vectorstore_cards", prep_vectorstore_cards, {}, prepVectorstoreCardsNode_inputs, prepVectorstoreCardsNode_outputs)



def collate_ai_usage(project_id, d2c_usage):

    usage_model = {
        "project_id": project_id,
        "usage": [d2c_usage]
    }

    return {
        "usage_model": usage_model
    }

collateAINode = Node("CollateAIUsage")

collateAINode_inputs = [
    {
        "name": "project_id",
        "type": "string",
        "description": "The project id",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "d2c_usage",
        "type": "dict",
        "description": "The usage model for the data to cards conversion",
        "inputType": "source",
        "source": "",
        "value": None
    }
]

collateAINode_outputs = [
    {
        "name": "usage_model",
        "usage_model": "dict",
        "description": "The usage model"
    }
]

collateAINode.set_function("collate_ai_usage", collate_ai_usage, {}, collateAINode_inputs, collateAINode_outputs)




#----------------- Flow 1 ---------------------------------------
# Data -> Cards -> Tag -> Duplication Pipeline -> Old/New Cards -> Old Cards removal Pipeline -> New Cards Add Pipeline

docToCardsFlow = Flow("DocToCardsFlow")


#Adding Nodes ----------

docToCardsFlow.add_node(dataToCardsNode)
#dataToCardsFlow.add_node(tagCardsNode)
docToCardsFlow.add_node(mergeCardsToTagsNode)
docToCardsFlow.add_node(pushCardsToDBNode)
#docToCardsFlow.add_node(prepVectorstoreCardsNode)
#docToCardsFlow.add_node(vector_store)
docToCardsFlow.add_node(collateAINode)


# Adding Edges -----------

docToCardsFlow.add_edge("START", "DataToCards|data_to_cards")
docToCardsFlow.add_edge("DataToCards|data_to_cards", "MergeCardsToTags|merge_cards_to_tags")
docToCardsFlow.add_edge("MergeCardsToTags|merge_cards_to_tags", "PushCardsToDB|push_cards_to_db")

#docToCardsFlow.add_edge("PushCardsToDB|push_cards_to_db", "PrepVectorstoreCards|prep_vectorstore_cards")
docToCardsFlow.add_edge("PushCardsToDB|push_cards_to_db", "CollateAIUsage|collate_ai_usage")
#docToCardsFlow.add_edge("PrepVectorstoreCards|prep_vectorstore_cards", "ChromaNode|add_documents")
#docToCardsFlow.add_edge("ChromaNode|add_documents", "CollateAIUsage|collate_ai_usage")

docToCardsFlow.add_edge("CollateAIUsage|collate_ai_usage", "END")



# Adding Data Connections -----------

docToCardsFlow.add_data_source("DataToCards|data_to_cards|data", "INPUTS|data")
docToCardsFlow.add_data_source("DataToCards|data_to_cards|project_id", "INPUTS|project_id")

#docToCardsFlow.add_data_source("TagCards|tag_cards|cards", "DataToCards|data_to_cards|cards")
#docToCardsFlow.add_data_source("TagCards|tag_cards|pages", "LoadPages|load_pages|pages")

docToCardsFlow.add_data_source("MergeCardsToTags|merge_cards_to_tags|cards", "DataToCards|data_to_cards|cards")
docToCardsFlow.add_data_source("MergeCardsToTags|merge_cards_to_tags|project_id", "INPUTS|project_id")
docToCardsFlow.add_data_source("MergeCardsToTags|merge_cards_to_tags|document_id", "INPUTS|document_id")

docToCardsFlow.add_data_source("PushCardsToDB|push_cards_to_db|cards", "MergeCardsToTags|merge_cards_to_tags|merged_cards")


# docToCardsFlow.add_data_source("PrepVectorstoreCards|prep_vectorstore_cards|cards", "MergeCardsToTags|merge_cards_to_tags|merged_cards")

# docToCardsFlow.add_data_source("ChromaNode|add_documents|documents", "PrepVectorstoreCards|prep_vectorstore_cards|documents")
# docToCardsFlow.add_data_source("ChromaNode|add_documents|metadata", "PrepVectorstoreCards|prep_vectorstore_cards|metadatas")
# docToCardsFlow.set_node_input("ChromaNode|add_documents|collection_name", "doqlets")


docToCardsFlow.add_data_source("CollateAIUsage|collate_ai_usage|project_id", "INPUTS|project_id")
docToCardsFlow.add_data_source("CollateAIUsage|collate_ai_usage|d2c_usage", "DataToCards|data_to_cards|d2c_usage")


docToCardsFlow.set_outputs(["MergeCardsToTags|merge_cards_to_tags|merged_cards", "CollateAIUsage|collate_ai_usage|usage_model"])

