"""
PassGAN - Generative Adversarial Network for Password Generation
Based on "PassGAN: A Deep Learning Approach for Password Guessing" (Melicher et al., 2018)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from torch.utils.data import Dataset, DataLoader
import pickle
from tqdm import tqdm
import os


class ResidualBlock(nn.Module):
    """Residual block for Generator"""
    
    def __init__(self, dim):
        super(ResidualBlock, self).__init__()
        self.block = nn.Sequential(
            nn.Conv1d(dim, dim, kernel_size=5, padding=2),
            nn.ReLU(),
            nn.Conv1d(dim, dim, kernel_size=5, padding=2),
        )
    
    def forward(self, x):
        return x + self.block(x)


class Generator(nn.Module):
    """Generator network for PassGAN"""
    
    def __init__(self, vocab_size, seq_length=20, latent_dim=128, hidden_dim=128):
        super(Generator, self).__init__()
        
        self.vocab_size = vocab_size
        self.seq_length = seq_length
        self.latent_dim = latent_dim
        self.hidden_dim = hidden_dim
        
        # Initial projection
        self.fc = nn.Linear(latent_dim, seq_length * hidden_dim)
        
        # Residual blocks
        self.res_blocks = nn.ModuleList([
            ResidualBlock(hidden_dim) for _ in range(5)
        ])
        
        # Output layer
        self.conv_out = nn.Conv1d(hidden_dim, vocab_size, kernel_size=1)
    
    def forward(self, z):
        # z: (batch_size, latent_dim)
        batch_size = z.size(0)
        
        # Project and reshape
        x = self.fc(z)  # (batch_size, seq_length * hidden_dim)
        x = x.view(batch_size, self.hidden_dim, self.seq_length)  # (batch_size, hidden_dim, seq_length)
        
        # Apply residual blocks
        for res_block in self.res_blocks:
            x = res_block(x)
        
        # Output
        x = self.conv_out(x)  # (batch_size, vocab_size, seq_length)
        x = x.permute(0, 2, 1)  # (batch_size, seq_length, vocab_size)
        
        return x


class Discriminator(nn.Module):
    """Discriminator network for PassGAN"""
    
    def __init__(self, vocab_size, seq_length=20, hidden_dim=128):
        super(Discriminator, self).__init__()
        
        self.vocab_size = vocab_size
        self.seq_length = seq_length
        
        # Convolutional layers
        self.conv_layers = nn.Sequential(
            nn.Conv1d(vocab_size, hidden_dim, kernel_size=5, padding=2),
            nn.LeakyReLU(0.2),
            
            nn.Conv1d(hidden_dim, hidden_dim, kernel_size=5, padding=2),
            nn.LeakyReLU(0.2),
            
            nn.Conv1d(hidden_dim, hidden_dim, kernel_size=5, padding=2),
            nn.LeakyReLU(0.2),
        )
        
        # Output layer
        self.fc = nn.Linear(hidden_dim * seq_length, 1)
    
    def forward(self, x):
        # x: (batch_size, seq_length, vocab_size)
        x = x.permute(0, 2, 1)  # (batch_size, vocab_size, seq_length)
        
        # Convolutional layers
        x = self.conv_layers(x)
        
        # Flatten
        x = x.view(x.size(0), -1)
        
        # Output
        x = self.fc(x)
        
        return x


class PasswordGANDataset(Dataset):
    """Dataset for PassGAN training"""
    
    def __init__(self, passwords, char_to_idx, seq_length=20):
        self.passwords = passwords
        self.char_to_idx = char_to_idx
        self.seq_length = seq_length
        self.vocab_size = len(char_to_idx)
    
    def __len__(self):
        return len(self.passwords)
    
    def __getitem__(self, idx):
        password = self.passwords[idx]
        
        # Convert to one-hot encoding
        one_hot = np.zeros((self.seq_length, self.vocab_size), dtype=np.float32)
        
        for i, char in enumerate(password[:self.seq_length]):
            char_idx = self.char_to_idx.get(char, self.char_to_idx.get('<UNK>', 0))
            one_hot[i, char_idx] = 1.0
        
        # Pad remaining positions
        if len(password) < self.seq_length:
            pad_idx = self.char_to_idx['<PAD>']
            for i in range(len(password), self.seq_length):
                one_hot[i, pad_idx] = 1.0
        
        return torch.FloatTensor(one_hot)


class PassGANTrainer:
    """Trainer for PassGAN"""
    
    def __init__(self, generator, discriminator, device, lr_g=0.0001, lr_d=0.0001):
        self.generator = generator.to(device)
        self.discriminator = discriminator.to(device)
        self.device = device
        
        self.criterion = nn.BCEWithLogitsLoss()
        self.optimizer_g = torch.optim.Adam(generator.parameters(), lr=lr_g, betas=(0.5, 0.999))
        self.optimizer_d = torch.optim.Adam(discriminator.parameters(), lr=lr_d, betas=(0.5, 0.999))
        
        self.latent_dim = generator.latent_dim
    
    def train_epoch(self, train_loader, epoch):
        """Train for one epoch"""
        self.generator.train()
        self.discriminator.train()
        
        d_losses = []
        g_losses = []
        
        pbar = tqdm(train_loader, desc=f"Epoch {epoch}")
        for batch_idx, real_passwords in enumerate(pbar):
            batch_size = real_passwords.size(0)
            real_passwords = real_passwords.to(self.device)
            
            # Labels
            real_labels = torch.ones(batch_size, 1).to(self.device)
            fake_labels = torch.zeros(batch_size, 1).to(self.device)
            
            # ===========================
            # Train Discriminator
            # ===========================
            self.optimizer_d.zero_grad()
            
            # Real passwords
            real_output = self.discriminator(real_passwords)
            d_loss_real = self.criterion(real_output, real_labels)
            
            # Fake passwords
            z = torch.randn(batch_size, self.latent_dim).to(self.device)
            fake_passwords = self.generator(z)
            fake_output = self.discriminator(fake_passwords.detach())
            d_loss_fake = self.criterion(fake_output, fake_labels)
            
            # Total discriminator loss
            d_loss = d_loss_real + d_loss_fake
            d_loss.backward()
            self.optimizer_d.step()
            
            # ===========================
            # Train Generator
            # ===========================
            self.optimizer_g.zero_grad()
            
            # Generate fake passwords and get discriminator output
            z = torch.randn(batch_size, self.latent_dim).to(self.device)
            fake_passwords = self.generator(z)
            fake_output = self.discriminator(fake_passwords)
            
            # Generator loss (fool discriminator)
            g_loss = self.criterion(fake_output, real_labels)
            g_loss.backward()
            self.optimizer_g.step()
            
            # Record losses
            d_losses.append(d_loss.item())
            g_losses.append(g_loss.item())
            
            pbar.set_postfix({
                'D_loss': f'{d_loss.item():.4f}',
                'G_loss': f'{g_loss.item():.4f}'
            })
        
        return np.mean(d_losses), np.mean(g_losses)
    
    def fit(self, train_loader, epochs=100, save_dir=None):
        """Train the GAN"""
        for epoch in range(1, epochs + 1):
            d_loss, g_loss = self.train_epoch(train_loader, epoch)
            print(f"Epoch {epoch}/{epochs} - D_loss: {d_loss:.4f}, G_loss: {g_loss:.4f}")
            
            # Save model periodically
            if save_dir and epoch % 10 == 0:
                self.save_models(save_dir, epoch)
    
    def save_models(self, save_dir, epoch):
        """Save generator and discriminator"""
        os.makedirs(save_dir, exist_ok=True)
        
        torch.save({
            'epoch': epoch,
            'generator_state_dict': self.generator.state_dict(),
            'discriminator_state_dict': self.discriminator.state_dict(),
            'optimizer_g_state_dict': self.optimizer_g.state_dict(),
            'optimizer_d_state_dict': self.optimizer_d.state_dict(),
        }, os.path.join(save_dir, f'passgan_epoch_{epoch}.pth'))
    
    def generate_passwords(self, idx_to_char, num_passwords=1000, max_length=20):
        """Generate passwords using trained generator"""
        self.generator.eval()
        generated_passwords = []
        
        pad_idx = None
        end_idx = None
        for char, idx in {v: k for k, v in idx_to_char.items()}.items():
            if char == '<PAD>':
                pad_idx = idx
            if char == '<END>':
                end_idx = idx
        
        with torch.no_grad():
            for _ in tqdm(range(num_passwords), desc="Generating passwords"):
                # Sample latent vector
                z = torch.randn(1, self.latent_dim).to(self.device)
                
                # Generate password
                output = self.generator(z)  # (1, seq_length, vocab_size)
                
                # Convert to characters
                probs = F.softmax(output[0], dim=-1)
                indices = torch.argmax(probs, dim=-1).cpu().numpy()
                
                password = []
                for idx in indices:
                    if idx == pad_idx or idx == end_idx:
                        break
                    
                    char = idx_to_char.get(idx, '')
                    if char and char not in ['<PAD>', '<START>', '<END>', '<UNK>']:
                        password.append(char)
                
                if len(password) >= 4 and len(password) <= max_length:
                    generated_passwords.append(''.join(password))
        
        return generated_passwords


def main():
    """Main training script for PassGAN"""
    # Configuration
    data_dir = r"c:\Users\91902\Documents\AI_grand_challenge\preprocessed_data"
    model_dir = r"c:\Users\91902\Documents\AI_grand_challenge\models\saved_models\passgan"
    os.makedirs(model_dir, exist_ok=True)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Load vocabulary
    print("Loading vocabulary...")
    with open(os.path.join(data_dir, 'vocabulary.pkl'), 'rb') as f:
        vocab_data = pickle.load(f)
    
    vocab_size = vocab_data['vocab_size']
    char_to_idx = vocab_data['char_to_idx']
    idx_to_char = vocab_data['idx_to_char']
    
    # Load raw passwords
    print("Loading raw passwords for GAN training...")
    with open(os.path.join(data_dir, 'passwords_raw.txt'), 'r', encoding='utf-8') as f:
        passwords = [line.strip() for line in f if line.strip()]
    
    print(f"Loaded {len(passwords):,} passwords")
    print(f"Vocabulary size: {vocab_size}")
    
    # Create dataset
    seq_length = 20
    dataset = PasswordGANDataset(passwords, char_to_idx, seq_length)
    train_loader = DataLoader(dataset, batch_size=64, shuffle=True, num_workers=0)
    
    # Initialize models
    print("\n" + "="*60)
    print("Training PassGAN Model")
    print("="*60)
    
    latent_dim = 128
    hidden_dim = 128
    
    generator = Generator(vocab_size, seq_length, latent_dim, hidden_dim)
    discriminator = Discriminator(vocab_size, seq_length, hidden_dim)
    
    # Train
    trainer = PassGANTrainer(generator, discriminator, device, lr_g=0.0001, lr_d=0.0001)
    trainer.fit(train_loader, epochs=100, save_dir=model_dir)
    
    print("\n" + "="*60)
    print("PassGAN training completed successfully!")
    print("="*60)


if __name__ == "__main__":
    main()
