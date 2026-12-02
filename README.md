# Doqlets - Intelligence Memory Layer for your Agents

#### Turn your documents into living intelligence, create blocks on specific questions, instructions that keep getting updated. Agents can use the blocks to answer questions.

Built on the Laeyerz Library (https://github.com/pixagan/laeyerz)


## License
This version of doqlets is available at the Apache 2.0 license.


## Installing Doqlets

### Dependencies
Doqlets is is built on the Laeyerz library (graph based workflow builder).Laeyerz has only basic python dependencies and can be downloaded from git.

It uses a Mongo db to store blocks and OpenAI's LLM for LLM calls (more coming soom). ( An Sqlite option will be available soon)

It also uses ChromaDB as a vector store.
Below are quick links to installation instructions for all of these.

| Dependency | Installation Reference | 
|---|---|
| Laeyerz | https://laeyerz.com/docs/getting-started |
| OpenAI SDK | https://developers.openai.com/api/reference/python |
| Mongo DB | https://www.mongodb.com/try/download/community |
| Chroma DB | https://docs.trychroma.com/docs/overview/getting-started |

#### Checkout the Dependencies.md file for how to install dependencies


### Download and Install

#### Clone Repo
git clone https://github.com/pixagan/doqlets.git

#### Install

```python
cd doqlets

git install -e .
```

### Running Server (check API guide below for routes)
```python
python DoqletsApp.py
```


## Config For App
#### Add a .env in the doqlets/doqlets folder (location might change). 
Parameters to be included in your .env

| .env Parameter | Value | 
|---|---|
| OPENAI_API_KEY | your-openai-api-key |
| MONGO_URI | path to you mongodb server |
| MONGO_DB | Mongo database name on server |
| CHROMA_PATH |  path to chroma data store |
| FILE_STORE | path to a file store where copies of files can be stored instead of on DB (upcoming) |


### Use in script (locally not server)

## How it works
Adding documents/information.

```python
from doqlets.doqlets_core import Doqlets
```

### Create a Doqlets instance
```python
doq = Doqlets()
```

### Create a Project
```python
new_project = await doq.create_project("Example Customer Conversations")
```

### Create Blocks
Block Spec - 
    - What the Block Does 
    - What is the format of the Block (table, keypoints)

```python
new_block1 = await doq.add_block(project_id, "Conversation Keypoints for ABCAI customers", "table", "A table of Conversation Keypoints for ABCAI customers")
```


### Add Document to Projects

```python
document1_title = "Conversation 1 — Customer: FinEdge"
document1_text = """Conversation 1 — Customer: FinEdge
Customer: We've been using ABCAI for our financial research team. The responses are generally good, but searching across multiple documents is quite slow.

Support: How long does it typically take to get a response?

Customer: Around 20–30 seconds. Also, the answers sometimes lack source citations, making it difficult to verify financial information.

Support: Thanks for the feedback. We'll share both issues with our engineering team.
    """
    
returned_doc, merged_blocks = await doq.add_document(project_id, document1_text, document1_title)
```


### Chat with your blocks

```python
chat_response = await doq.chat_blocks(project_id, "What is the key issue the customer is facing?", blocks)
print("Chat Response : ", chat_response)
```


### To Deplot Doqlets as a Server
#### Navigate to the doqlets/doqlets folder and run the doqlets_app.py
```bash
python doqlets_app.py
```

The routes exposed by the server are shown below.

## API Guide

| Section | Method | Route | What it does |
|---|---|---|---|
| Projects | | | |
| | GET | `/api/projects` | List projects |
| | POST | `/api/projects` | Create a project |
| | GET | `/api/projects/:project_id` | Load one project |
| | DELETE | `/api/projects/:project_id` | Delete a project |
| Documents | | | |
| | GET | `/api/documents/:project_id` | List documents in a project |
| | GET | `/api/documents/:project_id/:doc_id` | Load one document |
| | DELETE | `/api/documents/:project_id/:doc_id` | Delete a document |
| | GET | `/api/documents/cards/:project_id/:doc_id` | Load a document's cards |
| | POST | `/api/documents/text/:project_id` | Add a text document |
| Blocks | | | |
| | POST | `/api/blocks/:project_id` | Create a block |
| | GET | `/api/blocks/:project_id` | List blocks in a project |
| | GET | `/api/blocks/:project_id/:block_id` | Load one block |
| | PUT | `/api/blocks/index/:project_id/:block_id` | Index a block |
| | DELETE | `/api/blocks/:project_id/:block_id` | Delete a block |
| | PUT | `/api/blocks/update/markdown/:project_id/:block_id` | Update block markdown |
| | PUT | `/api/blocks/update/rules/:project_id/:block_id` | Update block rules |
| | GET | `/api/blocks/chat/history/:project_id` | Load chat history |
| | POST | `/api/blocks/chat/:project_id` | Chat with blocks |
| | POST | `/api/blocks/retrieve/:project_id` | Retrieve relevant blocks |
| | POST | `/api/answer/:project_id` | Answer a query from blocks |
| Other | | | |
| | GET | `/api/usage/:project_id` | Load project usage |
| | GET | `/api/logs/:project_id` | Load project logs |




