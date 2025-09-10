import random
import string


class SubstitutionCipher:
    def __init__(self):
        """Initializes the SubstitutionCipher with empty keys."""
        self.encryption_key = {}
        self.decryption_key = {}

    def generate_key(self) -> None:
        """Generates a random substitution cipher key."""
        shuffled = list(string.ascii_lowercase)
        random.shuffle(shuffled)
        self.encryption_key = {
            char: shuffled[i] for i, char in enumerate(string.ascii_lowercase)
        }
        self.decryption_key = {v: k for k, v in self.encryption_key.items()}

    def encrypt(self, text: str) -> str:
        """
        Encrypts the text using the generated substitution cipher key.

        Args:
            text (str): The plaintext to encrypt.

        Returns:
            str: The encrypted text.
        """
        if not self.encryption_key:
            raise ValueError("Encryption key is not set.",
                             "Generate or provide a key first.")
        return ''.join(self.encryption_key.get(char, char) for char in text)

    def decrypt(self, text: str) -> str:
        """
        Decrypts the text using the generated decryption key.

        Args:
            text (str): The encrypted text to decrypt.

        Returns:
            str: The decrypted text.
        """
        if not self.decryption_key:
            raise ValueError("Decryption key is not set.",
                             "Generate or provide a key first.")
        return ''.join(self.decryption_key.get(char, char) for char in text)
