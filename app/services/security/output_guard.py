import re


class OutputGuard:

    BLOCK_PATTERNS = [

        r"api[_\s]?key",

        r"password",

        r"secret",

        r"system\s+prompt",

        r"internal\s+instruction"
    ]

    @classmethod
    def sanitize_output(
        cls,
        text: str
    ) -> str:

        cleaned = text

        for pattern in cls.BLOCK_PATTERNS:

            cleaned = re.sub(
                pattern,
                "[REDACTED]",
                cleaned,
                flags=re.IGNORECASE
            )

        return cleaned
    
    
    