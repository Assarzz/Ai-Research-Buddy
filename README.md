
## Manual setup


To install python dependencies, run `pip install .` (you can also run it using python virtual environments to avoid global package download, to do that run `python -m venv NAME_OF_VIRTUAL_ENVIORNMENT`, and then run `./NAME_OF_VIRTUAL_ENVIORNMENT/Scripts/activate` on windows and `./NAME_OF_VIRTUAL_ENVIORNMENT/bin/activate` on linux or mac (if you are on a BSD based os the linux version should work))

To run the project, you need to run the svelte frontend on any port, and then run the flask api on the ip:port specified in frontend/vite.config.js, under server: proxy: '/api'. (default is localhost port 5000)

## To run the svelte frontend:
1. Cd into /frontend
2. run `npm run dev` or `npm run build`, depending on if it is for development (`dev`) or for deployment (`build`).

## To run the flask api
1. Cd into the root directory
2. run `python -m flask --app api.main run --port PORT`, but replace PORT with the desired port to run the api on (with default frontend configs requires port 5000).



# Complete Command line commands on linux
- Install ollama
- run `ollama pull qwen3-vl:2b-instruct-q8_0`
- run `pip install .` in project root
- run `python -m flask --app api.main run --port 5000`
- Install npm
- open new terminal
- run `cd frontend`
- run `npm install`
- run `npm run dev`

