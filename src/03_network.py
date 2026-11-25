"""Step 3: citation network with networkx.

Nodes = papers in the cleaned set. Edge A -> B = A cites B (both in the set).
"""
import json

import networkx as nx
import pandas as pd

from config import DATA_CLEAN, OUTPUTS, SEED

df = pd.read_pickle(DATA_CLEAN / "papers.pkl")
ids = set(df["id"])

G = nx.DiGraph()
for r in df.itertuples():
    G.add_node(r.id, title=r.title, year=r.year)
for r in df.itertuples():
    for ref in r.references:
        if ref in ids and ref != r.id:
            G.add_edge(r.id, ref)

print(f"{G.number_of_nodes()} papers, {G.number_of_edges()} citation links inside the set")

# Centrality
in_deg = dict(G.in_degree())                       # times cited within this field
pagerank = nx.pagerank(G)
U = G.to_undirected()
# betweenness is slow on big graphs; k = sample of nodes, seeded so results repeat
betweenness = nx.betweenness_centrality(U, k=min(500, len(U)), seed=SEED)

# Communities on the largest connected part of the network
giant = U.subgraph(max(nx.connected_components(U), key=len)).copy()
communities = nx.community.louvain_communities(giant, seed=SEED)
community_of = {n: i for i, c in enumerate(sorted(communities, key=len, reverse=True)) for n in c}
modularity = nx.community.modularity(giant, communities)

df["cited_in_set"] = df["id"].map(in_deg).fillna(0).astype(int)
df["pagerank"] = df["id"].map(pagerank)
df["betweenness"] = df["id"].map(betweenness)
df["community"] = df["id"].map(community_of).fillna(-1).astype(int)   # -1 = not in largest part
df.to_pickle(DATA_CLEAN / "papers_network.pkl")

stats = {
    "papers": G.number_of_nodes(),
    "citation_links": G.number_of_edges(),
    "papers_in_largest_component": giant.number_of_nodes(),
    "communities": len(communities),
    "modularity": round(modularity, 3),
}
with open(OUTPUTS / "network_stats.json", "w") as f:
    json.dump(stats, f, indent=2)
print(json.dumps(stats, indent=2))
print("\nMost cited inside the field:")
print(df.nlargest(10, "cited_in_set")[["title", "year", "cited_in_set"]].to_string(index=False))
