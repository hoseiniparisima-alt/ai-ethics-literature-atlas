"""Step 4: embeddings with sentence-transformers, topics with BERTopic, topics over time."""
import numpy as np
import pandas as pd
from bertopic import BERTopic
from hdbscan import HDBSCAN
from sklearn.feature_extraction.text import CountVectorizer
from sentence_transformers import SentenceTransformer
from umap import UMAP

from config import DATA_CLEAN, EMBEDDING_MODEL, MIN_TOPIC_SIZE, OUTPUTS, SEED

df = pd.read_pickle(DATA_CLEAN / "papers_network.pkl")
docs = (df["title"] + ". " + df["abstract"]).tolist()

# Embeddings (saved, so you only compute them once)
emb_path = DATA_CLEAN / "embeddings.npy"
if emb_path.exists():
    embeddings = np.load(emb_path)
else:
    model = SentenceTransformer(EMBEDDING_MODEL)
    embeddings = model.encode(docs, show_progress_bar=True, batch_size=64)
    np.save(emb_path, embeddings)

# Fixed random_state makes the topics repeatable
umap_model = UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine", random_state=SEED)
hdbscan_model = HDBSCAN(min_cluster_size=MIN_TOPIC_SIZE, metric="euclidean", prediction_data=True)
# Without stop-word removal, topic names fill up with "the", "of", "and"
vectorizer = CountVectorizer(stop_words="english", ngram_range=(1, 2), min_df=5)
topic_model = BERTopic(
    embedding_model=EMBEDDING_MODEL,
    umap_model=umap_model,
    hdbscan_model=hdbscan_model,
    vectorizer_model=vectorizer,
    min_topic_size=MIN_TOPIC_SIZE,
    verbose=True,
)
topics, _ = topic_model.fit_transform(docs, embeddings)
df["topic"] = topics

info = topic_model.get_topic_info()          # topic -1 = papers that fit no topic
# Representative abstracts are left out of the shared file (publisher text)
info.drop(columns=["Representative_Docs"], errors="ignore").to_csv(OUTPUTS / "topic_info.csv", index=False)
print(info.head(20).to_string())

over_time = topic_model.topics_over_time(docs, df["year"].tolist())
over_time.to_csv(OUTPUTS / "topics_over_time.csv", index=False)

# 2D coordinates for the visual map (one point per paper)
coords = UMAP(n_neighbors=15, n_components=2, min_dist=0.1, metric="cosine",
              random_state=SEED).fit_transform(embeddings)
df["x"], df["y"] = coords[:, 0], coords[:, 1]

df.to_pickle(DATA_CLEAN / "papers_final.pkl")
topic_model.save(str(OUTPUTS / "bertopic_model"), serialization="safetensors",
                 save_ctfidf=True, save_embedding_model=EMBEDDING_MODEL)
