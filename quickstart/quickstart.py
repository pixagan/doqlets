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

# Disclosure : The examples are AI generated and hypothetical, not meant to be associated with 
# any real company or individual.

import asyncio

from doqlets.doqlets_core import Doqlets


async def main():

    doq = Doqlets()

    #create a project

    new_project = await doq.create_project("Example Customer Conversations")

    project_id = new_project["_id"]



    #add a block to the project

    new_block1 = await doq.add_block(project_id, "Conversation Keypoints for ABCAI customers", "table", "A table of Conversation Keypoints for ABCAI customers")

    new_block2 = await doq.add_block(project_id, "Key Customer Issues for ABCAI customers", "table", "A table of Key Customer Issues for ABCAI customers", "")



    # add knowledge/documents to the project

    document1_title = "Conversation 1 — Customer: FinEdge"
    document1_text = """Conversation 1 — Customer: FinEdge
Customer: We've been using ABCAI for our financial research team. The responses are generally good, but searching across multiple documents is quite slow.

Support: How long does it typically take to get a response?

Customer: Around 20–30 seconds. Also, the answers sometimes lack source citations, making it difficult to verify financial information.

Support: Thanks for the feedback. We'll share both issues with our engineering team.
    """
    
    returned_doc, merged_blocks = await doq.add_document(project_id, document1_text, document1_title)



    document2_title = "Conversation 2 — Customer: RetailAI"
    document2_text = """Conversation 2 — Customer: RetailAI
    Customer: We're using ABCAI to analyze customer feedback. We're facing performance issues when searching across large document collections.

Support: Is this happening consistently?

Customer: Yes, especially when searching across more than 100 documents. We'd also like the ability to export AI-generated responses as PDF reports.

Support: Understood. We'll investigate the performance issue and add PDF export to our feature requests.
    """

    returned_doc, merged_blocks = await doq.add_document(project_id, document2_text, document2_title)


    cblock = await doq.load_block_id(new_block1["_id"])
    print("Block : ", cblock)



    # chat with the blocks
    blocks = [new_block1["_id"], new_block2["_id"]]

    chat_response = await doq.answer_query(project_id, "What is the key issue the customer is facing?", blocks)
    print("Chat Response : ", chat_response)




if __name__ == "__main__":
    asyncio.run(main())