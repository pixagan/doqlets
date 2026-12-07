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


import os
import sys
from pathlib import Path
import uuid
from datetime import datetime
import csv
from io import StringIO
from io import BytesIO
from typing import Dict


from dotenv import load_dotenv, find_dotenv
load_dotenv()

from laeyerz.utils.KeyManager import KeyManager
from laeyerz.flow.Flow import Flow
from laeyerz.flow.Node import Node
from laeyerz.observe.tower_connector import TowerConnector
#from laeyerz.observe.TowerConnector import TowerConnector

from doqlets.datastores.mongo_node import MongoNode
from doqlets.datastores.mongoasync_node import MongoAsyncNode
from doqlets.datastores.chroma_node import ChromaNode


from doqlets.action_log import ActionLog


from doqlets.flow_doc_to_blocks import addToPagesFlow
from doqlets.flow_doc_to_cards import docToCardsFlow
from doqlets.flow_init_block_content import dataToBlocksFlow
from doqlets.flow_block_chat import blockchatFlow

from doqlets.flow_block_rules import update_block_new_rules
from doqlets.flow_retrieve_relevant import retrieve_relevant_blocks
from doqlets.flow_answer import find_query_answer

from doqlets.task_manager import TaskManager

from doqlets.document_manager import DocumentManager

from doqlets.cost_model import UsageModel
import json



class Doqlets:

    def __init__(self):

        print("Setting up Doqlets")

        self.km            = KeyManager()


        #self.db = MongoNode("DoqletsDB", config={"MONGO_URI": self.km["MONGO_URI"], "MONGO_DB": self.km["MONGO_DB"]})
        self.db = MongoAsyncNode("DoqletsDBAsync", config={"MONGO_URI": self.km["MONGO_URI"], "MONGO_DB": self.km["MONGO_DB"]})
        self.vstore = ChromaNode("ChromaNode", config={"db_path": self.km["CHROMA_PATH"]})

     
        self.addToBlockFlow = addToPagesFlow
        self.docToCardsFlow = docToCardsFlow
        self.blockchatFlow = blockchatFlow
        self.dataToBlocksFlow = dataToBlocksFlow

        self.task_manager = TaskManager()

        self.action_log = ActionLog()

        self.usage_model = UsageModel()

        self.tc = TowerConnector("DoqletsTower", {
            "tower_url": "http://localhost:6340"
        })

        self.document_manager = DocumentManager(name="DocManager",config={
            "MONGO_URI": self.km["MONGO_URI"],
            "MONGO_DB": self.km["MONGO_DB"],
            "FILE_STORE": self.km["FILE_STORE"]
        })

    
    async def load_projects(self):

        try:

            projects = await self.db.load_documents("projects", {})
            for project in projects:
                project["_id"] = str(project["_id"])

        except Exception as e:
            print("Error loading projects ", e)
            return []

        return projects


    
    async def create_project(self, name):

        try:

            project_name = name.strip().lower().replace(" ", "_")
            collection_name = "dq" + "_" + project_name

            created_project = await self.db.create_document("projects", {"name": name, "collection_name":collection_name})


            #self.vstore.create_get_collection(collection_name)

            newCost = {
                "project_id": str(created_project.inserted_id),
                "usage":{
                    "gpt-5.1":{
                        "input_tokens": 0,
                        "output_tokens": 0,
                    }
                }
            }

            await self.db.create_document("cost", newCost)


            new_project = {
                "name": name,
                "_id": str(created_project.inserted_id),
            }

        except Exception as e:
            print("Error creating project ", e)
            return {}


        return new_project


    async def load_projects_id(self, project_id):

        try:

            cproject = await self.db.load_document_id("projects", project_id)
            cproject["_id"] = str(cproject["_id"])


        except Exception as e:
            print("Error loading project ", e)
            return {}


        return cproject


    async def delete_project_id(self, project_id):

        try:

            #remove any pages, blocks
            await self.db.delete_document_id("projects", project_id)

            status = "Completed"

        except Exception as e:
            print("Error deleting project ", e)
            return {}

        return status


#--------------------Documents -------------------------------------------------

    async def load_documents(self, project_id):

        try:

            documents = await self.db.load_documents("documents", {"project_id":project_id})
            for document in documents:
                document["_id"] = str(document["_id"])

        except Exception as e:
            print("Error loading documents ", e)
            return []

        return documents



    async def load_document(self, project_id, doc_id):

        try:

            doc      = await self.db.load_document_id("documents", doc_id)

            #print("doc ", doc)

            document = self.document_manager.load_document(project_id, str(doc["_id"]), doc["source"])

            #document = await self.db.load_document("document_data", {"document_id": str(doc["_id"])})
            
            #print("document ", document)

            document["_id"] = str(document["_id"])

        except Exception as e:
            print("Error loading document ", e)
            return {}


        return document


    async def delete_document(self, project_id, doc_id):

        try:

            doc = self.db.load_document_id("documents", doc_id)

            self.document_manager.delete_document(project_id, str(doc["_id"]), doc["source"])

            #await self.db.delete_document("document_data", {"document_id": str(doc_id)})

            await self.db.delete_document_id("documents", doc_id)

            status = "deleted"

        except Exception as e:
            print("Error deleting document ", e)
            return "error"

        return status


    async def load_document_cards(self, project_id, doc_id):

        try:
            cards = await self.db.load_documents("cards", {"doc_id":doc_id})
            for card in cards:  
                card["_id"] = str(card["_id"])


            # page_model = await self.db.load_document("pages", {"uid":page_uid})
            # page_model["_id"] = str(page_model["_id"])

        except Exception as e:
            print("Error loading page cards ", e)
            return [], {}

        return cards



    async def add_document(self, project_id, data, title, storage_mode="db", keep_document=True):

        try:

            new_document = {
                "project_id":project_id,
                "title": title,
                "source": storage_mode,   #db, file, cloud, web.
                "keep_document": keep_document,
                "metadata":{
                    
                }
            }
              
            created_doc = await self.db.create_document("documents", new_document)
            doc_id = str(created_doc.inserted_id)


            if(keep_document == True):

                project = await self.db.load_document_id("projects", project_id)

                metadata = {
                    "project_name": project["name"]
                }

                created_document = self.document_manager.add_document(project_id, doc_id, data, title, storage_mode, metadata)

            

            # doc = {
            #     "title": title,
            #     "data": data,
            # }

            # created_document = await self.db.create_document("document_data", doc)


            print("Extracting chunks from Document provided")





            d2c_inputs = {
                "data": data,
                "project_id": project_id,
                "document_id": doc_id,
                "llm_model": "gpt-5.1"
            }
            flow_response = await self.task_manager.run_task(self.docToCardsFlow, d2c_inputs)
 

            d2c_model = {
                "project_id": self.km["TT_PROJECT_ID"],
                "flow_id": self.km["TT_FLOW_D2C"],
                "name": "D2C Workflow",
                "tasker_type": "workflow"
            }

            self.tc.trace_flow("D2C Flow", d2c_model, d2c_inputs, flow_response["outputs"], flow_response["steps"], {}, self.docToCardsFlow.state.state,  {})




            #flow_response = self.docToCardsFlow.run({
            #     "data": data,
            #     "project_id": project_id,
            #     "document_id": doc_id,
            #     "llm_model": "gpt-5.1"
            # })

            cards = flow_response["outputs"]["MergeCardsToTags|merge_cards_to_tags|merged_cards"]
            d2c_usage = flow_response["outputs"]["CollateAIUsage|collate_ai_usage|usage_model"]


            card_ids = [card["_id"] for card in cards]

            self.action_log.add_item("knowledge_indexing", project_id, "Adding knowledge as text directly to database", {"card_ids": card_ids}, d2c_usage)


            print("Adding Relevant Information to Blocks")

            a2p_inputs = {
                "cards": cards,
                "llm_model": "gpt-5.1",
                "llm_model_merge": "gpt-5.5",
                "project_id": project_id
            }

            flow_res = await self.task_manager.run_task(self.addToBlockFlow, a2p_inputs)

            #flow_res = addToPagesFlow.run(a2p_inputs)
            #print("Flow Res : ", flow_res)

            a2p_model = {
                "project_id": self.km["TT_PROJECT_ID"],
                "flow_id": self.km["TT_FLOW_A2B"],
                "name": "A2B Workflow",
                "tasker_type": "workflow"
            }

            self.tc.trace_flow("A2B Flow", a2p_model, a2p_inputs, flow_res["outputs"], flow_res["steps"], {}, self.addToBlockFlow.state.state,  {})


            merge_requests = flow_res["outputs"]["MergeBlocks|merge_blocks|merge_summary"]

            merged_blocks = flow_res["outputs"]["MergeBlocks|merge_blocks|merged_blocks"]

            usage_model = flow_response["outputs"]["CollateAIUsage|collate_ai_usage|usage_model"]

            self.action_log.add_item("block_merge", project_id, "Merging blocks into pages", {"merge_requests": merge_requests}, usage_model)


            return_doc = {
                "project_id":project_id,
                "title": title,
                "source": "db",   #db, file, cloud, web.
                "doc_id": str(created_document.inserted_id),
            }

            #print("merged_blocks ", merged_blocks)


        except Exception as e:
            print("Error adding data ", e)
            return {}, []



        return return_doc, merged_blocks



    # ---------------------------- Blocks --------------------------------------------

    async def add_block(self, project_id,  title, block_type, rules, context="", block_description = ""):

        try:

            # title = block_create.title
            # block_type = block_create.block_type
            # rules = block_create.rules
            # context = block_create.context
            # block_description = block_create.block_description

            #print("New Block ", title, block_type, rules, context, block_description)

            newBlock = {
                "project_id":project_id,
                "page_id":"",
                "title":title,
                "block_type":block_type,
                "position":0,
                "uid":"",
                "content":"",
                "connections":[],
                "tags":[],
                "cards":[]
            }
            created_block = await self.db.create_document("blocks", newBlock)

            newBlockRules = {
                "project_id": project_id,
                "title":title,
                "block_id":str(created_block.inserted_id),
                "rules":rules,
                "type":block_type,
                "instructions":rules,
                "context": context,
                "block_description": block_description,
            }

            created_rules = await self.db.create_document("block_rules", newBlockRules)

            newBlock["_id"] = str(created_block.inserted_id)


        except Exception as e:
            print("Error adding block ", e)
            return {}, "error"

        return newBlock


    async def load_block_meta(self, project_id, block_id):

        try:

            #print("Loading block meta ", project_id, block_id)

            cblock_meta = await self.db.load_document("block_rules", {"block_id":block_id})

            #print("Block ", cblock_meta)

            cblock_meta["_id"] = str(cblock_meta["_id"])

        except Exception as e:
            print("Error loading block meta ", e)
            return {}

        return cblock_meta


    async def index_block_data(self, project_id, block_id):

        try:

            print("Finding relevant pieces of information to add to the block")

            inputs = {
                "block_id": block_id,
                "llm_model": "gpt-5.1",
                "project_id": project_id
            }

            flow_res = await self.task_manager.run_task(self.dataToBlocksFlow, inputs)

            #flow_res = dataToBlocksFlow.run(inputs)


            ib_model = {
                "project_id": self.km["TT_PROJECT_ID"],
                "flow_id": self.km["TT_FLOW_IB"],
                "name": "IB Workflow",
                "tasker_type": "workflow"
            }

            self.tc.trace_flow("IB Flow", ib_model, inputs, flow_res["outputs"], flow_res["steps"], {}, self.dataToBlocksFlow.state.state,  {})



            merge_requests = flow_res["outputs"]["MergeBlocks|merge_blocks|merge_summary"]
            usage_model = flow_res["outputs"]["CollateAIUsage|collate_ai_usage|usage_model"]
            self.action_log.add_item("block_indexing", project_id, "Indexing block data", {"merge_requests": merge_requests}, usage_model)


            cblock = await self.db.load_document_id("blocks", block_id)

            cblock["_id"] = str(cblock["_id"])

        except Exception as e:

            print("Error indexing block data ", e)
            return {}, "error"

        return cblock, merge_requests



    async def delete_block(self, project_id, block_id):

        try:

            block_rules = await self.db.load_document("block_rules", {"block_id":block_id})

            await self.db.delete_document_id("block_rules",str(block_rules["_id"]))

            await self.db.delete_document_id("blocks", str(block_id))

            status = "Completed"

        except Exception as e:
            print("Error deleting block ", e)
            return "error"

        return status



    async def load_blocks(self, project_id):

        try:

            blocks = await self.db.load_documents("blocks", {"project_id":project_id})
            block_list = []
            
            for block in blocks:
                block["_id"] = str(block["_id"])

        except Exception as e:
            print("Error loading blocks ", e)
            return []
            
            
        return blocks



    async def load_block_id(self, block_id):

        try:

            cblock = await self.db.load_document_id("blocks", block_id)
            cblock["_id"] = str(cblock["_id"])

        except Exception as e:
            print("Error loading block ", e)
            return []
            
            
        return cblock


    
    async def update_block_content(self, project_id, block_id, text):

        try:

            #text  = chat_in.text

            cblock = await self.db.load_document_id("blocks", block_id)

            cblock["content"] = text

            await self.db.update_document_id("blocks", block_id, cblock)

            cblock["_id"] = str(cblock["_id"])

        except Exception as e:
            print("Error updating block content ", e)
            return {}, "error"

        return cblock



    async def update_block_rules(self, project_id, block_id, new_rules):

        try:

            #new_rules  = chat_in.new_rules

            #print("New rules ", project_id, block_id, new_rules)

            crules = await self.db.load_document("block_rules", {"block_id":block_id})

            #print("Current rules ", crules)

            crules["rules"] = new_rules
            await self.db.update_document_id("block_rules", str(crules["_id"]), crules)


            cblock = await self.db.load_document_id("blocks", block_id)
            content = cblock["content"]


            updated_content = update_block_new_rules(content, new_rules)

            cblock["content"] = updated_content
            await self.db.update_document_id("blocks", block_id, cblock)

        except Exception as e:
            print("Error updating block rules ", e)
            return {}, "error"

        return new_rules, updated_content



    async def retrieve_relevant(self, project_id, query):

        try:
            relevant = await retrieve_relevant_blocks(project_id, query)
       
        except Exception as e:
            print("Error retrieving relevant blocks ", e)
            return []
            
        return relevant



    async def chat_blocks(self, project_id, query, blocks, model=""):

        try:

            # query  = chat_in.query
            # blocks = chat_in.blocks
            # model  = chat_in.model
            

            #print("Chatting with blocks ", query, model, blocks)

            block_response = ""

            chat_inputs = {
                "project_id": project_id,
                "query": query,
                "blocks": blocks,
            }

            block_response = await self.task_manager.run_task(self.blockchatFlow, chat_inputs)

            #block_response = self.blockchatFlow.run(chat_inputs)

            answer = block_response["outputs"]["AnswerQuery|answer_query|answer"]
            block_chat_usage = block_response["outputs"]["AnswerQuery|answer_query|block_chat_usage"]

                
            task_id = self.action_log.add_blockchat_item(project_id, query, 'blockchat', answer, block_chat_usage)


            task_response = {
                "_id": str(task_id),
                "task": query,
                "skill": "blockchat",
                "response": answer,
                "keypoints": []
            }

        except Exception as e:
            print("Error chatting with blocks ", e)
            return {}, "error"

        return task_response




    async def answer_query(self, project_id, query, blocks=[], model=""):

        try:

            answer = await find_query_answer(project_id, query, blocks, model)

        except Exception as e:
            print("Error answering query ", e)
            return {}, "error"

        return answer



    async def get_chat_history(self, project_id):

        try:

            tasks = await self.db.load_documents("task", {"project_id": project_id})
            for task in tasks:
                task["_id"] = str(task["_id"])


        except Exception as e:
            print("Error getting agent runs ", e)
            return []

        return tasks




    #---------------------------------- Usage -------------------

    async def load_usage(self, project_id):

        try:

            usage = await self.db.load_document("cost", {"project_id":project_id})

            #print("Usage : ", usage)

            usage["_id"] = str(usage["_id"])

        except Exception as e:
            print("Error loading usage ", e)
            return {}

        return usage



    #---------------------------------- Usage -------------------

    async def load_logs(self, project_id):

        try:

            logs = await self.db.load_documents("action_log", {"project_id":project_id})

            #print("logs ", logs)

            for log in logs:
                log["_id"] = str(log["_id"])
                log["metadata"] = {}

        except Exception as e:
            print("Error loading logs ", e)
            return []

        return logs




if __name__ == "__main__":
    app = DoqletsApp()
    app.run()

