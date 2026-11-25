# AI Ethics Literature Atlas: citation network and topic map

This project maps the structure and growth of the AI ethics research literature. It uses **6,121 papers from OpenAlex (2010–2025)**, a citation network built with networkx, and topic modelling with sentence-transformers and BERTopic. The outputs (`nodes.csv`, `edges.csv`, `topics.json`) are ready for an interactive visualisation.

**Tools:** Python · pandas · networkx · sentence-transformers · BERTopic (UMAP + HDBSCAN) · scikit-learn · Matplotlib · OpenAlex API

## Question
How is the AI ethics literature organised, which papers hold it together, and which topics have grown fastest?

## Data
- **Source:** the [OpenAlex](https://openalex.org) API, which is open and free.
- **Search:** journal articles with an abstract whose title or abstract mentions *"AI ethics"*, *"ethics of artificial intelligence"*, *"responsible AI"*, *"AI fairness"* or *"algorithmic fairness"*. The exact filter is in [`src/config.py`](src/config.py).
- **Years:** 2010–2025, complete years only.
- **Downloaded:** 25 November 2026.
- **Volume:** 6,486 records were downloaded, and 6,121 remain after cleaning. The cleaning steps removed:

  | Step | Removed |
  |---|---|
  | duplicate titles (e.g. a preprint and its journal version) | 117 |
  | non-English records | 154 |
  | abstracts under 50 words | 94 |

  Each step's count is in `outputs/cleaning_log.json`.

## Results

| | |
|---|---|
| Papers | 6,121 (136 in 2020 → 3,462 in 2025, about 25× growth) |
| Citation links inside the set | 4,958 |
| Largest connected component | 2,274 papers (37%) |
| Louvain communities (largest component) | 22, with modularity 0.578 |
| Topics (BERTopic) | 40, plus 24% of papers with no clear topic |
| Largest topics | AI in education (1,105), general AI ethics & responsible AI (601), algorithmic fairness & bias (411), healthcare (393), finance (322) |
| Fastest-growing topic | **AI in education**: 6.5% of papers in 2020–23 → 23.5% in 2025 |

![Topic share change](outputs/figures/topic_share_change.png)

**What the map shows.**

- **The field has moved from principles to applications.** In 2019–2022, general AI-ethics and algorithmic-fairness papers made up roughly 35–45% of each year's output. By 2025 they made up just over 10% (7.0% and 3.6%). Domain papers took over, above all **education**, which became the largest topic after 2023 and now accounts for almost a quarter of new papers. Marketing, finance and sustainability grew too.
- **A few early papers hold the network together.** The most cited papers inside the set are:
  - Hagendorff, *The Ethics of AI Ethics* (2020): 250 in-set citations;
  - Morley et al., *From What to How* (2019): 119;
  - the *AI Fairness 360* toolkit paper (2019): 105.

  These guideline reviews and toolkits sit at the centre of the citation network.
- **Citation communities and text topics only partly agree** (normalised mutual information 0.25). The fairness community is 61% fairness-topic papers, and the main education community is 83% education papers. Several other communities mix topics, because papers cite across application areas.

| Growth of the six largest topics | Topic map (papers placed by abstract similarity) |
|---|---|
| ![Topic growth](outputs/figures/topic_growth.png) | ![Topic map](outputs/figures/topic_map.png) |

![Papers per year](outputs/figures/papers_per_year.png)

## Method
1. `01_fetch_openalex.py` downloads the records year by year using page-number paging, which needs no API key.
2. `02_clean.py` rebuilds the abstracts and then cleans the records:
   - removes duplicate IDs and duplicate titles;
   - keeps English records only;
   - keeps abstracts of 50 or more words.
3. `03_network.py` builds a directed citation graph within the set. It computes in-set citations, PageRank and betweenness (from a seeded sample), and finds Louvain communities on the largest component.
4. `04_topics.py` embeds each paper with `all-MiniLM-L6-v2`, then fits BERTopic (UMAP + HDBSCAN with a fixed seed, and English stop words removed). It also computes topics over time and 2D map coordinates.
5. `05_export_and_plot.py` writes `nodes.csv`, `edges.csv`, `topics.json` and the figures.
6. `06_summary.py` computes the numbers above and saves them to `outputs/summary.json`. Growth is measured as each topic's **share** of a period's papers, because the field itself grew 25-fold.

Topic names were written by hand in [`src/topic_labels.py`](src/topic_labels.py), after reading each topic's top words and a sample of its titles. They do not change the model.

## Outputs for visualisation
| File | Contents |
|---|---|
| `outputs/nodes.csv` | one row per paper: title, year, venue, authors, citation counts, PageRank, betweenness, community, topic, map x/y |
| `outputs/edges.csv` | citing paper → cited paper (both in the set) |
| `outputs/topics.json` | topic label, keywords, size, papers per year |
| `outputs/summary.json` | all headline numbers |

## Limitations
- Only citations between papers in this set are counted. Most references point outside it, which is why only 37% of papers are in the largest component.
- A keyword search misses papers that use other words, and OpenAlex metadata has gaps. Before 2018 the search finds very few papers, because these phrases only became common later.
- The 2025 surge, especially in education, partly reflects how widely the phrase "responsible AI" is now used, and how journals are indexed. It is not purely a change in research interest.
- OpenAlex's language field is imperfect, so a few Malay and Indonesian titles remain.
- Topic labels are a human reading of keyword lists, and 24% of papers have no clear topic.

## Run
```bash
pip install -r requirements.txt
cd src
python 01_fetch_openalex.py && python 02_clean.py && python 03_network.py
python 04_topics.py && python 05_export_and_plot.py && python 06_summary.py
```
Optional: set `OPENALEX_MAILTO` (your email) or `OPENALEX_API_KEY` as environment variables for faster OpenAlex access. Neither is required. The raw data (`data/`) is not committed and is recreated by step 1.
