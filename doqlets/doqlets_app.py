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


from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from dotenv import load_dotenv, find_dotenv
load_dotenv()




import json



from doqlets.doqlets_core import Doqlets


class ProjectCreate(BaseModel):
    name: str

class ChatInput(BaseModel):
    query: str

class DataInput(BaseModel):
    title: str
    data: str

class PageCreate(BaseModel):
    title: str
    description: str
    pageRules: str

class SearchInput(BaseModel):
    query: str

class AgentInput(BaseModel):
    skill: str
    task: str
    llm_model: str

class BlockCreate(BaseModel):
    title: str
    block_type: str
    block_description: str
    rules: str
    context: str

class BlockChatInput(BaseModel):
    query: str
    model: str
    blocks: list
   


class BlockUpdateRules(BaseModel):
    new_rules: str


class BlockUpdateManual(BaseModel):
    text: str


class BlockRetrieveInput(BaseModel):
    query: str


class DoqletsApp:

    def __init__(self):



        self.api =  FastAPI(
                                title="Doqlets API for App",
                                description="The API for the Doqlets App",
                                version="1.0.0"
                            )

        self.api.add_middleware(
                                    CORSMiddleware,
                                    allow_origins=["http://localhost:3070"],  # Add your React app's URL here
                                    allow_credentials=True,
                                    allow_methods=["*"],  # Allows all methods
                                    allow_headers=["*"],  # Allows all headers
                                )


        self.doqlets = Doqlets()


        self.setup_routes()




    def setup_routes(self):

        @self.api.get("/")
        async def welcome():
            return {"message": "Welcome to Doqlets API"}


        @self.api.get("/api/projects")
        async def load_projects():

            projects = await self.doqlets.load_projects()

            return {"projects": projects}


        @self.api.post("/api/projects")
        async def create_project(project_create:ProjectCreate):

            name = project_create.name

            new_project = await self.doqlets.create_project(name)

            return {"project": new_project}


        @self.api.get("/api/projects/{project_id}")
        async def load_projects_id(project_id: str):


            cproject = await self.doqlets.load_projects_id(project_id)


            return {"project": cproject}


        @self.api.delete("/api/projects/{project_id}")
        async def delete_project_id(project_id: str):

            status = await self.doqlets.delete_project_id(project_id)


            return {"deleted": status}


    #--------------------Documents -------------------------------------------------

        @self.api.get("/api/documents/{project_id}")
        async def load_documents(project_id: str):

            documents = await self.doqlets.load_documents(project_id)


            return {"documents": documents}



        @self.api.get("/api/documents/{project_id}/{doc_id}")
        async def load_document(project_id: str, doc_id: str):

            document = await self.doqlets.load_document(project_id, doc_id)


            return {"document": document}



        @self.api.delete("/api/documents/{project_id}/{doc_id}")
        async def delete_document(project_id: str, doc_id: str):

            status = await self.doqlets.delete_document(project_id, doc_id)


            return {"deleted": status}


        @self.api.get("/api/documents/cards/{project_id}/{doc_id}")
        async def load_document_cards(project_id: str, doc_id: str):

            cards, page_model = await self.doqlets.load_document_cards(project_id, doc_id)


            return {"cards": cards, "page_model": page_model}



        @self.api.post("/api/documents/text/{project_id}")
        async def add_document(project_id: str, data_in:DataInput):


            data  = data_in.data
            title = data_in.title

            return_doc, merged_blocks = await self.doqlets.add_document(project_id, data, title)

            return {"document": return_doc, "merge_requests": merged_blocks}



        # ---------------------------- Blocks --------------------------------------------

        @self.api.post("/api/blocks/{project_id}")
        async def add_block(project_id: str, block_create:BlockCreate):

            title = block_create.title
            block_type = block_create.block_type
            rules = block_create.rules
            context = block_create.context
            block_description = block_create.block_description

            newBlock = await self.doqlets.add_block(project_id, title, block_type, rules, context, block_description)


            return {"block": newBlock}



        @self.api.get("/api/blocks/{project_id}/{block_id}")
        async def load_block_meta(project_id: str, block_id: str):

            cblock_meta = await self.doqlets.load_block_meta(project_id, block_id)

            return {"block": cblock_meta}


        @self.api.put("/api/blocks/index/{project_id}/{block_id}")
        async def index_block_data(project_id: str, block_id: str):

            cblock, merge_requests = await self.doqlets.index_block_data(project_id, block_id)


            return {"block": cblock, "merge_requests": merge_requests}



        @self.api.delete("/api/blocks/{project_id}/{block_id}")
        async def delete_block(project_id: str, block_id: str):

            status = await self.doqlets.delete_block(project_id, block_id)

            return {"status":status}




        @self.api.get("/api/blocks/{project_id}")
        async def load_blocks(project_id: str):

            blocks = await self.doqlets.load_blocks(project_id)

            return {"blocks": blocks}


        
        @self.api.put("/api/blocks/update/markdown/{project_id}/{block_id}")
        async def update_block_content(project_id: str, block_id: str, chat_in:BlockUpdateManual):


            text  = chat_in.text

            cblock = await self.doqlets.update_block_content(project_id, block_id, text)


            return {"block": cblock}



        @self.api.put("/api/blocks/update/rules/{project_id}/{block_id}")
        async def update_block_rules(project_id: str, block_id: str, chat_in:BlockUpdateRules):


            new_rules  = chat_in.new_rules

            new_rules, updated_content = await self.doqlets.update_block_rules(project_id, block_id, new_rules)

            return {"updatedRules": new_rules, "updated_content": updated_content}



        @self.api.post("/api/blocks/chat/{project_id}")
        async def chat_blocks(project_id: str, chat_in:BlockChatInput):


            query  = chat_in.query
            blocks = chat_in.blocks
            model  = chat_in.model

            task_response = await self.doqlets.chat_blocks(project_id, query, blocks, model)

            return {"task_response": task_response}



        @self.api.post("/api/blocks/retrieve/{project_id}")
        async def retrieve_relevant(project_id: str, chat_in:BlockRetrieveInput):

            query = chat_in.query

            relevant = await self.doqlets.retrieve_relevant(project_id, query)

            return {"relevant_blocks": relevant}




        @self.api.post("/api/answer/{project_id}")
        async def answer_query(project_id: str, chat_in:BlockChatInput):

            query  = chat_in.query
            blocks = chat_in.blocks
            model  = chat_in.model

            answer = await self.doqlets.answer_query(project_id, query, blocks, model)

            return {"answer": answer}


 
        @self.api.get("/api/blocks/chat/history/{project_id}")
        async def get_chat_history(project_id: str):

            tasks = await self.doqlets.get_chat_history(project_id)

            # tasks = self.db.load_documents("task", {"project_id": project_id})
            # for task in tasks:
            #     task["_id"] = str(task["_id"])
            return {"tasks": tasks}



        #---------------------------------- Usage -------------------

        @self.api.get("/api/usage/{project_id}")
        async def load_usage(project_id: str):

            usage = await self.doqlets.load_usage(project_id)

            return {"usage": usage}



        #---------------------------------- Usage -------------------


        @self.api.get("/api/logs/{project_id}")
        async def load_logs(project_id: str):

            logs = await self.doqlets.load_logs(project_id)


            return {"logs": logs}



    def run(self):
        uvicorn.run(self.api, host="0.0.0.0", port=6070)


if __name__ == "__main__":
    app = DoqletsApp()
    app.run()




