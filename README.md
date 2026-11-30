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

| Section | Method | Route | What is does |
|---|---|---|---|

| Projects | | | |

| | GET | /api/projects | |
| | POST |  /api/projects | |
| | GET |  /api/projects/:project_id | |
| | DELETE |  /api/projects/:project_id | |

| Documents | | | |

| | GET |  /api/documents/:project_id | |
| | GET |  /api/documents/:project_id/:doc_id | |
| | DELETE |  /api/documents/:project_id/:doc_id | |
| | GET |  /api/documents/cards/:project_id/:doc_id | |
| | POST |  /api/documents/text/:project_id | |

| Blocks | | | |

| | POST |  /api/blocks/:project_id | |
| | GET |  /api/blocks/:project_id/:block_id | |
| | PUT |  /api/blocks/index/:project_id/:block_id | |
| | DELETE |  /api/blocks/:project_id/:block_id | |
| | GET |  /api/blocks/:project_id | |
| | PUT |  /api/blocks/update/markdown/:project_id/:block_id | |
| | PUT |  /api/blocks/update/rules/:project_id/:block_id | |
| | GET |  /api/blocks/chat/chat/:project_id | |
| | POST |  /api/blocks/chat/:project_id | |
| | POST |  /api/blocks/retrieve/:project_id | |
| | POST |  /api/asnwer/:project_id | |

| Other/ Config | | | |

| | GET /api/usage/:project_id | |
| | GET /api/logs/:project_id | |




