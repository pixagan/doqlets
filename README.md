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

### LLM API

### MongoDB DB run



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




