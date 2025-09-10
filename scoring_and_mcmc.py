import math
import random
# import string


class MCMCDecryptor:
    def __init__(self, bigram_frequencies: dict):
        """
        Initializes the MCMCDecryptor with precomputed logarithmic bigram
        frequencies.

        Args:
            bigram_frequencies (dict): A dictionary of bigram frequencies.
        """
        self.log_bigram_frequencies = {
            bigram: math.log(freq) for bigram,
            freq in bigram_frequencies.items()
        }
        self.log_bigram_frequencies[None] = math.log(1)
        self.best_key = None
        self.best_score = float('-inf')

    # @profile
    def compute_score(self, decrypted_text: str) -> float:
        """
        Computes the logarithmic score for the decrypted text.

        Args:
            decrypted_text (str): score based on bigram frequencies.

        Returns:
            float: The computed score.
        """
        score = 0
        for i in range(1, len(decrypted_text)):
            bigram = (decrypted_text[i - 1], decrypted_text[i])
            score += self.log_bigram_frequencies.get(
                bigram, self.log_bigram_frequencies[None]
            )
        return score

    # @profile
    def run_mcmc(
        self, initial_key: dict, encrypted_text: str, iterations: int,
        scaling_param: float = 1.0
    ) -> dict:
        """
        Runs the MCMC algorithm to find the best decryption key.

        Args:
            initial_key (dict): Initial decryption key.
            encrypted_text (str): The encrypted text to decrypt.
            iterations (int): Number of iterations for the MCMC algorithm.
            scaling_param (float): Scaling parameter for acceptance.

        Returns:
            dict: The best decryption key found.
        """
        current_key = initial_key
        current_decrypted = bytearray(
            ord(current_key.get(char, char)) for char in encrypted_text
        ).decode()
        current_score = self.compute_score(current_decrypted)

        for i in range(iterations):
            proposed_key = self.propose_new_key(current_key)
            proposed_decrypted = bytearray(
                ord(proposed_key.get(char, char)) for char in encrypted_text
            ).decode()
            proposed_score = self.compute_score(proposed_decrypted)

            acceptance_prob = min(
                1, math.exp(scaling_param * (proposed_score - current_score))
            )

            if random.uniform(0, 1) < acceptance_prob:
                current_key = proposed_key
                current_score = proposed_score

            if current_score > self.best_score:
                self.best_key = current_key
                self.best_score = current_score

            if i % 1000 == 0:
                print(f"Iteration {i}: Best score so far: {self.best_score}")

        return self.best_key

    # @profile
    def propose_new_key(self, current_key: dict) -> dict:
        """
        Proposes a new decryption key by swapping two random letters.

        Args:
            current_key (dict): The current decryption key.

        Returns:
            dict: A new decryption key with two letters swapped.
        """
        key_copy = current_key.copy()

        if len(key_copy) != 26:
            raise ValueError("The decryption key must map all 26 letters.")

        char1, char2 = random.sample(list(key_copy.keys()), 2)
        key_copy[char1], key_copy[char2] = key_copy[char2], key_copy[char1]
        return key_copy
