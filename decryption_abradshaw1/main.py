# main.py
import sys
from utilities import TextProcessor
from encryption import SubstitutionCipher
from scoring_and_mcmc import MCMCDecryptor
import string
from collections import Counter
import os


# @profile
def main():
    """
    Main function to perform text encryption, decryption, and MCMC decryption.

    Returns:
        None
    """
    # Parse command-line arguments
    if len(sys.argv) < 2:
        print("Usage: python main.py",
              "<reference_text.txt> [encrypted_text.txt]")
        print("Example: python main.py data/alice_reference_text.txt",
              "data/some_text_encrypted.txt")
        return

    reference_file = sys.argv[1]
    encrypted_file = sys.argv[2] if len(sys.argv) > 2 else None

    # Step 1: Load and clean the reference text
    print("=== Step 1: Load and Clean Reference Text ===")
    try:
        if not os.path.isfile(reference_file):
            raise FileNotFoundError(
                f"Reference file '{reference_file}' not found.",
                "Please ensure the file exists and provide the correct path."
            )
        with open(reference_file, 'r') as f:
            reference_text = f.read()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Hint: Ensure the reference file path starts with",
              "'data/' if using the default structure.")
        return

    processor = TextProcessor()
    cleaned_reference = processor.clean_text(reference_text)
    print("Cleaned reference text",
          f"(first 100 chars): {cleaned_reference[:100]}")

    if not encrypted_file:
        # Encrypt a section of the reference text
        print("\n=== Step 2: Encrypt a Section of the Reference Text ===")
        cipher = SubstitutionCipher()
        cipher.generate_key()
        encrypted_text = cipher.encrypt(cleaned_reference[:500])

        with open('encrypted_text.txt', 'w') as f:
            f.write(encrypted_text)
        print(f"Encrypted text (first 100 chars): {encrypted_text[:100]}")
        encrypted_file = 'encrypted_text.txt'
    else:
        # Load existing encrypted text
        print("\n=== Step 2: Load Encrypted Text ===")
        with open(encrypted_file, 'r') as f:
            encrypted_text = f.read()
        print("Loaded encrypted text (first 100 chars):",
              f"{encrypted_text[:100]}")

    # Step 3: Compute Bigram Frequencies
    print("\n=== Step 3: Compute Bigram Frequencies ===")
    # Use Counter for faster bigram computation
    bigram_frequencies = Counter(zip(cleaned_reference, cleaned_reference[1:]))
    print(f"Sample bigram frequencies: {list(bigram_frequencies.items())[:5]}")

    # Step 4: Run MCMC Decryption
    print("\n=== Step 4: Run MCMC Decryption ===")
    # Generate identity mapping
    cipher = SubstitutionCipher()
    cipher.encryption_key = {char: char for char in string.ascii_lowercase}
    initial_key = cipher.encryption_key

    mcmc = MCMCDecryptor(bigram_frequencies)

    print("Starting MCMC decryption...")
    best_key = mcmc.run_mcmc(initial_key, encrypted_text,
                             iterations=10000, scaling_param=1.0)

    # Decrypt using the best key returned by MCMC
    decrypted_text = ''.join(best_key.get(char, char)
                             for char in encrypted_text)
    with open('decrypted_text.txt', 'w') as f:
        f.write(decrypted_text)
    print(f"Decrypted text (first 100 chars): {decrypted_text[:100]}")


if __name__ == "__main__":
    main()
