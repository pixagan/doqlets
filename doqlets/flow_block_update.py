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
from doqlets.llms.openai_node import OpenAINode as LLM

from doqlets.config_model import ConfigModel
from doqlets.cost_model import UsageModel

import simplejson as json

km = KeyManager()
config = ConfigModel()

llm_config_merge={
    "api_key":km['OPENAI_API_KEY'], 
    "model":config.config["card_matching_llm"], 
}

merge_blocks_llm = LLM('MergeBlocks_LLM', config=llm_config_merge)


def block_merge(inputs):

    cards = inputs["cards"]
    block = inputs["block"]
    block_rules = inputs["block_rules"]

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

    messages = [
        {
            "role":"user",
            "content":block_update_agent_instructions
        },
        {
            "role":"user",
            "content":"The rules of the block are as follows: " + block_rules
        },
        {
            "role":"user",
            "content":"The block content is as follows: " + block
        },
        {
            "role":"user",
            "content":"The cards are as follows: " + cards
        }
    ]

    response = merge_blocks_llm.call_llm(messages)

    content = response['message'].content

    merge_response_json = json.loads(content)


    usage_model.update_usage(project_id, "card_block_merge", config.config["card_matching_llm"], response["tokens"]["prompt_tokens"], response["tokens"]["completion_tokens"])

   
    tracker_llm_model = {
        "model":config.config["block_merge_llm"],
        "vendor":"openai",
    }
    params = {
      "project_id": km["TT_PROJECT_ID"]
    }
    tracker_res = tc.trace_llm(tracker_llm_model, messages, response, params)

    return merge_response_json