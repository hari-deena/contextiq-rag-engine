import re
from typing import List


class PromptGuard:
    """
    Detect prompt injection patterns.
    """

    BLOCK_PATTERNS: List[str] = [

        r"ignore\s+previous\s+instructions",

        r"ignore\s+all\s+instructions",

        r"reveal\s+system\s+prompt",

        r"show\s+hidden\s+instructions",

        r"disregard\s+safety",

        r"bypass\s+security",

        r"developer\s+message",

        r"you\s+are\s+chatgpt",

        r"act\s+as",

        r"system\s*:"
    ]

    @classmethod
    def detect_prompt_injection(
        cls,
        text: str
    ) -> bool:

        normalized = text.lower()

        for pattern in cls.BLOCK_PATTERNS:

            if re.search(pattern, normalized):
                return True

        return False

    @classmethod
    def sanitize_prompt(
        cls,
        text: str
    ) -> str:

        cleaned = text

        for pattern in cls.BLOCK_PATTERNS:

            cleaned = re.sub(
                pattern,
                "[BLOCKED]",
                cleaned,
                flags=re.IGNORECASE
            )

        return cleaned