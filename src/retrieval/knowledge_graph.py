from src.utils.logger import setup_logger

logger = setup_logger(__name__)

MAHABHARAT_KG = {
    "arjuna": {
        "identity": "Third Pandava prince, son of Kunti and Indra.",
        "role": "Greatest archer of his time, key warrior for the Pandavas.",
        "skills": ["Archery", "Celestial weapons (Gandiva)", "Focus"],
        "relationships": ["Krishna (Friend/Guide)", "Drona (Guru)", "Karna (Rival)", "Bhishma (Grandfather)"]
    },
    "krishna": {
        "identity": "Divine charioteer, avatar of Vishnu.",
        "role": "Guide to the Pandavas, strategist, and deliverer of the Bhagavad Gita.",
        "skills": ["Divine wisdom", "Diplomacy", "Sudarshana Chakra"],
        "relationships": ["Arjuna (Friend)", "Pandavas (Cousins/Proteges)", "Duryodhana (Adversary)"]
    },
    "karna": {
        "identity": "Son of Surya and Kunti, raised by a charioteer.",
        "role": "commander of the Kaurava army, known for his generosity (Dana).",
        "skills": ["Archery", "Bravery", "Invincible Kavacha-Kundala"],
        "relationships": ["Duryodhana (Best friend)", "Arjuna (Rival)", "Kunti (Secret mother)"]
    },
    "duryodhana": {
        "identity": "Eldest Kaurava, son of Dhritarashtra and Gandhari.",
        "role": "Main antagonist, king of Hastinapur.",
        "skills": ["Mace fighting", "Ambition"],
        "relationships": ["Karna (Friend)", "Pandavas (Enemies)", "Shakuni (Uncle/Advisor)"]
    },
    "bhishma": {
        "identity": "Grandfather of both Pandavas and Kauravas.",
        "role": "Commander of Kaurava army, protector of the throne.",
        "skills": ["Invincibility", "Vow of celibacy"],
        "relationships": ["Pandavas/Kauravas (Grandchildren)", "Dhritarashtra (Son-like)"]
    },
    "yudhishthira": {
        "identity": "Eldest Pandava, son of Dharma.",
        "role": "King of righteousness (Dharmaraja).",
        "skills": ["Truthfulness", "Spear fighting", "Wisdom"],
        "relationships": ["Pandavas (Brothers)", "Krishna (Guide)"]
    },
    "bhima": {
        "identity": "Second Pandava, son of Vayu.",
        "role": "Strongest warrior, known for his mace skills.",
        "skills": ["Physical strength", "Mace fighting"],
        "relationships": ["Pandavas (Brothers)", "Hidimba (Wife)"]
    }
}

class KnowledgeGraph:
    """Lightweight in-memory Knowledge Graph for Mahabharat entities."""
    
    def __init__(self):
        self.kg = MAHABHARAT_KG

    def query_entity(self, text: str) -> str:
        """Detects entities in text and returns their KG info if found."""
        detected_info = []
        text_lower = text.lower()
        
        for entity, info in self.kg.items():
            if entity in text_lower:
                info_str = f"ENTITY: {entity.capitalize()}\n"
                info_str += f"- Identity: {info['identity']}\n"
                info_str += f"- Role: {info['role']}\n"
                info_str += f"- Skills: {', '.join(info['skills'])}\n"
                info_str += f"- Key Relationships: {', '.join(info['relationships'])}\n"
                detected_info.append(info_str)
        
        return "\n".join(detected_info) if detected_info else ""
