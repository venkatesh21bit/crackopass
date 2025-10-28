"""
LSTM/GRU Character-Level Language Model for Password Generation
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from torch.utils.data import Dataset, DataLoader
import pickle
from pathlib import Path
from tqdm import tqdm
import os


class PasswordDataset(Dataset):
    """Dataset for password sequences"""
    
    def __init__(self, X, y):
        self.X = torch.LongTensor(X)
        self.y = torch.LongTensor(y)
    
    def __len__(self):
        return len(self.X)
    
    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


class LSTMPasswordGenerator(nn.Module):
    """LSTM-based password generation model"""
    
    def __init__(self, vocab_size, embedding_dim=128, hidden_dim=256, num_layers=2, dropout=0.3):
        super(LSTMPasswordGenerator, self).__init__()
        
        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        # Embedding layer
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        
        # LSTM layers
        self.lstm = nn.LSTM(
            embedding_dim,
            hidden_dim,
            num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0
        )
        
        # Output layer
        self.fc = nn.Linear(hidden_dim, vocab_size)
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x, hidden=None):
        # x: (batch_size, seq_length)
        embedded = self.embedding(x)  # (batch_size, seq_length, embedding_dim)
        
        if hidden is None:
            output, hidden = self.lstm(embedded)
        else:
            output, hidden = self.lstm(embedded, hidden)
        
        # Take the last output
        output = output[:, -1, :]  # (batch_size, hidden_dim)
        output = self.dropout(output)
        output = self.fc(output)  # (batch_size, vocab_size)
        
        return output, hidden
    
    def init_hidden(self, batch_size, device):
        """Initialize hidden state"""
        h0 = torch.zeros(self.num_layers, batch_size, self.hidden_dim).to(device)
        c0 = torch.zeros(self.num_layers, batch_size, self.hidden_dim).to(device)
        return (h0, c0)


class GRUPasswordGenerator(nn.Module):
    """GRU-based password generation model"""
    
    def __init__(self, vocab_size, embedding_dim=128, hidden_dim=256, num_layers=2, dropout=0.3):
        super(GRUPasswordGenerator, self).__init__()
        
        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        # Embedding layer
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        
        # GRU layers
        self.gru = nn.GRU(
            embedding_dim,
            hidden_dim,
            num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0
        )
        
        # Output layer
        self.fc = nn.Linear(hidden_dim, vocab_size)
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x, hidden=None):
        # x: (batch_size, seq_length)
        embedded = self.embedding(x)  # (batch_size, seq_length, embedding_dim)
        
        if hidden is None:
            output, hidden = self.gru(embedded)
        else:
            output, hidden = self.gru(embedded, hidden)
        
        # Take the last output
        output = output[:, -1, :]  # (batch_size, hidden_dim)
        output = self.dropout(output)
        output = self.fc(output)  # (batch_size, vocab_size)
        
        return output, hidden
    
    def init_hidden(self, batch_size, device):
        """Initialize hidden state"""
        return torch.zeros(self.num_layers, batch_size, self.hidden_dim).to(device)


class PasswordGeneratorTrainer:
    """Trainer for password generation models"""
    
    def __init__(self, model, device, lr=0.001):
        self.model = model.to(device)
        self.device = device
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = torch.optim.Adam(model.parameters(), lr=lr)
        self.scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='min', factor=0.5, patience=2, verbose=True
        )
    
    def train_epoch(self, train_loader):
        """Train for one epoch"""
        self.model.train()
        total_loss = 0
        
        pbar = tqdm(train_loader, desc="Training")
        for batch_idx, (X_batch, y_batch) in enumerate(pbar):
            X_batch = X_batch.to(self.device)
            y_batch = y_batch.to(self.device)
            
            # Forward pass
            self.optimizer.zero_grad()
            output, _ = self.model(X_batch)
            loss = self.criterion(output, y_batch)
            
            # Backward pass
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
            self.optimizer.step()
            
            total_loss += loss.item()
            pbar.set_postfix({'loss': f'{loss.item():.4f}'})
        
        return total_loss / len(train_loader)
    
    def evaluate(self, val_loader):
        """Evaluate model"""
        self.model.eval()
        total_loss = 0
        
        with torch.no_grad():
            for X_batch, y_batch in val_loader:
                X_batch = X_batch.to(self.device)
                y_batch = y_batch.to(self.device)
                
                output, _ = self.model(X_batch)
                loss = self.criterion(output, y_batch)
                total_loss += loss.item()
        
        return total_loss / len(val_loader)
    
    def fit(self, train_loader, val_loader, epochs=20, save_path=None):
        """Train the model"""
        best_val_loss = float('inf')
        
        for epoch in range(epochs):
            print(f"\nEpoch {epoch+1}/{epochs}")
            
            # Train
            train_loss = self.train_epoch(train_loader)
            print(f"Training Loss: {train_loss:.4f}")
            
            # Validate
            val_loss = self.evaluate(val_loader)
            print(f"Validation Loss: {val_loss:.4f}")
            
            # Learning rate scheduling
            self.scheduler.step(val_loss)
            
            # Save best model
            if save_path and val_loss < best_val_loss:
                best_val_loss = val_loss
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': self.model.state_dict(),
                    'optimizer_state_dict': self.optimizer.state_dict(),
                    'val_loss': val_loss,
                }, save_path)
                print(f"Model saved to {save_path}")
    
    def generate_passwords(self, char_to_idx, idx_to_char, num_passwords=1000, 
                          max_length=20, temperature=1.0, top_k=10):
        """Generate passwords using the trained model"""
        self.model.eval()
        generated_passwords = []
        
        start_token = char_to_idx['<START>']
        end_token = char_to_idx['<END>']
        pad_token = char_to_idx['<PAD>']
        
        with torch.no_grad():
            for _ in tqdm(range(num_passwords), desc="Generating passwords"):
                password = []
                
                # Start with START token
                input_seq = [start_token]
                
                for _ in range(max_length):
                    # Pad sequence to seq_length
                    seq_length = 15  # Should match training
                    if len(input_seq) < seq_length:
                        padded_seq = [pad_token] * (seq_length - len(input_seq)) + input_seq
                    else:
                        padded_seq = input_seq[-seq_length:]
                    
                    # Convert to tensor
                    x = torch.LongTensor([padded_seq]).to(self.device)
                    
                    # Predict next character
                    output, _ = self.model(x)
                    probs = F.softmax(output / temperature, dim=-1)
                    
                    # Top-k sampling
                    top_probs, top_indices = torch.topk(probs, top_k)
                    top_probs = top_probs / top_probs.sum()
                    
                    # Sample from top-k
                    next_char_idx = top_indices[0, torch.multinomial(top_probs[0], 1)].item()
                    
                    # Stop if END token
                    if next_char_idx == end_token:
                        break
                    
                    # Skip special tokens
                    if next_char_idx not in [start_token, pad_token, char_to_idx.get('<UNK>', -1)]:
                        char = idx_to_char[next_char_idx]
                        password.append(char)
                        input_seq.append(next_char_idx)
                
                if len(password) >= 4:  # Minimum length
                    generated_passwords.append(''.join(password))
        
        return generated_passwords


def main():
    """Main training script for LSTM/GRU models"""
    # Configuration
    data_dir = r"c:\Users\91902\Documents\AI_grand_challenge\preprocessed_data"
    model_dir = r"c:\Users\91902\Documents\AI_grand_challenge\models\saved_models"
    os.makedirs(model_dir, exist_ok=True)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Load preprocessed data
    print("Loading preprocessed data...")
    X_train = np.load(os.path.join(data_dir, 'X_train.npy'))
    y_train = np.load(os.path.join(data_dir, 'y_train.npy'))
    X_val = np.load(os.path.join(data_dir, 'X_val.npy'))
    y_val = np.load(os.path.join(data_dir, 'y_val.npy'))
    
    with open(os.path.join(data_dir, 'vocabulary.pkl'), 'rb') as f:
        vocab_data = pickle.load(f)
    
    vocab_size = vocab_data['vocab_size']
    char_to_idx = vocab_data['char_to_idx']
    idx_to_char = vocab_data['idx_to_char']
    
    print(f"Vocabulary size: {vocab_size}")
    print(f"Training samples: {len(X_train):,}")
    print(f"Validation samples: {len(X_val):,}")
    
    # Create datasets
    train_dataset = PasswordDataset(X_train, y_train)
    val_dataset = PasswordDataset(X_val, y_val)
    
    train_loader = DataLoader(train_dataset, batch_size=512, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=512, shuffle=False, num_workers=0)
    
    # Train LSTM model
    print("\n" + "="*60)
    print("Training LSTM Model")
    print("="*60)
    lstm_model = LSTMPasswordGenerator(
        vocab_size=vocab_size,
        embedding_dim=128,
        hidden_dim=256,
        num_layers=2,
        dropout=0.3
    )
    
    lstm_trainer = PasswordGeneratorTrainer(lstm_model, device, lr=0.001)
    lstm_trainer.fit(
        train_loader, val_loader, 
        epochs=20, 
        save_path=os.path.join(model_dir, 'lstm_password_generator.pth')
    )
    
    # Train GRU model
    print("\n" + "="*60)
    print("Training GRU Model")
    print("="*60)
    gru_model = GRUPasswordGenerator(
        vocab_size=vocab_size,
        embedding_dim=128,
        hidden_dim=256,
        num_layers=2,
        dropout=0.3
    )
    
    gru_trainer = PasswordGeneratorTrainer(gru_model, device, lr=0.001)
    gru_trainer.fit(
        train_loader, val_loader, 
        epochs=20, 
        save_path=os.path.join(model_dir, 'gru_password_generator.pth')
    )
    
    print("\n" + "="*60)
    print("Training completed successfully!")
    print("="*60)


if __name__ == "__main__":
    main()
