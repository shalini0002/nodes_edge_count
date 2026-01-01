from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from collections import defaultdict

app = FastAPI()

# Add CORS middleware to allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Default React port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Node(BaseModel):
    id: str
    type: str
    data: Dict[str, Any]
    position: Dict[str, float]

class Edge(BaseModel):
    id: str
    source: str
    target: str
    sourceHandle: Optional[str] = None
    targetHandle: Optional[str] = None

class PipelineData(BaseModel):
    nodes: List[Node]
    edges: List[Edge]

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
async def parse_pipeline(pipeline: PipelineData):
    try:
        nodes = pipeline.nodes
        edges = pipeline.edges

        # Check if the graph is a DAG
        is_dag = is_dag_algorithm(nodes, edges)

        return {
            "num_nodes": len(nodes),
            "num_edges": len(edges),
            "is_dag": is_dag
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

def is_dag_algorithm(nodes, edges):
    """
    Check if the given graph is a Directed Acyclic Graph (DAG)
    using topological sort (Kahn's algorithm)
    """
    # Create adjacency list and in-degree count
    graph = defaultdict(list)
    in_degree = {node.id: 0 for node in nodes}
    
    # Build the graph and in-degree count
    for edge in edges:
        source = edge.source
        target = edge.target
        graph[source].append(target)
        in_degree[target] = in_degree.get(target, 0) + 1
    
    # Find all nodes with no incoming edges
    queue = [node.id for node in nodes if in_degree[node.id] == 0]
    count = 0
    topo_order = []
    
    while queue:
        u = queue.pop(0)
        topo_order.append(u)
        
        for v in graph[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)
        
        count += 1
    
    # If count is not equal to number of nodes, there is a cycle
    return count == len(nodes)
