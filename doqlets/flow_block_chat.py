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
#from nodes.ChromaNode import ChromaNode

from doqlets.llms.openai_node import OpenAINode as LLM

from doqlets.datastores.mongo_node import MongoNode

from doqlets.config_model import ConfigModel
from doqlets.cost_model import UsageModel

from bson import ObjectId


km = KeyManager()

config = ConfigModel()

usage_model = UsageModel()

db = MongoNode("DoqletsDB", config={"MONGO_URI": km["MONGO_URI"], "MONGO_DB": km["MONGO_DB"]})

llm_model = 'gpt-5.1'

llm_config={
    "api_key":km['OPENAI_API_KEY'], 
    "model":llm_model, 
}



blockchatFlow = Flow("BlockChatFlow")


def preprocess_query(query: str):

    #get any references blocks

    #what the user is asking for
    return query


def find_relevant_blocks(query: str):


    blocks = db.load_documents("block_rules", {"project_id": project_id})

    #block match
    return blocks



#semantic search
def load_blocks(blocks: list):

    #print("blocks ", blocks)

    block_ids = []

    for block in blocks:
        block_ids.append(ObjectId(block))


    cblocks = db.load_documents("blocks", {"_id": {"$in": block_ids}})

    block_content = []

    for block in cblocks:
        block_content.append({
            "title": block["title"],
            "content": block["content"],
        })

    return {
        "results": block_content
    }

loadBlocksNode = Node("LoadBlocks")
loadBlocksNode_inputs = [
    {
        "name": "blocks",
        "type": "array",
        "description": "The blocks to load",
        "inputType": "source",
        "source": "",
        "value": None

    }
]
loadBlocksNode_outputs = [
    {
        "name": "results",
        "type": "array",
        "description": "The content of the blocks"
    }
]
loadBlocksNode.set_function("load_blocks", load_blocks, {}, loadBlocksNode_inputs, loadBlocksNode_outputs)





query_responder_llm = LLM("LLM", config=llm_config)
def answer_query(project_id: str, query: str, context: list):

    instructions = """
    You are a helpful assistant that can answer questions about the documents.
    You will be given a query and context chunks.
    You need to answer the query based on the context.
    DO NOT SPECULATE OR MAKE UP INFORMATION, USE ONLY THE INFORMATION PROVIDED TO ANSWER THE QUERY.
    IF NO CONTEXT IS PROVIDED, OR THE CONTEXT PROVIDED DOES NOT ANSWER THE QUERY, RESPOND WITH why you cant answer the query based on the info provided and what more information would you need to answer this query.
    RESPOND ONLY WITH THE ANSWER NOTING ELSE.
    """

    context_string = str(context)
    # for item in context:
    #     context_string += item["content"] + "\n"

    #print("context_string ", context_string)
    #print("query ", query)



    messages = [
        {
            "role": "developer",
            "content": instructions
        },
        {
            "role": "user",
            "content": "Query " + query
        },
        {
            "role": "user",
            "content": "Context: " + context_string
        }
    ]
    response = query_responder_llm.call_llm(messages, [], llm_model)
    answer = response['message'].content

    usage_model.update_usage(project_id, "block_chat", llm_model, response["tokens"]["prompt_tokens"], response["tokens"]["completion_tokens"])



    chat_usage = {
        "action": "block_chat",
        "model": llm_model, 
        "prompt_tokens": response["tokens"]["prompt_tokens"], 
        "completion_tokens": response["tokens"]["completion_tokens"],
        "metadata": {}
    }

    return {
        "answer": answer,
        "block_chat_usage": chat_usage
    }


answerQueryNode = Node("AnswerQuery")
answerQueryNode_inputs = [
    {
        "name": "project_id",
        "type": "text",
        "description": "The project id",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "query",
        "type": "text",
        "description": "The query to answer",
        "inputType": "source",
        "source": "",
        "value": None
    },
    {
        "name": "context",
        "type": "array",
        "description": "The context to answer the query",
        "inputType": "source",
        "source": "",
        "value": None
    }
]
answerQueryNode_outputs = [
    {
        "name": "answer",
        "type": "text",
        "description": "The answer to the query"
    },
    {
        "name": "block_chat_usage",
        "type": "object",
        "description": "The usage of the block chat"
    }
]

answerQueryNode.set_function("answer_query", answer_query, {}, answerQueryNode_inputs, answerQueryNode_outputs)




def generate_plot(query: str, context: list):
    return plot




blockchatFlow.add_node(loadBlocksNode)
blockchatFlow.add_node(answerQueryNode)

blockchatFlow.add_edge("START","LoadBlocks|load_blocks")
blockchatFlow.add_edge("LoadBlocks|load_blocks","AnswerQuery|answer_query")
blockchatFlow.add_edge("AnswerQuery|answer_query","END")

blockchatFlow.add_data_source("LoadBlocks|load_blocks|blocks", "INPUTS|blocks")

blockchatFlow.add_data_source("AnswerQuery|answer_query|project_id", "INPUTS|project_id")
blockchatFlow.add_data_source("AnswerQuery|answer_query|query", "INPUTS|query")
blockchatFlow.add_data_source("AnswerQuery|answer_query|context", "LoadBlocks|load_blocks|results")

blockchatFlow.set_outputs(["AnswerQuery|answer_query|answer", "AnswerQuery|answer_query|block_chat_usage"])

# output = blockchatFlow.run({"query": "What are LLMs?"})
# outputs = output["outputs"]
# for key, value in outputs.items():
#     print(key, value)
