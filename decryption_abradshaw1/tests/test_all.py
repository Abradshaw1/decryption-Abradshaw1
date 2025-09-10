import pytest
import string
import math
from decryption_abradshaw1.utilities import TextProcessor
from decryption_abradshaw1.encryption import SubstitutionCipher
from decryption_abradshaw1.scoring_and_mcmc import MCMCDecryptor


# Test utilities.py
def test_clean_text_removes_non_alpha():
    """
    Test that TextProcessor.clean_text removes non-alphabetic characters
    and converts text to lowercase.
    """
    text = "Hello, World! 123"
    result = TextProcessor.clean_text(text)
    assert result == "hello world"


def test_clean_text_normalizes_spaces():
    """
    Test that TextProcessor.clean_text normalizes spaces and removes
    excess whitespace.
    """
    text = "Hello   World\n\tThis  is a test"
    result = TextProcessor.clean_text(text)
    assert result == "hello world this is a test"


# Test encryption.py
def test_generate_key_valid():
    """
    Test that SubstitutionCipher.generate_key creates a valid substitution
    key mapping all 26 letters of the alphabet.
    """
    cipher = SubstitutionCipher()
    cipher.generate_key()
    key = cipher.encryption_key
    assert len(key) == 26
    assert set(key.keys()) == set(string.ascii_lowercase)
    assert set(key.values()) == set(string.ascii_lowercase)


def test_encrypt_decrypt():
    """
    Test that SubstitutionCipher can encrypt and decrypt text correctly.
    """
    cipher = SubstitutionCipher()
    cipher.generate_key()
    text = "hello world"
    encrypted = cipher.encrypt(text)
    decrypted = cipher.decrypt(encrypted)
    assert decrypted == text


def test_encrypt_handles_spaces():
    """
    Test that SubstitutionCipher.encrypt preserves spaces in the input text.
    """
    cipher = SubstitutionCipher()
    cipher.generate_key()
    text = "hello world"
    encrypted = cipher.encrypt(text)
    assert " " in encrypted


# Test scoring_and_mcmc.py
def test_compute_score_valid():
    """
    Test that MCMCDecryptor.compute_score correctly calculates the score
    for a given decrypted text based on bigram frequencies.
    """
    bigram_frequencies = {
        ('h', 'e'): 10, ('e', 'l'): 20, ('l', 'l'): 30, ('l', 'o'): 40
    }
    decryptor = MCMCDecryptor(bigram_frequencies)
    decrypted_text = "hello"
    score = decryptor.compute_score(decrypted_text)
    assert score > 0


def test_compute_score_handles_zeros():
    """
    Test that MCMCDecryptor.compute_score handles bigrams with zero
    frequency gracefully using the fallback value.
    """
    bigram_frequencies = {('h', 'e'): 10, ('e', 'l'): 20}
    decryptor = MCMCDecryptor(bigram_frequencies)
    decrypted_text = "help"
    score = decryptor.compute_score(decrypted_text)
    assert score == pytest.approx(math.log(10) + math.log(20) + math.log(1))


def test_propose_new_key():
    """
    Test that MCMCDecryptor.propose_new_key generates a valid new key
    by swapping two random letters.
    """
    bigram_frequencies = {}
    decryptor = MCMCDecryptor(bigram_frequencies)
    initial_key = {char: char for char in string.ascii_lowercase}
    proposed_key = decryptor.propose_new_key(initial_key)
    assert proposed_key != initial_key
    assert len(proposed_key) == 26
    assert set(proposed_key.values()) == set(string.ascii_lowercase)


def test_run_mcmc_improves_score():
    """
    Test that MCMCDecryptor.run_mcmc improves the decryption score over
    multiple iterations.
    """
    bigram_frequencies = {
        ('h', 'e'): 100, ('e', 'l'): 200, ('l', 'l'): 300, ('l', 'o'): 400
    }
    decryptor = MCMCDecryptor(bigram_frequencies)
    initial_key = {char: char for char in string.ascii_lowercase}
    encrypted_text = "hello"
    best_key = decryptor.run_mcmc(
        initial_key, encrypted_text, iterations=100, scaling_param=1.0
    )
    decrypted = ''.join(best_key.get(c, c) for c in encrypted_text)
    assert decrypted == "hello"


# Integration Tests
def test_integration_clean_encrypt_decrypt():
    """
    Test the integration of TextProcessor and SubstitutionCipher to
    clean, encrypt, and decrypt text.
    """
    text = "this is a test"
    processor = TextProcessor()
    cleaned_text = processor.clean_text(text)

    cipher = SubstitutionCipher()
    cipher.generate_key()
    encrypted = cipher.encrypt(cleaned_text)
    decrypted = cipher.decrypt(encrypted)

    assert cleaned_text == decrypted


# Edge Cases
def test_empty_text():
    """
    Test that all modules handle empty text inputs correctly.
    """
    processor = TextProcessor()
    assert processor.clean_text("") == ""

    cipher = SubstitutionCipher()
    cipher.generate_key()
    assert cipher.encrypt("") == ""
    assert cipher.decrypt("") == ""
