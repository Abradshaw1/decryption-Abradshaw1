import re


class TextProcessor:
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Cleans input text by converting to lowercase, removing non-alphabetic
        characters, and normalizing spaces.

        Args:
            text (str): The input text to be cleaned.

        Returns:
            str: The cleaned text with only lowercase alphabetic characters
                 and single spaces.
        """
        cleaned = re.sub(r'[^a-z\s]', '', text.lower())
        return re.sub(r'\s+', ' ', cleaned).strip()
