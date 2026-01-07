from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from collections import deque

app = FastAPI()

# ── Add CORS middleware 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],           
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],         
    allow_headers=["*"],                               
)


class Node(BaseModel):
    id: str
    model_config = {"extra": "allow"}  

class Edge(BaseModel):
    source: str
    target: str
    model_config = {"extra": "allow"}

class Pipeline(BaseModel):
    nodes: List[Node]
    edges: List[Edge]
    model_config = {"extra": "allow"}


@app.post("/pipelines/parse")
def parse_pipeline(pipeline: Pipeline):
    num_nodes = len(pipeline.nodes)
    num_edges = len(pipeline.edges)

    graph: Dict[str, list] = {node.id: [] for node in pipeline.nodes}
    in_degree: Dict[str, int] = {node.id: 0 for node in pipeline.nodes}

    for edge in pipeline.edges:
        src = edge.source
        tgt = edge.target
        if src in graph and tgt in graph:
            graph[src].append(tgt)
            in_degree[tgt] += 1

    # Kahn’s algorithm
    queue = deque([n for n in in_degree if in_degree[n] == 0])
    visited = 0

    while queue:
        current = queue.popleft()
        visited += 1
        for neighbor in graph.get(current, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    is_dag = visited == num_nodes

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": is_dag
    }