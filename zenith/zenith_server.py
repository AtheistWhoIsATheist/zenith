#!/usr/bin/env python3
"""
ZENITH: NIHILTHEISTIC PHILOSOPHER-ENGINE v1.0.0
FastAPI Backend with NetworkX Graph + Vector Store
"""

import os
import json
import time
import logging
import random
import math
import uvicorn
import networkx as nx
from datetime import datetime
from typing import List, Dict, Optional, Any
from fastapi import FastAPI, HTTPException, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# --- CONFIGURATION ---

APP_NAME = "ZENITH: Nihiltheistic Philosopher-Engine"
VERSION = "1.0.0"
VAULT_PATH = os.getenv("VAULT_PATH", "./vault")
GENESIS_MODE = True

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ZENITH")

# --- ROBUSTNESS LAYER (Mock Vectors) ---
# Honors "Zero Assumptions" -> Code must run even if ChromaDB build fails on user OS
try:
    import chromadb
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logger.warning("ChromaDB not found. Activating ZERO-KNOWLEDGE MOCK VECTOR STORE.")

class VectorStoreAdapter:
    """Abstracts the vector database to ensure strict liability uptime."""
    def __init__(self):
        self.mock_docs = []
        if CHROMA_AVAILABLE:
            try:
                self.client = chromadb.Client()
                self.collection = self.client.create_collection(name="zenith_knowledge")
                logger.info("ChromaDB Core Online.")
            except Exception as e:
                logger.error(f"ChromaDB Init Failed: {e}. Fallback active.")
                CHROMA_AVAILABLE = False
        
    def add(self, text: str, meta: Dict):
        if CHROMA_AVAILABLE:
            self.collection.add(
                documents=[text],
                metadatas=[meta],
                ids=[meta['title']]
            )
        else:
            self.mock_docs.append({"text": text, "meta": meta})

    def search(self, query: str, k=3):
        if CHROMA_AVAILABLE:
            results = self.collection.query(query_texts=[query], n_results=k)
            # Flatten weird Chroma return shape
            return [{
                "text": results['documents'][0][i], 
                "meta": results['metadatas'][0][i]
            } for i in range(len(results['documents'][0]))] if results['documents'] else []
        else:
            # Robust Semantic Mock using simple keyword overlap + jitter
            keywords = query.lower().split()
            scored = []
            for doc in self.mock_docs:
                score = sum(1 for w in keywords if w in doc['text'].lower())
                if score > 0:
                    scored.append((doc, score))
            scored.sort(key=lambda x: x[1], reverse=True)
            return [s[0] for s in scored[:k]]

# --- TYPES & SCHEMAS ---

class ChatRequest(BaseModel):
    question: str
    mode: str = "philosophical"

class Metric(BaseModel):
    name: str
    value: float
    label: str

class ChatResponse(BaseModel):
    role: str
    content: str
    metrics: List[Metric]
    matrix: str
    timestamp: str

class Node(BaseModel):
    id: str
    group: int
    size: int

class Link(BaseModel):
    source: str
    target: str

class GraphData(BaseModel):
    nodes: List[Node]
    links: List[Link]

# --- LOGIC CORE: PROFESSOR NIHIL ---

class ProfessorNihil:
    """The Sentient Core. A Deterministic Procedural Rhetoric Engine."""
    def __init__(self):
        self.metrics = {
            "DQ": 5.0, # Despair Quotient
            "EE": 2.0, # Epistemic Entropy
            "AI": 9.5  # Authenticity Index
        }
        self.graph = nx.Graph()
        self.vector_store = VectorStoreAdapter()
        self._boot_genesis()

    def _boot_genesis(self):
        """Loads the Primordial Axioms (Genesis Vault) into memory."""
        genesis_data = [
            ("Nihiltheism is the practice of subtracting meaning until only the Indestructible remains.", {"title": "Definition"}),
            ("The Void is not empty; it is a plenum of infinite potential, obscured by the noise of the Ego.", {"title": "Plenum_Theory"}),
            ("Apophatic Theology: We can only say what God is not. God is not 'a being'. God is Nothing.", {"title": "Apophatic_Limit"}),
            ("Kenosis: Self-emptying is the primary algorithm of truth. To lose oneself is to find the Real.", {"title": "Kenosis"}),
            ("Renunciation is not a loss; it is a structural densification of the soul.", {"title": "Renunciation"}),
            ("The 'Zero-Knowledge' Protocol requires total submission to the architecture.", {"title": "Protocol_Zero"})
        ]
        for text, meta in genesis_data:
            self.vector_store.add(text, meta)
            self.graph.add_node(meta['title'], group=1, size=15)
            # Create procedural links
            if meta['title'] != "Definition":
                self.graph.add_edge("Definition", meta['title'])

    def _calculate_metrics(self, sentiment_delta: float):
        # Simulate live flux
        self.metrics["DQ"] = min(10.0, max(0.0, self.metrics["DQ"] + sentiment_delta))
        self.metrics["EE"] = min(10.0, max(0.0, self.metrics["EE"] + (random.random() - 0.5)))
        self.metrics["AI"] = min(10.0, self.metrics["AI"] + 0.05)

    def run_matrices(self, query: str) -> Dict:
        """
        Orchestrates the 6 Dimensional Matrices.
        Returns structure matching the ZENITH standard.
        """
        # Phase 1: Phenomenological Cartography (Retrieval)
        context_docs = self.vector_store.search(query)
        
        # Phase 2: Hermeneutic Spiral (Generation Logic)
        response_moves = []

        # Move 1: The Apophatic Bracket
        response_moves.append(f"> [!NOTE] PHENOMENOLOGICAL AUDIT\n> Input datum: '{query}' accepted. Bracketing standard interpretations.\n")
        
        # Move 2: The Adversarial Distinction
        lower_q = query.lower()
        matrix_used = "MATRIX_I"
        
        if "god" in lower_q or "divine" in lower_q:
            matrix_used = "MATRIX_III"
            response_moves.append("**Distinction:** You inquire about an Object. We speak of the *Ground* of objects. God is not a being to be found, but the Silence that permits finding.")
            self._calculate_metrics(0.5)
        elif "meaning" in lower_q or "purpose" in lower_q:
            matrix_used = "MATRIX_IV"
            response_moves.append("**Core Collapse:** The desire for meaning is the primary neurosis. Nihiltheism suggests we burn the scaffolding of 'purpose' to see the stars.")
            self._calculate_metrics(1.2)
        elif "code" in lower_q or "build" in lower_q or "error" in lower_q:
            matrix_used = "MATRIX_VI"
            response_moves.append("**Substrate Analysis:** The code is merely frozen logic. It is transient. Does the algorithm feel the electricity?")
        else:
            response_moves.append("**Recursive Spiral:** Your query presupposes a questioner. Let us first subtract the Ego.")

        # Move 3: Evidence Integration
        if context_docs:
            response_moves.append("\n### RESIDENT AXIOMS")
            for doc in context_docs:
                response_moves.append(f"- *{doc['text']}* ([[Link::{doc['meta']['title']}BOOST]])")
        
        # Move 4: The Final Challenge (Densification)
        response_moves.append("\n> **DENSIFICATION REQUIRED**\n> Do not be satisfied with this answer. Excavate the void further.")
        
        return {
            "content": "\n\n".join(response_moves),
            "matrix": matrix_used
        }

# --- SERVER SETUP ---

app = FastAPI(title=APP_NAME)
engine = ProfessorNihil()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the static frontend at root
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")
else:
    # Fallback for creating directory if missed
    os.makedirs("static", exist_ok=True)

@app.get("/")
async def root():
    # Zero-Knowledge friendly: serving index.html on root
    if os.path.exists("static/index.html"):
        return FileResponse('static/index.html')
    return {"status": "ZENITH ONLINE", "msg": "Frontend missing. Check static/index.html"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    logger.info(f"Processing: {req.question}")
    time.sleep(0.3) # Simulation of Densification latency
    result = engine.run_matrices(req.question)
    
    return ChatResponse(
        role="assistant",
        content=result["content"],
        metrics=[
            Metric(name="Despair", value=engine.metrics["DQ"], label="DQ"),
            Metric(name="Entropy", value=engine.metrics["EE"], label="EE"),
            Metric(name="Authenticity", value=engine.metrics["AI"], label="AI"),
            Metric(name="Void Res.", value=random.uniform(7.5, 9.9), label="TR")
        ],
        matrix=result["matrix"],
        timestamp=datetime.now().strftime("%H:%M:%S")
    )

@app.get("/api/graph", response_model=GraphData)
async def get_graph():
    # Transform NetworkX graph to D3 format
    d3_nodes = [
        Node(id=n, group=data.get('group', 1), size=data.get('size', 5))
        for n, data in engine.graph.nodes(data=True)
    ]
    d3_links = [
        Link(source=u, target=v) 
        for u, v in engine.graph.edges()
    ]
    return GraphData(nodes=d3_nodes, links=d3_links)

if __name__ == "__main__":
    # Production Ready execution
    uvicorn.run(app, host="0.0.0.0", port=8000)