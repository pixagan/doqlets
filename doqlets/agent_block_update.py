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


#Page Manager Agent

from laeyerz.flow.Flow import Flow
from laeyerz.flow.Node import Node
from laeyerz.utils.KeyManager import KeyManager

from laeyerz.agent.Agent import Agent

from doqlets.llms.openai_node import OpenAINode as LLM
from doqlets.datastores.mongo_node import MongoNode as Mongo
from doqlets.datastores.chroma_node import ChromaNode

from doqlets.config_model import ConfigModel

import simplejson as json

km = KeyManager()

config = ConfigModel()

reasoner_llm_config={
    "api_key":km['OPENAI_API_KEY'], 
    "model":config.config["block_llm"], 
}

llm_config_merge={
    "api_key":km['OPENAI_API_KEY'], 
    "model":config.config["block_llm"], 
}


db = Mongo("DoqletsDB", config={"MONGO_URI": km["MONGO_URI"], "MONGO_DB": km["MONGO_DB"]})

vector_store = ChromaNode("ChromaNode", config={"db_path": km["CHROMA_PATH"]})



#check page for blocks
#add to existing or create new block

block_search_related_instructions = """You are an Agentic Retrieval agent.

You are given a spec for the content block telling you what information is required from the knowledge store.
this will include the content block along with a summary, keypoints of the content.

You will use the semantic_search tool to search the knowledge store for the relevant content.

Given the query/context, reason on the context then determine what information is required from the knowledge base.
Then determine what the best way to break down the retrieval process into steps is so that all the relevant information can be retrieved.
If the query is straight forward you might only need a single step, however from complex queries you might need multiple steps to reason and retrieve the relevant information.

For example, if the query is about a comparing revenues for Q1 for all AI tech firms from a financial market knowledge store, 
- If the name of the firms are not given specifically, the first step might be to use retrieval to determine the different firms in the knowledge store. 
- Then to look for chunks with revenue estimates for those firms.

Once you have the relevant information retrieved as content cards from the knowledge store, ,  return the relevant card information as shown below including the card's id, document(which is the card's content), uid and distance.

Do not pass in any project ids into the vector store search as in input query.

Respond purely in the JSON format :
    {
        "relevant_cards": [
            {
                "id": "card1_id",
                "document": "card1_document",
                "uid": "card1_uid",
                "distance": "card1_distance"
            },
            ...
        ],
    }

The following tools are available to you:
- semantic search - 

Do not try to update the block's content or perform any merge, just find the relevant content.


"""


reasoner_llm = LLM("BlockManagerAgent",config=reasoner_llm_config)
block_search_related_agent = Agent( name="CardMergeAgent", config = {
        "reasoner":reasoner_llm, 
        "role":"You are a Page Manager Agent for an AI Managed Wiki", 
        "instructions":block_search_related_instructions, 
        "tools":[]
    }
)


# ---------------------Tools -----------------------------


#keyword search
block_search_related_agent.add_tool({
    "name": "semantic_search",
    "description": "Run a search on the vector store database",
    "inputs": [
        {
            "name": "collection_name",
            "type": "string",
            "description": "The name of the collection to search in"
        },
        {
            "name": "query",
            "type": "string",
            "description": "The query to search for"
        },
        {
            "name": "n_results",
            "type": "number",
            "description": "The number of results to return"
        }
    ],
    "outputs": [
        {
            "name": "matches",
            "type": "array",
            "description": "The matches found in the collection"
        }
    ],
    "function": vector_store.search
})










# ------------------------------------Block Update Agent----------------------

block_update_agent_instructions = """Given a block and content including its summary and metadata,
- Determine from the block's metadata what the block's content is, what format the content is in, and any required processing.
- Next extract from the provided content any relevant information to the block.
- Based on the block's style, format and rules, convert the content into the block's format.
- Next Merge the formatted new content into the block's existing content content, in line with the block's rules.

Inputs Passed In:
- block: The block content to update
- block_rules: The block rules, instructions about what to be extract from the information provided as cards, how it is to be formatted and updated to the block. Also includes the block type, Table or Points(nested bullte points).
If not specified, then depending on the query decide which of the two block types is most relevant and pick that.
- cards: The content to update the block with passed in as Content Cards
- block_type: The type of block - table or points prt of block rules


Optional Inputs that might or not passed in:
- block_description: The block description, a short description of the block's purpose and content. This might not be provided.
- content : Any additional context that has been provided that is relevant to the block update. This might not be provided.


Response : Always respond in the JSON format as shown below.Do any relevant JSON escaping. If the block is updated, set block_updated to "Yes" and set changes_made to a 20 word keypoint summary of the changes.
The content part of the response should be in markdown format correctly escaped. If the block type is table, structure content into a table in markdown.
For points type use a nested keypoint structure like you see below but in markdown format.
Keypoint structure:
  - point 1
  - point 2
     - point 2.1
       - point 2.1.1
       - point 2.1.2
     - point 2.2
       - point 2.2.1
       - point 2.2.2
 - point 3 ...


Response format :  
{
  "block_id": "block_id", 
  "block_updated": "Yes/No",
  "changes_made": "A 20 word keypoint summary of the changes",
  "content": "The updated block content"
}


"""


block_update_agent = Agent( name="BlockUpdateAgent", config = {
        "reasoner":reasoner_llm, 
        "role":"Block Update Agent", 
        "instructions":block_update_agent_instructions, 
        "tools":[]
    }
)