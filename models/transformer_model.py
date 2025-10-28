"""
Transformer-based (GPT-like) Password Generation Model
Uses decoder-only architecture for better context understanding
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from torch.utils.data import Dataset, DataLoader
import pickle
import math
from tqdm import tqdm
import os


class PositionalEncoding(nn.Module):
    """Positional encoding for transformer"""
    
    def __init__(self, d_model, max_len=100):
        super(PositionalEncoding, self).__init__()
        
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0)
        
        self.register_buffer('pe', pe)
    
    def forward(self, x):
        return x + self.pe[:, :x.size(1), :]


class TransformerPasswordGenerator(nn.Module):
    """GPT-like transformer for password generation"""
    
    def __init__(self, vocab_size, d_model=256, nhead=8, num_layers=6, 
                 dim_feedforward=1024, dropout=0.1, max_len=50):
        super(TransformerPasswordGenerator, self).__init__()
        
        self.vocab_size = vocab_size
        self.d_model = d_model
        
        # Embedding
        self.embedding = nn.Embedding(vocab_size, d_model)
        self.pos_encoder = PositionalEncoding(d_model, max_len)
        
        # Transformer decoder layers
        decoder_layer = nn.TransformerDecoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            batch_first=True
        )
        self.transformer_decoder = nn.TransformerDecoder(decoder_layer, num_layers)
        
        # Output layer
        self.fc_out = nn.Linear(d_model, vocab_size)
        self.dropout = nn.Dropout(dropout)
        
        self._init_weights()
    
    def _init_weights(self):
        """Initialize weights"""
        initrange = 0.1
        self.embedding.weight.data.uniform_(-initrange, initrange)
        self.fc_out.bias.data.zero_()
        self.fc_out.weight.data.uniform_(-initrange, initrange)
    
    def generate_square_subsequent_mask(self, sz):
        """Generate causal mask"""
        mask = torch.triu(torch.ones(sz, sz), diagonal=1)
        mask = mask.masked_fill(mask == 1, float('-inf'))
        return mask
    
    def forward(self, src, src_mask=None):
        # src: (batch_size, seq_length)
        src = self.embedding(src) * math.sqrt(self.d_model)
        src = self.pos_encoder(src)
        
        # Create memory (for decoder, we use same as input)
        memory = src
        
        if src_mask is None:
            src_mask = self.generate_square_subsequent_mask(src.size(1)).to(src.device)
        
        # Transformer decoder
        output = self.transformer_decoder(src, memory, tgt_mask=src_mask)
        output = self.dropout(output)
        output = self.fc_out(output)
        
        # Return last position prediction
        return output[:, -1, :]


class TransformerTrainer:
    """Trainer for Transformer model"""
    
    def __init__(self, model, device, lr=0.0001):
        self.model = model.to(device)
        self.device = device
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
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
            output = self.model(X_batch)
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
                
                output = self.model(X_batch)
                loss = self.criterion(output, y_batch)
                total_loss += loss.item()
        
        return total_loss / len(val_loader)
    
    def fit(self, train_loader, val_loader, epochs=15, save_path=None):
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
                    seq_length = 15
                    if len(input_seq) < seq_length:
                        padded_seq = [pad_token] * (seq_length - len(input_seq)) + input_seq
                    else:
                        padded_seq = input_seq[-seq_length:]
                    
                    # Convert to tensor
                    x = torch.LongTensor([padded_seq]).to(self.device)
                    
                    # Predict next character
                    output = self.model(x)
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
                
                if len(password) >= 4:
                    generated_passwords.append(''.join(password))
        
        return generated_passwords


class PasswordDataset(Dataset):
    """Dataset for password sequences"""
    
    def __init__(self, X, y):
        self.X = torch.LongTensor(X)
        self.y = torch.LongTensor(y)
    
    def __len__(self):
        return len(self.X)
    
    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


def main():
    """Main training script for Transformer model"""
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
    
    train_loader = DataLoader(train_dataset, batch_size=256, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=256, shuffle=False, num_workers=0)
    
    # Train Transformer model
    print("\n" + "="*60)
    print("Training Transformer (GPT-like) Model")
    print("="*60)
    transformer_model = TransformerPasswordGenerator(
        vocab_size=vocab_size,
        d_model=256,
        nhead=8,
        num_layers=4,
        dim_feedforward=1024,
        dropout=0.1
    )
    
    trainer = TransformerTrainer(transformer_model, device, lr=0.0001)
    trainer.fit(
        train_loader, val_loader, 
        epochs=15, 
        save_path=os.path.join(model_dir, 'transformer_password_generator.pth')
    )
    
    print("\n" + "="*60)
    print("Transformer training completed successfully!")
    print("="*60)


if __name__ == "__main__":
    main()
