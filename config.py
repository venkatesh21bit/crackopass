"""
Configuration File for AI Password Cracking System
Modify these settings to customize the pipeline behavior
"""

import os

# Base directory
BASE_DIR = r"c:\Users\91902\Documents\AI_grand_challenge"

# ============================================================
# DATASET PATHS
# ============================================================

# Input datasets
ROCKYOU_PATH = os.path.join(BASE_DIR, 'dataset', 'rockyou_passwords')
PWNED_PATH = os.path.join(BASE_DIR, 'dataset', 'pawned_password', 
                          'part-00000-abca9f4b-5795-47ee-8382-f523480a532f.csv')

# Target files to crack
TARGET_DIR = os.path.join(BASE_DIR, 'dataset', 'test_files', 'Level1', 'Level1')

# Output directories
PREPROCESSED_DIR = os.path.join(BASE_DIR, 'preprocessed_data')
MODEL_DIR = os.path.join(BASE_DIR, 'models', 'saved_models')
GENERATED_DIR = os.path.join(BASE_DIR, 'generated_passwords')
RESULTS_DIR = os.path.join(BASE_DIR, 'results')

# ============================================================
# DATA PREPROCESSING PARAMETERS
# ============================================================

# Password length constraints
MIN_PASSWORD_LENGTH = 4
MAX_PASSWORD_LENGTH = 20

# Sequence length for model training
SEQUENCE_LENGTH = 15

# Data split ratios
TRAIN_RATIO = 0.80
VAL_RATIO = 0.10
TEST_RATIO = 0.10

# ============================================================
# MODEL SELECTION
# ============================================================

# Models to train (comment out to disable)
MODELS_TO_TRAIN = [
    'lstm',         # LSTM model (recommended)
    'gru',          # GRU model (faster than LSTM)
    'transformer',  # Transformer/GPT-like (best quality)
    'passgan',      # GAN-based (most diverse)
]

# ============================================================
# MODEL HYPERPARAMETERS
# ============================================================

# LSTM/GRU Parameters
LSTM_CONFIG = {
    'vocab_size': None,  # Set automatically
    'embedding_dim': 128,
    'hidden_dim': 256,
    'num_layers': 2,
    'dropout': 0.3,
    'batch_size': 512,
    'learning_rate': 0.001,
    'epochs': 20,
}

GRU_CONFIG = {
    'vocab_size': None,  # Set automatically
    'embedding_dim': 128,
    'hidden_dim': 256,
    'num_layers': 2,
    'dropout': 0.3,
    'batch_size': 512,
    'learning_rate': 0.001,
    'epochs': 20,
}

# Transformer Parameters
TRANSFORMER_CONFIG = {
    'vocab_size': None,  # Set automatically
    'd_model': 256,
    'nhead': 8,
    'num_layers': 4,
    'dim_feedforward': 1024,
    'dropout': 0.1,
    'batch_size': 256,
    'learning_rate': 0.0001,
    'epochs': 15,
}

# PassGAN Parameters
PASSGAN_CONFIG = {
    'vocab_size': None,  # Set automatically
    'seq_length': 20,
    'latent_dim': 128,
    'hidden_dim': 128,
    'batch_size': 64,
    'learning_rate_g': 0.0001,
    'learning_rate_d': 0.0001,
    'epochs': 100,
}

# ============================================================
# PASSWORD GENERATION PARAMETERS
# ============================================================

# Number of passwords to generate per model
NUM_PASSWORDS_PER_MODEL = 50000

# Sampling parameters
TEMPERATURE = 1.0  # Higher = more random, Lower = more deterministic
TOP_K = 10         # Consider top K most likely characters

# ============================================================
# PASSWORD CRACKING PARAMETERS
# ============================================================

# Number of parallel workers for cracking
NUM_WORKERS = 4

# Maximum time per file (seconds) - 0 for unlimited
MAX_TIME_PER_FILE = 0

# ============================================================
# EVALUATION PARAMETERS
# ============================================================

# Generate coverage curves
GENERATE_COVERAGE_CURVES = True

# Generate comparison plots
GENERATE_COMPARISON_PLOTS = True

# Save detailed reports
SAVE_DETAILED_REPORTS = True

# ============================================================
# PIPELINE CONTROL
# ============================================================

# Enable/disable pipeline stages
RUN_PREPROCESSING = True
RUN_TRAINING = True
RUN_GENERATION = True
RUN_CRACKING = True
RUN_EVALUATION = True

# ============================================================
# ADVANCED SETTINGS
# ============================================================

# Random seed for reproducibility
RANDOM_SEED = 42

# Device selection ('cuda' or 'cpu' or 'auto')
DEVICE = 'auto'  # 'auto' will use GPU if available

# Enable mixed precision training (faster on modern GPUs)
USE_MIXED_PRECISION = False

# Gradient clipping value
GRADIENT_CLIP = 1.0

# Early stopping patience (epochs without improvement)
EARLY_STOPPING_PATIENCE = 5

# Save model checkpoints every N epochs
CHECKPOINT_EVERY = 5

# ============================================================
# LOGGING AND DEBUGGING
# ============================================================

# Logging level ('DEBUG', 'INFO', 'WARNING', 'ERROR')
LOG_LEVEL = 'INFO'

# Save training logs
SAVE_TRAINING_LOGS = True

# Enable TensorBoard logging
USE_TENSORBOARD = False

# Print progress bars
SHOW_PROGRESS_BARS = True

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_config():
    """Get complete configuration as dictionary"""
    config = {
        # Paths
        'rockyou_path': ROCKYOU_PATH,
        'pwned_path': PWNED_PATH,
        'target_dir': TARGET_DIR,
        'preprocessed_dir': PREPROCESSED_DIR,
        'model_dir': MODEL_DIR,
        'generated_dir': GENERATED_DIR,
        'results_dir': RESULTS_DIR,
        
        # Data parameters
        'min_length': MIN_PASSWORD_LENGTH,
        'max_length': MAX_PASSWORD_LENGTH,
        'seq_length': SEQUENCE_LENGTH,
        
        # Model selection
        'models_to_train': MODELS_TO_TRAIN,
        
        # Training parameters
        'lstm_epochs': LSTM_CONFIG['epochs'],
        'gru_epochs': GRU_CONFIG['epochs'],
        'transformer_epochs': TRANSFORMER_CONFIG['epochs'],
        'gan_epochs': PASSGAN_CONFIG['epochs'],
        
        # Generation parameters
        'num_passwords_per_model': NUM_PASSWORDS_PER_MODEL,
        'temperature': TEMPERATURE,
        'top_k': TOP_K,
        
        # Pipeline control
        'run_preprocessing': RUN_PREPROCESSING,
        'run_training': RUN_TRAINING,
        'run_generation': RUN_GENERATION,
        'run_cracking': RUN_CRACKING,
        'run_evaluation': RUN_EVALUATION,
    }
    
    return config


def print_config():
    """Print current configuration"""
    print("="*60)
    print("CONFIGURATION")
    print("="*60)
    
    config = get_config()
    
    for key, value in config.items():
        if isinstance(value, (list, tuple)):
            print(f"{key}: {', '.join(map(str, value))}")
        else:
            print(f"{key}: {value}")
    
    print("="*60)


if __name__ == "__main__":
    print_config()
