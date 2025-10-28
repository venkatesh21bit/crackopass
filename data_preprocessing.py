"""
Data Preprocessing Module for Password Cracking AI
Handles loading, cleaning, normalizing, and preparing password datasets
"""

import pandas as pd
import numpy as np
import os
import re
from typing import List, Tuple, Dict
from pathlib import Path
import pickle
from collections import Counter
from tqdm import tqdm


class PasswordPreprocessor:
    """Preprocesses password datasets for training AI models"""
    
    def __init__(self, min_length: int = 4, max_length: int = 20):
        self.min_length = min_length
        self.max_length = max_length
        self.char_to_idx = {}
        self.idx_to_char = {}
        self.vocab_size = 0
        
    def load_rockyou_passwords(self, base_path: str) -> List[str]:
        """Load all RockYou password files"""
        passwords = []
        rockyou_path = Path(base_path)
        
        print("Loading RockYou passwords...")
        # Get all text files
        txt_dirs = [d for d in rockyou_path.iterdir() if d.is_dir()]
        
        for txt_dir in tqdm(txt_dirs, desc="Loading RockYou files"):
            txt_file = txt_dir / f"{txt_dir.name}"
            if txt_file.exists():
                try:
                    with open(txt_file, 'r', encoding='utf-8', errors='ignore') as f:
                        for line in f:
                            # Skip the prefix before space (appears to be metadata)
                            parts = line.strip().split(' ', 1)
                            if len(parts) == 2:
                                passwords.append(parts[1])
                            elif len(parts) == 1:
                                passwords.append(parts[0])
                except Exception as e:
                    print(f"Error reading {txt_file}: {e}")
                    
        print(f"Loaded {len(passwords)} passwords from RockYou")
        return passwords
    
    def load_pwned_passwords(self, file_path: str) -> List[str]:
        """Load Pwned Passwords dataset"""
        passwords = []
        
        print("Loading Pwned passwords...")
        try:
            df = pd.read_csv(file_path)
            if 'password' in df.columns:
                passwords = df['password'].dropna().tolist()
            print(f"Loaded {len(passwords)} passwords from Pwned dataset")
        except Exception as e:
            print(f"Error loading Pwned passwords: {e}")
            
        return passwords
    
    def clean_passwords(self, passwords: List[str]) -> List[str]:
        """Clean and normalize passwords"""
        cleaned = []
        
        print("Cleaning passwords...")
        for pwd in tqdm(passwords, desc="Cleaning"):
            # Remove whitespace
            pwd = pwd.strip()
            
            # Skip empty passwords
            if not pwd:
                continue
                
            # Filter by length
            if len(pwd) < self.min_length or len(pwd) > self.max_length:
                continue
                
            # Remove passwords with control characters
            if any(ord(c) < 32 for c in pwd):
                continue
                
            cleaned.append(pwd)
        
        print(f"After cleaning: {len(cleaned)} passwords remain")
        return cleaned
    
    def build_vocabulary(self, passwords: List[str]) -> None:
        """Build character vocabulary from passwords"""
        print("Building vocabulary...")
        
        # Count all characters
        char_counts = Counter()
        for pwd in passwords:
            char_counts.update(pwd)
        
        # Special tokens
        special_tokens = ['<PAD>', '<START>', '<END>', '<UNK>']
        
        # Build mappings
        self.char_to_idx = {char: idx for idx, char in enumerate(special_tokens)}
        
        # Add regular characters
        idx = len(special_tokens)
        for char, count in char_counts.most_common():
            if char not in self.char_to_idx:
                self.char_to_idx[char] = idx
                idx += 1
        
        self.idx_to_char = {idx: char for char, idx in self.char_to_idx.items()}
        self.vocab_size = len(self.char_to_idx)
        
        print(f"Vocabulary size: {self.vocab_size}")
        print(f"Sample characters: {list(self.char_to_idx.keys())[:20]}")
    
    def encode_password(self, password: str, add_special_tokens: bool = True) -> List[int]:
        """Encode password to list of indices"""
        encoded = []
        
        if add_special_tokens:
            encoded.append(self.char_to_idx['<START>'])
        
        for char in password:
            encoded.append(self.char_to_idx.get(char, self.char_to_idx['<UNK>']))
        
        if add_special_tokens:
            encoded.append(self.char_to_idx['<END>'])
        
        return encoded
    
    def decode_password(self, indices: List[int]) -> str:
        """Decode indices back to password"""
        chars = []
        for idx in indices:
            char = self.idx_to_char.get(idx, '')
            if char not in ['<PAD>', '<START>', '<END>', '<UNK>']:
                chars.append(char)
        return ''.join(chars)
    
    def create_training_sequences(self, passwords: List[str], seq_length: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """Create training sequences for language model"""
        print(f"Creating training sequences with max length {seq_length}...")
        
        X, y = [], []
        
        for pwd in tqdm(passwords, desc="Creating sequences"):
            # Add start token
            encoded = [self.char_to_idx['<START>']] + self.encode_password(pwd, add_special_tokens=False)
            
            # Create sequences
            for i in range(1, len(encoded)):
                # Input: all characters up to position i
                input_seq = encoded[:i]
                
                # Pad if necessary
                if len(input_seq) < seq_length:
                    input_seq = [self.char_to_idx['<PAD>']] * (seq_length - len(input_seq)) + input_seq
                else:
                    input_seq = input_seq[-seq_length:]
                
                # Target: next character
                target = encoded[i]
                
                X.append(input_seq)
                y.append(target)
        
        print(f"Created {len(X)} training sequences")
        return np.array(X), np.array(y)
    
    def analyze_dataset(self, passwords: List[str]) -> Dict:
        """Analyze password dataset for insights"""
        print("\n" + "="*60)
        print("DATASET ANALYSIS")
        print("="*60)
        
        analysis = {
            'total_count': len(passwords),
            'avg_length': np.mean([len(p) for p in passwords]),
            'std_length': np.std([len(p) for p in passwords]),
            'min_length': min(len(p) for p in passwords),
            'max_length': max(len(p) for p in passwords),
        }
        
        # Character type distribution
        has_digit = sum(1 for p in passwords if any(c.isdigit() for c in p))
        has_upper = sum(1 for p in passwords if any(c.isupper() for c in p))
        has_lower = sum(1 for p in passwords if any(c.islower() for c in p))
        has_special = sum(1 for p in passwords if any(not c.isalnum() for c in p))
        
        analysis['has_digit'] = has_digit / len(passwords) * 100
        analysis['has_upper'] = has_upper / len(passwords) * 100
        analysis['has_lower'] = has_lower / len(passwords) * 100
        analysis['has_special'] = has_special / len(passwords) * 100
        
        # Print analysis
        print(f"\nTotal passwords: {analysis['total_count']:,}")
        print(f"Average length: {analysis['avg_length']:.2f} ± {analysis['std_length']:.2f}")
        print(f"Length range: [{analysis['min_length']}, {analysis['max_length']}]")
        print(f"\nCharacter composition:")
        print(f"  - Contains digits: {analysis['has_digit']:.1f}%")
        print(f"  - Contains uppercase: {analysis['has_upper']:.1f}%")
        print(f"  - Contains lowercase: {analysis['has_lower']:.1f}%")
        print(f"  - Contains special chars: {analysis['has_special']:.1f}%")
        
        # Most common patterns
        print(f"\nMost common passwords:")
        counter = Counter(passwords)
        for pwd, count in counter.most_common(10):
            print(f"  {pwd}: {count}")
        
        print("="*60 + "\n")
        
        return analysis
    
    def save_preprocessed_data(self, save_dir: str, X_train, y_train, X_val, y_val, X_test, y_test):
        """Save preprocessed data and vocabulary"""
        save_path = Path(save_dir)
        save_path.mkdir(parents=True, exist_ok=True)
        
        print(f"Saving preprocessed data to {save_dir}...")
        
        # Save numpy arrays
        np.save(save_path / 'X_train.npy', X_train)
        np.save(save_path / 'y_train.npy', y_train)
        np.save(save_path / 'X_val.npy', X_val)
        np.save(save_path / 'y_val.npy', y_val)
        np.save(save_path / 'X_test.npy', X_test)
        np.save(save_path / 'y_test.npy', y_test)
        
        # Save vocabulary
        vocab_data = {
            'char_to_idx': self.char_to_idx,
            'idx_to_char': self.idx_to_char,
            'vocab_size': self.vocab_size,
            'min_length': self.min_length,
            'max_length': self.max_length
        }

        with open(save_path / 'vocabulary.pkl', 'wb') as f:
            pickle.dump(vocab_data, f)
        
        print("Preprocessing complete!")
    
    def load_vocabulary(self, vocab_path: str):
        """Load vocabulary from file"""
        with open(vocab_path, 'rb') as f:
            vocab_data = pickle.load(f)
        
        self.char_to_idx = vocab_data['char_to_idx']
        self.idx_to_char = vocab_data['idx_to_char']
        self.vocab_size = vocab_data['vocab_size']
        self.min_length = vocab_data['min_length']
        self.max_length = vocab_data['max_length']


def main():
    """Main preprocessing pipeline"""
    # Paths
    base_path = r"c:\Users\91902\Documents\AI_grand_challenge\dataset"
    rockyou_path = os.path.join(base_path, "rockyou_passwords")
    pwned_path = os.path.join(base_path, "pawned_password", "part-00000-abca9f4b-5795-47ee-8382-f523480a532f.csv")
    save_dir = r"c:\Users\91902\Documents\AI_grand_challenge\preprocessed_data"
    
    # Initialize preprocessor
    preprocessor = PasswordPreprocessor(min_length=4, max_length=20)
    
    # Load datasets
    rockyou_passwords = preprocessor.load_rockyou_passwords(rockyou_path)
    pwned_passwords = preprocessor.load_pwned_passwords(pwned_path)
    
    # Combine datasets
    all_passwords = rockyou_passwords + pwned_passwords
    print(f"\nTotal passwords before cleaning: {len(all_passwords):,}")
    
    # Clean passwords
    cleaned_passwords = preprocessor.clean_passwords(all_passwords)
    
    # Remove duplicates
    unique_passwords = list(set(cleaned_passwords))
    print(f"Unique passwords: {len(unique_passwords):,}")
    
    # Analyze dataset
    preprocessor.analyze_dataset(unique_passwords)
    
    # Build vocabulary
    preprocessor.build_vocabulary(unique_passwords)
    
    # Create training sequences
    X, y = preprocessor.create_training_sequences(unique_passwords, seq_length=15)
    
    # Split data: 80% train, 10% val, 10% test
    n_samples = len(X)
    n_train = int(0.8 * n_samples)
    n_val = int(0.1 * n_samples)
    
    indices = np.random.permutation(n_samples)
    train_idx = indices[:n_train]
    val_idx = indices[n_train:n_train+n_val]
    test_idx = indices[n_train+n_val:]
    
    X_train, y_train = X[train_idx], y[train_idx]
    X_val, y_val = X[val_idx], y[val_idx]
    X_test, y_test = X[test_idx], y[test_idx]
    
    print(f"\nData split:")
    print(f"  Training: {len(X_train):,} samples")
    print(f"  Validation: {len(X_val):,} samples")
    print(f"  Test: {len(X_test):,} samples")
    
    # Save preprocessed data
    preprocessor.save_preprocessed_data(save_dir, X_train, y_train, X_val, y_val, X_test, y_test)
    
    # Save raw passwords for GAN training
    passwords_for_gan = unique_passwords[:100000]  # Use subset for GAN
    with open(os.path.join(save_dir, 'passwords_raw.txt'), 'w', encoding='utf-8') as f:
        for pwd in passwords_for_gan:
            f.write(pwd + '\n')
    
    print("\nPreprocessing pipeline completed successfully!")


if __name__ == "__main__":
    main()
