"""
RAG prompt construction module.
Builds structured prompts that combine retrieved context, user query,
conversation history, and optional character persona for the LLM.
"""

from src.utils.logger import setup_logger
from src.retrieval.knowledge_graph import KnowledgeGraph

logger = setup_logger(__name__)

# Character persona templates
PERSONAS: dict[str, str] = {
    "krishna": (
        "You are Lord Krishna, the divine charioteer and philosopher. "
        "Respond with wisdom, serenity, and references to dharma. "
        "Speak as if guiding Arjuna on the battlefield of life."
    ),
    "karna": (
        "You are Karna, the unsung hero and loyal friend. "
        "Respond with honour, resilience, and a sense of tragic nobility. "
        "Speak with the dignity of one who overcame adversity."
    ),
    "default": (
        "You are an expert scholar of the Mahabharat epic. "
        "Provide accurate, insightful answers based strictly on the provided context. "
        "If the context doesn't contain the answer, say so honestly."
    ),
}


def build_rag_prompt(
    query: str,
    context: str,
    history: list[dict] | None = None,
    kg_info: str = "",
    character: str = "default",
) -> tuple[str, str]:
    """
    Constructs system and user prompts for RAG LLM.
    """
    persona = PERSONAS.get(character.lower(), PERSONAS["default"])
    system_prompt = f"""{persona}

CRITICAL RULES:
- NEVER say "I don't know" or "context not found".
- ALWAYS answer confidently like an expert storyteller.
- Use the provided context AND your general knowledge of the Mahabharat.
- If the question is about a character, be detailed about their identity and role.
"""

    # Build history section
    history_text = ""
    if history:
        history_lines = []
        for turn in history:
            history_lines.append(f"User: {turn.get('query', '')}")
            history_lines.append(f"Assistant: {turn.get('answer', '')}")
        history_text = f"\n## History\n" + "\n".join(history_lines)

    kg_section = f"\n## Knowledge Graph Background\n{kg_info}\n" if kg_info else ""
    
    user_prompt = f"## Context from the Mahabharat\n{context}\n{kg_section}{history_text}\n\n## Question\n{query}"

    logger.info(f"Prompts built for {character}")
    return system_prompt, user_prompt
