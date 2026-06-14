# NutriGEN 🥗
AI-powered food nutrition analyzer.
Upload a food photo → get calories, macros, weight, and health score instantly.

## Tech Stack
- Depth-Anything-V2 (computer vision)
- FastAPI backend
- Streamlit frontend  
- Neo4j knowledge graph (USDA data)
- Claude AI chat

## Run locally
```bash
pip install -r requirements.txt
uvicorn nutrigen_api:app --port 8080
streamlit run app.py
```
