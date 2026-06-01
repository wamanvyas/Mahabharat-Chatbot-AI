"""
Lightweight query expansion module.
Generates 2–3 query variations using keyword synonyms and rephrasing
to improve retrieval breadth — without making an expensive LLM call.
"""

import re

from src.utils.logger import setup_logger

logger = setup_logger(__name__)

# Domain-specific synonym map for Mahabharat
SYNONYM_MAP: dict[str, list[str]] = {
    "arjuna": ["partha", "dhananjaya", "vijaya", "gudakesha"],
    "krishna": ["vasudeva", "govinda", "keshava", "madhava"],
    "bhima": ["bhimasena", "vrikodara"],
    "yudhishthira": ["dharmaraja", "ajatashatru"],
    "draupadi": ["panchali", "krishnaa", "yajnaseni"],
    "karna": ["radheya", "vasusena", "suryaputra"],
    "duryodhana": ["suyodhana", "dhritarashtra's son"],
    "war": ["battle", "kurukshetra", "conflict", "fight"],
    "dharma": ["righteousness", "duty", "moral law"],
    "weapon": ["astra", "shastra", "divine weapon"],
    "kingdom": ["rajya", "empire", "throne"],
    "exile": ["vanvas", "banishment", "forest exile"],
    "dice": ["gambling", "dice game", "dyuta"],
    "guru": ["teacher", "acharya", "mentor"],
    "drona": ["dronacharya", "guru drona"],
    "bhishma": ["devavrata", "gangaputra", "pitamaha"],
}


def expand_query(query: str) -> list[str]:
    """
    Expands a single user query into multiple semantically related queries.

    Strategy:
    1. Original query (always included).
    2. Synonym-replaced variant.
    3. Keyword-focused variant (key nouns extracted).

    Args:
        query: Original user query.

    Returns:
        List of 2–3 query strings (including original).
    """
    queries = [query]
    query_lower = query.lower()

    # --- Strategy 1: Synonym replacement ---
    synonym_query = query_lower
    for term, synonyms in SYNONYM_MAP.items():
        if term in query_lower:
            # Replace with first synonym for a variant
            synonym_query = synonym_query.replace(term, synonyms[0], 1)
        else:
            # Check if any synonym is in query → replace with canonical
            for syn in synonyms:
                if syn in query_lower:
                    synonym_query = synonym_query.replace(syn, term, 1)
                    break

    if synonym_query != query_lower:
        queries.append(synonym_query)

    # --- Strategy 2: Add contextual framing ---
    # Wrap with Mahabharat-specific context
    contextual = f"In the Mahabharat epic, {query_lower}"
    queries.append(contextual)

    logger.info(f"Expanded '{query}' into {len(queries)} variants")
    return queries
