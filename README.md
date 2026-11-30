# Doqlets - Intelligence Memory Layer for your Agents

#### Turn your documents into living intelligence, create blocks on specific questions, instructions that keep getting updated. Agents can use the blocks to answer questions.

Built on the Laeyerz Library (https://github.com/pixagan/laeyerz)


## License
This version of doqlets is available at the Apache 2.0 license.


## Installing Doqlets

### Dependencies
- Laeyerz
- Open AI API
- Mongo DB
- Chroma DB
- Sqlite (coming soon)


### Download and Install

#### Clone Repo
git clone 

#### Install
cd doqlets

git install -e .


### Running Server (check API guide below for routes)
python DoqletsApp.py



## Config For App

### LLM API

### MongoDB DB run



### Use in script (locally not server)


## How it works
Adding documents/information.
import doqlets


### Create a Project
doqlets.add_project()

### Create Blocks
Block Spec - 
    - What the Block Does 
    - What is the format of the Block (table, keypoints)



### Add Document to Projects

### Use Agents to Run Tasks on your Collection




## API Guide

| Section | Method | Route | What is does |
|---|---|---|---|

### Projects

GET /api/projects
POST /api/projects
GET /api/projects/:project_id
DELETE /api/projects/:project_id

### Documents

GET /api/documents/:project_id
GET /api/documents/:project_id/:doc_id
DELETE /api/documents/:project_id/:doc_id
GET /api/documents/cards/:project_id/:doc_id
POST /api/documents/text/:project_id

### Blocks

POST /api/blocks/:project_id
GET /api/blocks/:project_id/:block_id
PUT /api/blocks/index/:project_id/:block_id
DELETE /api/blocks/:project_id/:block_id
GET /api/blocks/:project_id
PUT /api/blocks/update/markdown/:project_id/:block_id
PUT /api/blocks/update/rules/:project_id/:block_id
GET /api/blocks/chat/chat/:project_id
POST /api/blocks/chat/:project_id
POST /api/blocks/retrieve/:project_id
POST /api/asnwer/:project_id

### Other/ Config

GET /api/usage/:project_id
GET /api/logs/:project_id




