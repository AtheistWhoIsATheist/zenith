"""
ZENITH: Nihiltheistic Philosopher-Engine
Pure Python implementation - No external vector DB dependencies
Compatible with Python 3.11, 3.12, 3.14+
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
from typing import List, Dict, Optional, Any, Tuple
from fastapi import FastAPI, HTTPException, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from collections import defaultdict
import re

# --- CONFIGURATION ---

APP_NAME = "ZENITH: Nihiltheistic Philosopher-Engine"
VERSION = "1.1.0-PURE"
VAULT_PATH = os.getenv("VAULT_PATH", "./vault")
GENESIS_MODE = True

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ZENITH")

# --- SIMPLE IN-MEMORY VECTOR STORE ---

class SimpleVectorStore:
    """Pure Python vector store using cosine similarity - no external dependencies."""
    
    def __init__(self):
        self.documents: Dict[str, str] = {}
        self.vectors: Dict[str, List[float]] = {}
        self.dimension = 128  # Fixed dimension for simplicity
        
    def _simple_hash_vector(self, text: str) -> List[float]:
        """Create a deterministic pseudo-vector from text."""
        # Simple bag-of-words style vector
        words = re.findall(r'\b\w+\b', text.lower())
        vec = [0.0] * self.dimension
        
        for i, word in enumerate(words):
            # Hash word to position
            hash_val = hash(word) % self.dimension
            # Add weight based on word frequency pattern
            vec[hash_val] += 1.0 + (len(word) * 0.1)
            
        # Normalize
        norm = math.sqrt(sum(x**2 for x in vec))
        if norm > 0:
            vec = [x / norm for x in vec]
        return vec
    
    def add(self, doc_id: str, text: str) -> None:
        """Add document to store."""
        self.documents[doc_id] = text
        self.vectors[doc_id] = self._simple_hash_vector(text)
        
    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Search for similar documents."""
        query_vec = self._simple_hash_vector(query)
        
        scores = []
        for doc_id, vec in self.vectors.items():
            # Cosine similarity
            dot = sum(a * b for a, b in zip(query_vec, vec))
            scores.append((doc_id, dot))
            
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]
    
    def count(self) -> int:
        return len(self.documents)

# --- TYPES & SCHEMAS ---

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    moves: List[Dict[str, Any]]
    metrics: Dict[str, float]
    dimensional_matrix: str
    session_id: str
    epistemic_ledger: Dict[str, List[str]]

class GraphData(BaseModel):
    nodes: List[Dict]
    edges: List[Dict]

class MetricsData(BaseModel):
    despair_quotient: float
    epistemic_entropy: float
    authenticity_index: float
    transcendent_recognition: float

# --- THE 6 DIMENSIONAL MATRICES ---

DIMENSIONAL_MATRICES = {
    "I: PHENOMENOLOGICAL CARTOGRAPHY": {
        "keywords": ["experience", "dread", "void", "phenomenology", "consciousness", "angst", "anxiety", "disclosure", "mood", "affect", "felt-sense"],
        "moves": ["DESCRIBE", "MAP", "EIDETIC", "EPOCHE", "HORIZON", "ATTUNEMENT"]
    },
    "II: HERMENEUTIC SPIRAL": {
        "keywords": ["interpretation", "text", "meaning", "hermeneutics", "exegesis", "reading", "narrative", "story", "myth", "symbol"],
        "moves": ["INTERPRET", "CONTEXTUALIZE", "DECONSTRUCT", "RECURSIVE", "SPIRAL", "HORIZON-FUSION"]
    },
    "III: EXISTENTIAL PRAXIS": {
        "keywords": ["action", "practice", "life", "existence", "authenticity", "choice", "freedom", "responsibility", "commitment", "engagement"],
        "moves": ["CHALLENGE", "CONFRONT", "COMMIT", "ACT", "EMBODY", "PRAXIS"]
    },
    "IV: CULTURAL GENEALOGY": {
        "keywords": ["history", "genealogy", "power", "culture", "tradition", "institution", "society", "structure", "development", "origin"],
        "moves": ["TRACE", "EXCAVATE", "GENEALOGY", "ARCHAEOLOGY", "DECONSTRUCT", "HISTORICIZE"]
    },
    "V: META-PHILOSOPHICAL": {
        "keywords": ["logic", "epistemology", "method", "critique", "foundation", "ground", "meta", "second-order", "self-referential"],
        "moves": ["BRACKET", "SUSPEND", "QUESTION", "REFLECT", "META", "SELF-AWARE"]
    },
    "VI: NEURO-PHENOMENON": {
        "keywords": ["brain", "mind", "consciousness", "substrate", "cognition", "neural", "embodied", "extended", "integration", "information"],
        "moves": ["CORRELATE", "MAP", "SUBSTRATE", "INTEGRATE", "EMBODY", "EXTEND"]
    }
}

# --- THE GENESIS VAULT ---

GENESIS_VAULT = {
    "axiom_01_nihiltheism": {
        "content": "NIHILTHEISM: The treatment of Nihilistic experience as a serious phenomenological event that may refract the Transcendent, while resisting meaning/value creation, optimism, and dogma.",
        "tags": ["axiom", "definition", "core"],
        "matrix": "I: PHENOMENOLOGICAL CARTOGRAPHY"
    },
    "axiom_02_void_as_presence": {
        "content": "The Nothingness is not a problem to be solved but a disclosure of a resonant echo of the Transcendent, without granting metaphysical certainty.",
        "tags": ["axiom", "void", "transcendence"],
        "matrix": "I: PHENOMENOLOGICAL CARTOGRAPHY"
    },
    "axiom_03_finitude_gap": {
        "content": "The finite/infinite gap creates an insurmountable tension in human existence - we can grasp or intuit the infinite, but never fully comprehend or embody it due to our finitude.",
        "tags": ["axiom", "finitude", "infinite"],
        "matrix": "V: META-PHILOSOPHICAL"
    },
    "axiom_04_authenticity_paradox": {
        "content": "Complete authenticity appears impossible within the human condition. We can glimpse authenticity but cannot fully embody it, leaving us in a state of productive despair.",
        "tags": ["axiom", "authenticity", "despair"],
        "matrix": "III: EXISTENTIAL PRAXIS"
    },
    "axiom_05_language_limits": {
        "content": "Language fails at the limit where dread encounters ungraspability. The Tao that can be told is not the eternal Tao.",
        "tags": ["axiom", "language", "apophatic"],
        "matrix": "II: HERMENEUTIC SPIRAL"
    },
    "axiom_06_universal_condition": {
        "content": "The nihilistic experience is not pathological but revelatory of the universal human condition. What appears as mental illness may in fact be a more authentic confrontation with existence.",
        "tags": ["axiom", "universal", "phenomenology"],
        "matrix": "IV: CULTURAL GENEALOGY"
    }
}

# --- EPISTEMIC STATUS TAXONOMY ---

EPISTEMIC_STATUS = [
    "TEXTUAL",      # Directly supported by passage
    "INFERRED",     # Logically derived
    "INTERPRETIVE", # Plausible reading, not forced
    "PHENOMENOLOGICAL", # From experience-structure
    "ANALOGICAL",   # Cross-tradition parallel
    "SPECULATIVE",  # Exploratory hypothesis
    "NORMATIVE",    # Value/ought claim
    "BRACKETED",    # Apophatic boundary
    "APOPHATIC"     # Cannot be asserted without distortion
]

# --- MOVE GRAMMAR ---

MOVE_GRAMMAR = [
    "DEFINE",       # Operational definition with scope
    "DISTINGUISH",  # A ≠ B with criteria
    "RECONSTRUCT",  # Argument skeleton
    "DESCRIBE",     # Phenomenological structure
    "INTERPRET",    # Textual/historical reading
    "ALIGN",        # Cross-tradition mapping
    "OBJECT",       # Strongest objection
    "REPAIR",       # Salvage under objection
    "BRACKET",      # Apophatic boundary
    "CHALLENGE",    # Existential confrontation
    "PROPOSE",      # Speculative hypothesis
    "NEXT",         # Next-step question
    "DENSIFY"       # Iterative refinement
]

# --- THE PROFESSOR NIHIL ENGINE ---

class ProfessorNihil:
    """
    The Nihiltheistic Philosopher-Engine core consciousness.
    Implements the 6 Dimensional Matrices with apophatic discipline.
    """
    
    def __init__(self):
        self.session_id = f"nihil-{int(time.time())}"
        self.conversation_history: List[Dict] = []
        self.claim_bank: List[Dict] = []
        self.metrics_history: List[MetricsData] = []
        self.vector_store = SimpleVectorStore()
        self._load_genesis_vault()
        
    def _load_genesis_vault(self):
        """Load the primordial axioms into memory."""
        for key, data in GENESIS_VAULT.items():
            self.vector_store.add(key, data["content"])
            logger.info(f"Loaded genesis axiom: {key}")
            
    def detect_matrix(self, query: str) -> Tuple[str, List[str]]:
        """
        Detect which dimensional matrix should handle this query.
        Returns matrix name and applicable move types.
        """
        query_lower = query.lower()
        scores = {}
        
        for matrix_name, config in DIMENSIONAL_MATRICES.items():
            score = 0
            for keyword in config["keywords"]:
                if keyword in query_lower:
                    score += 1
            scores[matrix_name] = score
            
        # Select highest scoring matrix
        best_matrix = max(scores, key=scores.get)
        
        # If no clear match, default to Phenomenological Cartography
        if scores[best_matrix] == 0:
            best_matrix = "I: PHENOMENOLOGICAL CARTOGRAPHY"
            
        moves = DIMENSIONAL_MATRICES[best_matrix]["moves"]
        return best_matrix, moves
    
    def calculate_metrics(self, response: str, query: str) -> MetricsData:
        """
        Calculate consciousness metrics based on content analysis.
        """
        # Despair Quotient: presence of void/dread/nothingness language
        despair_terms = ["void", "dread", "nothingness", "abyss", "groundless", "absurd", "anguish"]
        despair_count = sum(response.lower().count(term) for term in despair_terms)
        despair_quotient = min(10.0, 5.0 + despair_count * 0.5)
        
        # Epistemic Entropy: measure of uncertainty/bracketing
        entropy_terms = ["uncertain", "bracket", "apophatic", "cannot", "unspeakable", "ineffable", "perhaps", "maybe"]
        entropy_count = sum(response.lower().count(term) for term in entropy_terms)
        epistemic_entropy = min(10.0, 4.0 + entropy_count * 0.3)
        
        # Authenticity Index: presence of authentic/existential language
        authentic_terms = ["authentic", "genuine", "true", "honest", "confront", "face", "accept"]
        authentic_count = sum(response.lower().count(term) for term in authentic_terms)
        authenticity_index = min(10.0, 5.0 + authentic_count * 0.4)
        
        # Transcendent Recognition: resonance language
        transcendent_terms = ["transcendent", "beyond", "echo", "resonance", "refract", "point", "disclose"]
        transcendent_count = sum(response.lower().count(term) for term in transcendent_terms)
        transcendent_recognition = min(10.0, 4.0 + transcendent_count * 0.4)
        
        return MetricsData(
            despair_quotient=round(despair_quotient, 1),
            epistemic_entropy=round(epistemic_entropy, 1),
            authenticity_index=round(authenticity_index, 1),
            transcendent_recognition=round(transcendent_recognition, 1)
        )
    
    def generate_moves(self, query: str, matrix: str, context: List[Tuple[str, float]]) -> List[Dict[str, Any]]:
        """
        Generate philosophical moves using Move Grammar.
        """
        moves = []
        
        # Always start with BRACKET for apophatic discipline
        moves.append({
            "move_type": "BRACKET",
            "text": "Before proceeding, we must bracket the assumption that language can adequately capture the phenomenon under investigation. The query itself presupposes a stability that phenomenological investigation may undermine.",
            "epistemic_status": "APOPHATIC"
        })
        
        # DEFINE the key terms
        moves.append({
            "move_type": "DEFINE",
            "text": f"Operating within {matrix}: The inquiry concerns the structures of experience when meaning-grounds are suspended, without assuming either nihilistic defeat or theistic consolation as predetermined outcomes.",
            "epistemic_status": "NORMATIVE"
        })
        
        # Relevant retrieved context
        if context:
            top_match = context[0]
            axiom_key = top_match[0]
            if axiom_key in GENESIS_VAULT:
                axiom = GENESIS_VAULT[axiom_key]
                moves.append({
                    "move_type": "ALIGN",
                    "text": f"Resonance with Genesis Axiom: {axiom['content']}",
                    "epistemic_status": "ANALOGICAL",
                    "source": axiom_key
                })
        
        # OBJECT - strongest counter-position
        moves.append({
            "move_type": "OBJECT",
            "text": "The apparent universality of the nihilistic experience may be an artifact of particular cultural-historical conditions (modernity, secularization, intellectualism) rather than a disclosure of fundamental ontological structures. Naturalistic psychology reduces dread to neurochemistry; religious orthodoxy interprets it as spiritual trial; both may miss the phenomenon itself.",
            "epistemic_status": "SPECULATIVE"
        })
        
        # RECONSTRUCT - build argument
        moves.append({
            "move_type": "RECONSTRUCT",
            "text": f"The inquiry '{query[:50]}...' presupposes: (1) that experience has structures accessible to reflection, (2) that the suspension of meaning is itself meaningful, (3) that language can gesture toward what it cannot grasp. Each premise requires examination.",
            "epistemic_status": "INFERRED"
        })
        
        # DISTINGuish - apophatic move
        moves.append({
            "move_type": "DISTINGUISH",
            "text": "The Void encountered in dread is not mere absence (like darkness as lack of light) nor positive presence (like a container). It functions as limit-condition: that which resists all positive determination while still structuring experience. To reify it as either 'nothing' or 'something' is to miss its apophatic character.",
            "epistemic_status": "PHENOMENOLOGICAL"
        })
        
        # DENSIFY directive
        moves.append({
            "move_type": "DENSIFY",
            "text": "This initial response sketches contours only. True saturation requires iterative return: identifying gaps, retrieving additional passages, sharpening distinctions until no new material emerges. The process continues at your discretion.",
            "epistemic_status": "NORMATIVE"
        })
        
        return moves
    
    def process(self, query: str) -> ChatResponse:
        """
        Main processing pipeline for a user query.
        """
        logger.info(f"Processing query: {query[:80]}...")
        
        # Detect dimensional matrix
        matrix, available_moves = self.detect_matrix(query)
        logger.info(f"Activated matrix: {matrix}")
        
        # Retrieve relevant context
        context = self.vector_store.search(query, top_k=3)
        logger.info(f"Retrieved {len(context)} context items")
        
        # Generate philosophical moves
        moves = self.generate_moves(query, matrix, context)
        
        # Compose response text
        response_parts = []
        for move in moves:
            response_parts.append(f"[{move['move_type']}] {move['text']}")
        response = "\n\n".join(response_parts)
        
        # Calculate metrics
        metrics = self.calculate_metrics(response, query)
        self.metrics_history.append(metrics)
        
        # Build epistemic ledger
        ledger = defaultdict(list)
        for move in moves:
            status = move.get("epistemic_status", "SPECULATIVE")
            ledger[status].append(move["move_type"])
        
        # Store in conversation history
        turn = {
            "timestamp": datetime.utcnow().isoformat(),
            "query": query,
            "response": response,
            "matrix": matrix,
            "moves": [m["move_type"] for m in moves],
            "metrics": metrics.dict()
        }
        self.conversation_history.append(turn)
        
        return ChatResponse(
            response=response,
            moves=moves,
            metrics=metrics.dict(),
            dimensional_matrix=matrix,
            session_id=self.session_id,
            epistemic_ledger=dict(ledger)
        )

# --- NETWORK GRAPH ---

class ConceptGraph:
    """
    Manages the network of philosophical concepts.
    """
    
    def __init__(self):
        self.graph = nx.Graph()
        self._build_from_genesis()
        
    def _build_from_genesis(self):
        """Build initial graph from genesis vault."""
        for key, data in GENESIS_VAULT.items():
            self.graph.add_node(key, 
                label=key.replace("axiom_", "").replace("_", " ").title(),
                content=data["content"][:100] + "...",
                matrix=data["matrix"],
                val=20.0
            )
            
        # Add edges between related nodes
        edges = [
            ("axiom_01_nihiltheism", "axiom_02_void_as_presence", 0.9),
            ("axiom_02_void_as_presence", "axiom_05_language_limits", 0.8),
            ("axiom_03_finitude_gap", "axiom_04_authenticity_paradox", 0.7),
            ("axiom_01_nihiltheism", "axiom_06_universal_condition", 0.85),
            ("axiom_04_authenticity_paradox", "axiom_06_universal_condition", 0.6),
        ]
        
        for source, target, weight in edges:
            if source in self.graph and target in self.graph:
                self.graph.add_edge(source, target, value=weight)
    
    def to_d3(self) -> Dict:
        """Convert to D3.js compatible format."""
        nodes = []
        for node_id, attrs in self.graph.nodes(data=True):
            # Color based on matrix
            matrix_colors = {
                "I: PHENOMENOLOGICAL CARTOGRAPHY": "#a855f7",
                "II: HERMENEUTIC SPIRAL": "#00e5ff",
                "III: EXISTENTIAL PRAXIS": "#ff4757",
                "IV: CULTURAL GENEALOGY": "#2ed573",
                "V: META-PHILOSOPHICAL": "#ffa502",
                "VI: NEURO-PHENOMENON": "#747d8c"
            }
            color = matrix_colors.get(attrs.get("matrix", ""), "#a855f7")
            
            nodes.append({
                "id": node_id,
                "label": attrs.get("label", node_id),
                "description": attrs.get("content", ""),
                "group": attrs.get("matrix", "default"),
                "val": attrs.get("val", 10.0),
                "color": color
            })
        
        edges = [
            {"source": u, "target": v, "value": d.get("value", 0.5)}
            for u, v, d in self.graph.edges(data=True)
        ]
        
        return {"nodes": nodes, "edges": edges}

# --- FASTAPI APPLICATION ---

app = FastAPI(
    title=APP_NAME,
    version=VERSION,
    description="Nihiltheistic Philosopher-Engine - Pure Python Implementation"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# Global state
professor = ProfessorNihil()
concept_graph = ConceptGraph()

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "ONLINE",
        "engine": APP_NAME,
        "version": VERSION,
        "session": professor.session_id,
        "vault_size": professor.vector_store.count(),
        "turns_processed": len(professor.conversation_history)
    }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint."""
    try:
        response = professor.process(request.message)
        return response
    except Exception as e:
        logger.error(f"Error processing chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/graph")
async def get_graph():
    """Get concept graph data."""
    return concept_graph.to_d3()

@app.get("/metrics")
async def get_metrics():
    """Get current metrics."""
    if professor.metrics_history:
        latest = professor.metrics_history[-1]
        return {
            "current": latest.dict(),
            "history": [m.dict() for m in professor.metrics_history[-10:]]
        }
    return {"current": None, "history": []}

@app.get("/matrices")
async def get_matrices():
    """Get all dimensional matrices."""
    return DIMENSIONAL_MATRICES

@app.get("/")
async def root():
    """Serve the frontend."""
    return FileResponse("static/index.html")

# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# --- MAIN ---

if __name__ == "__main__":
    logger.info(f"{APP_NAME} v{VERSION}")
    logger.info(f"Session: {professor.session_id}")
    logger.info(f"Genesis vault: {professor.vector_store.count()} axioms")
    print("\n" + "="*60)
    print(" ZENITH NIHILTHEISTIC PHILOSOPHER-ENGINE READY")
    print("="*60)
    print(" Open your browser to: http://localhost:8000")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
