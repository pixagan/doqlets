## Installing Dependencies for Doqlets

## Laeyerz
Available at https://github.com/pixagan/laeyerz

git clone https://github.com/pixagan/laeyerz.git
cd laeyerz
pip install -r requirements.txt
     or 
pip install -e .

## OpenAI SDK

pip install openai


## Chroma DB (for future releases with Vector Store)

pip install chromadb



## MongoDB
You can use a cloud hosted version on MongoDB atlas and connect by providing the URI as part of the API keys

To use locally
You will need to install the Community edition of MongoDB
https://www.mongodb.com/try/download/community 
 

Once MongoDB is installed locally you can start a server with files stored at a specified location using the command

<path_to_mongo_db_executable> --directorydb --dbpath <path to database> --port <port to start db on>

Typically default port for mongo is 27017

Install locally. Once you start a MongoDB server, you can point doqlets to the db using a .env parameter as follows

MONGO_URL = "mongodb://localhost:<port>"
MONGO_DB = doqlets (or whatever db name you choose to use) 