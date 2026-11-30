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

from doqlets.llms.openai_node import OpenAINode as LLM

from laeyerz.utils.KeyManager import KeyManager
import simplejson as json


km = KeyManager()

llm_config={
    "api_key":km['OPENAI_API_KEY'], 
    "model":"gpt-5.1", 
}

llm = LLM('BlockPlannerLLM', config=llm_config)


def update_block_new_rules(block_content, rules):

    messages = [
        {
            "role": "system",
            "content": """You are provided with block rules that define how an llm adds information to a block of content. These rules have been modified and the block needs to be updated to meet the new rules.
            You are also given the block content in the current form. Update the block, given in markdown to meet the new rules. 
            If the block is of type table, this includes adding columns or rows to the table and populating them with any information available in the block content.
            For the block of type points, this includes adding bullet points to the list and populating them with any information available in the block content.
            Reorganize the block content to meet the new rules, including by adding rows or columns as required. Use only the existing information of the block to when adding content to the new rows or columns or existing rows or bullet points."""
        },
        {
            'role': "system",
            'content': """Respding strictly in the JSON format as shown below :
            {
                "block_content": "The updated block content in markdown format"
            }
            """
        },
        {
            "role": "assistant",
            "content": "The new rules are " + rules
        },
        {
            "role": "user",
            "content": "The current block content is " + block_content
        },

    ]

    res = llm.call_llm(messages)

    content = json.loads(res['content'])

    updated_block_content = content["block_content"]

    return updated_block_content