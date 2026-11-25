"""Short, readable names for the BERTopic topics.

Written by hand after reading each topic's top words and a sample of its paper titles.
They only replace the long keyword names in tables and figures; the topic model and the
paper-to-topic assignments are unchanged. Re-running 04_topics.py with different settings
can renumber the topics, so check these names against outputs/topic_info.csv afterwards.
"""

TOPIC_LABELS = {
    -1: "Unassigned",
    0: "AI in education",
    1: "General AI ethics & responsible AI",
    2: "Algorithmic fairness & bias",
    3: "Healthcare & clinical AI",
    4: "Finance, credit & fraud",
    5: "Marketing & consumers",
    6: "Sustainability & energy",
    7: "Explainable AI",
    8: "Data governance & compliance",
    9: "Human rights & EU regulation",
    10: "Business strategy & adoption",
    11: "ChatGPT & chatbots",
    12: "Law & criminal justice",
    13: "Media & journalism",
    14: "Cybersecurity",
    15: "HR management",
    16: "Islamic ethics",
    17: "AI ethics in Africa",
    18: "Copyright & creative work",
    19: "India: responsible AI policy",
    20: "Research & academic publishing",
    21: "Risk management & regulation",
    22: "Corporate & managerial ethics",
    23: "Mental health",
    24: "Military & autonomous weapons",
    25: "Bibliometric studies",
    26: "Medical education",
    27: "Federated learning & privacy",
    28: "Public administration",
    29: "Libraries",
    30: "Recruitment & hiring",
    31: "Islamic & spiritual education",
    32: "Indonesia: AI law & ethics",
    33: "Supply chains",
    34: "Jobs & the workforce",
    35: "Leadership",
    36: "Christian & theological ethics",
    37: "AI ethics education & debates",
    38: "Gender & women",
    39: "Fake news detection",
}
