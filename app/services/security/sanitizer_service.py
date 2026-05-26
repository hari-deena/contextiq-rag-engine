import re


class SanitizerService:
    """
    Input sanitization service.
    """

    @staticmethod
    def sanitize_text(text: str) -> str:

        if not text:
            return ""

        # Remove control characters
        text = re.sub(
            r'[\x00-\x08\x0B\x0C\x0E-\x1F]',
            '',
            text
        )

        # Remove zero-width chars
        text = re.sub(
            r'[\u200B-\u200D\uFEFF]',
            '',
            text
        )

        # Normalize whitespace
        text = re.sub(r'\r\n', '\n', text)

        text = re.sub(r'\n{3,}', '\n\n', text)

        text = re.sub(r'[ \t]+', ' ', text)

        return text.strip()