"""
Main Pipeline Orchestrator
Coordinates the entire password cracking workflow:
1. Data preprocessing
2. Model training
3. Password generation
4. Password cracking
5. Evaluation and reporting
"""

import os
import sys
import argparse
import time
import pickle
import torch
import numpy as np
from pathlib import Path
from typing import Dict, List

# Import custom modules
from data_preprocessing import PasswordPreprocessor
from models.lstm_model import LSTMPasswordGenerator, GRUPasswordGenerator, PasswordGeneratorTrainer, PasswordDataset
from models.transformer_model import TransformerPasswordGenerator, TransformerTrainer
from models.passgan_model import Generator, Discriminator, PassGANTrainer
from password_cracker import PasswordCracker
from evaluation import PasswordEvaluator


class PasswordCrackingPipeline:
    """Main pipeline orchestrator"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"Using device: {self.device}")
        
        # Initialize components
        self.preprocessor = None
        self.models = {}
        self.cracker = None
        self.evaluator = PasswordEvaluator()
        
    def run_preprocessing(self):
        """Step 1: Preprocess password datasets"""
        print("\n" + "="*80)
        print("STEP 1: DATA PREPROCESSING")
        print("="*80)
        
        # Initialize preprocessor
        self.preprocessor = PasswordPreprocessor(
            min_length=self.config['min_length'],
            max_length=self.config['max_length']
        )
        
        # Load datasets
        rockyou_passwords = self.preprocessor.load_rockyou_passwords(
            self.config['rockyou_path']
        )
        pwned_passwords = self.preprocessor.load_pwned_passwords(
            self.config['pwned_path']
        )
        
        # Combine and clean
        all_passwords = rockyou_passwords + pwned_passwords
        cleaned_passwords = self.preprocessor.clean_passwords(all_passwords)
        unique_passwords = list(set(cleaned_passwords))
        
        # Analyze
        self.preprocessor.analyze_dataset(unique_passwords)
        
        # Build vocabulary
        self.preprocessor.build_vocabulary(unique_passwords)
        
        # Create training sequences
        X, y = self.preprocessor.create_training_sequences(
            unique_passwords, 
            seq_length=self.config['seq_length']
        )
        
        # Split data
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
        
        # Save preprocessed data
        self.preprocessor.save_preprocessed_data(
            self.config['preprocessed_dir'],
            X_train, y_train, X_val, y_val, X_test, y_test
        )
        
        # Save raw passwords for GAN
        passwords_for_gan = unique_passwords[:100000]
        with open(os.path.join(self.config['preprocessed_dir'], 'passwords_raw.txt'), 'w', encoding='utf-8') as f:
            for pwd in passwords_for_gan:
                f.write(pwd + '\n')
        
        print("\n✓ Preprocessing completed successfully!")
    
    def train_models(self):
        """Step 2: Train all AI models"""
        print("\n" + "="*80)
        print("STEP 2: MODEL TRAINING")
        print("="*80)
        
        # Load preprocessed data
        print("\nLoading preprocessed data...")
        X_train = np.load(os.path.join(self.config['preprocessed_dir'], 'X_train.npy'))
        y_train = np.load(os.path.join(self.config['preprocessed_dir'], 'y_train.npy'))
        X_val = np.load(os.path.join(self.config['preprocessed_dir'], 'X_val.npy'))
        y_val = np.load(os.path.join(self.config['preprocessed_dir'], 'y_val.npy'))
        
        with open(os.path.join(self.config['preprocessed_dir'], 'vocabulary.pkl'), 'rb') as f:
            vocab_data = pickle.load(f)
        
        vocab_size = vocab_data['vocab_size']
        
        # Create datasets
        from torch.utils.data import DataLoader
        train_dataset = PasswordDataset(X_train, y_train)
        val_dataset = PasswordDataset(X_val, y_val)
        
        # Train selected models
        if 'lstm' in self.config['models_to_train']:
            print("\n" + "-"*60)
            print("Training LSTM Model")
            print("-"*60)
            
            train_loader = DataLoader(train_dataset, batch_size=512, shuffle=True, num_workers=0)
            val_loader = DataLoader(val_dataset, batch_size=512, shuffle=False, num_workers=0)
            
            lstm_model = LSTMPasswordGenerator(vocab_size=vocab_size)
            lstm_trainer = PasswordGeneratorTrainer(lstm_model, self.device)
            lstm_trainer.fit(
                train_loader, val_loader,
                epochs=self.config['lstm_epochs'],
                save_path=os.path.join(self.config['model_dir'], 'lstm_password_generator.pth')
            )
            self.models['lstm'] = lstm_trainer
        
        if 'gru' in self.config['models_to_train']:
            print("\n" + "-"*60)
            print("Training GRU Model")
            print("-"*60)
            
            train_loader = DataLoader(train_dataset, batch_size=512, shuffle=True, num_workers=0)
            val_loader = DataLoader(val_dataset, batch_size=512, shuffle=False, num_workers=0)
            
            gru_model = GRUPasswordGenerator(vocab_size=vocab_size)
            gru_trainer = PasswordGeneratorTrainer(gru_model, self.device)
            gru_trainer.fit(
                train_loader, val_loader,
                epochs=self.config['gru_epochs'],
                save_path=os.path.join(self.config['model_dir'], 'gru_password_generator.pth')
            )
            self.models['gru'] = gru_trainer
        
        if 'transformer' in self.config['models_to_train']:
            print("\n" + "-"*60)
            print("Training Transformer Model")
            print("-"*60)
            
            train_loader = DataLoader(train_dataset, batch_size=256, shuffle=True, num_workers=0)
            val_loader = DataLoader(val_dataset, batch_size=256, shuffle=False, num_workers=0)
            
            transformer_model = TransformerPasswordGenerator(vocab_size=vocab_size)
            transformer_trainer = TransformerTrainer(transformer_model, self.device)
            transformer_trainer.fit(
                train_loader, val_loader,
                epochs=self.config['transformer_epochs'],
                save_path=os.path.join(self.config['model_dir'], 'transformer_password_generator.pth')
            )
            self.models['transformer'] = transformer_trainer
        
        if 'passgan' in self.config['models_to_train']:
            print("\n" + "-"*60)
            print("Training PassGAN Model")
            print("-"*60)
            
            # Load raw passwords
            with open(os.path.join(self.config['preprocessed_dir'], 'passwords_raw.txt'), 'r', encoding='utf-8') as f:
                passwords = [line.strip() for line in f if line.strip()]
            
            from models.passgan_model import PasswordGANDataset
            gan_dataset = PasswordGANDataset(passwords, vocab_data['char_to_idx'], seq_length=20)
            gan_loader = DataLoader(gan_dataset, batch_size=64, shuffle=True, num_workers=0)
            
            generator = Generator(vocab_size, seq_length=20, latent_dim=128, hidden_dim=128)
            discriminator = Discriminator(vocab_size, seq_length=20, hidden_dim=128)
            
            gan_trainer = PassGANTrainer(generator, discriminator, self.device)
            gan_trainer.fit(
                gan_loader,
                epochs=self.config['gan_epochs'],
                save_dir=os.path.join(self.config['model_dir'], 'passgan')
            )
            self.models['passgan'] = gan_trainer
        
        print("\n✓ Model training completed successfully!")
    
    def generate_passwords(self):
        """Step 3: Generate passwords using trained models"""
        print("\n" + "="*80)
        print("STEP 3: PASSWORD GENERATION")
        print("="*80)
        
        # Load vocabulary
        with open(os.path.join(self.config['preprocessed_dir'], 'vocabulary.pkl'), 'rb') as f:
            vocab_data = pickle.load(f)
        
        char_to_idx = vocab_data['char_to_idx']
        idx_to_char = vocab_data['idx_to_char']
        
        all_generated = []
        
        for model_name, trainer in self.models.items():
            print(f"\nGenerating passwords with {model_name.upper()} model...")
            
            start_time = time.time()
            
            if model_name == 'passgan':
                passwords = trainer.generate_passwords(
                    idx_to_char,
                    num_passwords=self.config['num_passwords_per_model'],
                    max_length=self.config['max_length']
                )
            else:
                passwords = trainer.generate_passwords(
                    char_to_idx, idx_to_char,
                    num_passwords=self.config['num_passwords_per_model'],
                    max_length=self.config['max_length'],
                    temperature=self.config.get('temperature', 1.0),
                    top_k=self.config.get('top_k', 10)
                )
            
            generation_time = time.time() - start_time
            
            print(f"Generated {len(passwords)} passwords in {generation_time:.2f} seconds")
            print(f"Speed: {len(passwords)/generation_time:.2f} passwords/second")
            
            # Save generated passwords
            output_file = os.path.join(self.config['generated_dir'], f'{model_name}_passwords.txt')
            os.makedirs(self.config['generated_dir'], exist_ok=True)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                for pwd in passwords:
                    f.write(pwd + '\n')
            
            print(f"Saved to {output_file}")
            
            all_generated.extend(passwords)
        
        # Combine all generated passwords
        combined_file = os.path.join(self.config['generated_dir'], 'all_combined_passwords.txt')
        with open(combined_file, 'w', encoding='utf-8') as f:
            for pwd in set(all_generated):  # Remove duplicates
                f.write(pwd + '\n')
        
        print(f"\n✓ Combined {len(set(all_generated))} unique passwords saved to {combined_file}")
    
    def crack_passwords(self):
        """Step 4: Attempt to crack target files"""
        print("\n" + "="*80)
        print("STEP 4: PASSWORD CRACKING")
        print("="*80)
        
        # Initialize cracker
        self.cracker = PasswordCracker(self.config['target_dir'])
        
        # Find encrypted files
        files = self.cracker.find_encrypted_files()
        print(f"\nFound {len(files['pdf'])} PDF files and {len(files['docx'])} DOCX files")
        
        # Load generated passwords
        combined_file = os.path.join(self.config['generated_dir'], 'all_combined_passwords.txt')
        with open(combined_file, 'r', encoding='utf-8') as f:
            passwords = [line.strip() for line in f if line.strip()]
        
        print(f"Loaded {len(passwords)} generated passwords")
        
        # Crack files
        results = self.cracker.crack_files_parallel(files, passwords)
        
        # Generate report
        report = self.cracker.generate_report(results, len(passwords))
        self.cracker.print_report(report)
        
        # Save report
        report_path = os.path.join(self.config['results_dir'], 'cracking_report.pkl')
        self.cracker.save_report(report, report_path)
        
        return results
    
    def evaluate_performance(self, cracking_results: Dict):
        """Step 5: Evaluate and compare model performance"""
        print("\n" + "="*80)
        print("STEP 5: EVALUATION AND COMPARISON")
        print("="*80)
        
        # Load vocabulary
        with open(os.path.join(self.config['preprocessed_dir'], 'vocabulary.pkl'), 'rb') as f:
            vocab_data = pickle.load(f)
        
        model_reports = {}
        
        for model_name in self.models.keys():
            print(f"\n{'-'*60}")
            print(f"Evaluating {model_name.upper()} model")
            print(f"{'-'*60}")
            
            # Load generated passwords
            pwd_file = os.path.join(self.config['generated_dir'], f'{model_name}_passwords.txt')
            with open(pwd_file, 'r', encoding='utf-8') as f:
                generated = [line.strip() for line in f if line.strip()]
            
            # Generate report
            report = self.evaluator.generate_report(
                model_name, generated, cracking_results, 1.0  # Placeholder time
            )
            
            self.evaluator.print_report(report)
            model_reports[model_name] = report
            
            # Save individual report
            report_path = os.path.join(self.config['results_dir'], f'{model_name}_eval.pkl')
            self.evaluator.save_report(report, report_path)
        
        # Compare models
        print(f"\n{'='*60}")
        print("MODEL COMPARISON")
        print(f"{'='*60}")
        
        comparison = self.evaluator.compare_models(model_reports)
        
        # Print comparison
        print(f"\n{'Model':<15} {'Coverage %':<12} {'Avg Guesses':<12} {'Speed (p/s)':<12} {'Diversity %':<12}")
        print("-" * 60)
        for i, model in enumerate(comparison['models']):
            print(f"{model:<15} "
                  f"{comparison['coverage'][i]:<12.2f} "
                  f"{comparison['avg_guesses'][i]:<12.2f} "
                  f"{comparison['generation_speed'][i]:<12.2f} "
                  f"{comparison['diversity_score'][i]:<12.2f}")
        
        # Plot comparison
        plot_path = os.path.join(self.config['results_dir'], 'model_comparison.png')
        self.evaluator.plot_model_comparison(comparison, save_path=plot_path)
        print(f"\nComparison plot saved to {plot_path}")
        
        print("\n✓ Evaluation completed successfully!")
    
    def run_full_pipeline(self):
        """Run the complete pipeline"""
        print("\n" + "="*80)
        print("AI-POWERED PASSWORD CRACKING PIPELINE")
        print("="*80)
        print(f"Target: {self.config['target_dir']}")
        print(f"Models: {', '.join(self.config['models_to_train'])}")
        print("="*80)
        
        start_time = time.time()
        
        try:
            # Step 1: Preprocessing
            if self.config.get('run_preprocessing', True):
                self.run_preprocessing()
            
            # Step 2: Training
            if self.config.get('run_training', True):
                self.train_models()
            
            # Step 3: Generation
            if self.config.get('run_generation', True):
                self.generate_passwords()
            
            # Step 4: Cracking
            if self.config.get('run_cracking', True):
                cracking_results = self.crack_passwords()
            else:
                cracking_results = {}
            
            # Step 5: Evaluation
            if self.config.get('run_evaluation', True) and cracking_results:
                self.evaluate_performance(cracking_results)
            
            elapsed_time = time.time() - start_time
            
            print("\n" + "="*80)
            print("PIPELINE COMPLETED SUCCESSFULLY!")
            print("="*80)
            print(f"Total time: {elapsed_time:.2f} seconds ({elapsed_time/60:.2f} minutes)")
            print(f"Results saved to: {self.config['results_dir']}")
            print("="*80)
            
        except Exception as e:
            print(f"\n✗ Pipeline failed with error: {e}")
            import traceback
            traceback.print_exc()


def create_default_config():
    """Create default configuration"""
    base_path = r"c:\Users\91902\Documents\AI_grand_challenge"
    
    config = {
        # Paths
        'rockyou_path': os.path.join(base_path, 'dataset', 'rockyou_passwords'),
        'pwned_path': os.path.join(base_path, 'dataset', 'pawned_password', 
                                   'part-00000-abca9f4b-5795-47ee-8382-f523480a532f.csv'),
        'target_dir': os.path.join(base_path, 'dataset', 'test_files', 'Level1', 'Level1'),
        'preprocessed_dir': os.path.join(base_path, 'preprocessed_data'),
        'model_dir': os.path.join(base_path, 'models', 'saved_models'),
        'generated_dir': os.path.join(base_path, 'generated_passwords'),
        'results_dir': os.path.join(base_path, 'results'),
        
        # Data parameters
        'min_length': 4,
        'max_length': 20,
        'seq_length': 15,
        
        # Model selection
        'models_to_train': ['lstm', 'gru', 'transformer', 'passgan'],
        
        # Training parameters
        'lstm_epochs': 20,
        'gru_epochs': 20,
        'transformer_epochs': 15,
        'gan_epochs': 100,
        
        # Generation parameters
        'num_passwords_per_model': 50000,
        'temperature': 1.0,
        'top_k': 10,
        
        # Pipeline control
        'run_preprocessing': True,
        'run_training': True,
        'run_generation': True,
        'run_cracking': True,
        'run_evaluation': True,
    }
    
    return config


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='AI-Powered Password Cracking Pipeline')
    parser.add_argument('--skip-preprocessing', action='store_true', 
                       help='Skip preprocessing step')
    parser.add_argument('--skip-training', action='store_true',
                       help='Skip training step')
    parser.add_argument('--models', nargs='+', 
                       choices=['lstm', 'gru', 'transformer', 'passgan'],
                       help='Models to train (default: all)')
    parser.add_argument('--num-passwords', type=int, default=50000,
                       help='Number of passwords per model (default: 50000)')
    
    args = parser.parse_args()
    
    # Create configuration
    config = create_default_config()
    
    # Update based on arguments
    if args.skip_preprocessing:
        config['run_preprocessing'] = False
    if args.skip_training:
        config['run_training'] = False
    if args.models:
        config['models_to_train'] = args.models
    if args.num_passwords:
        config['num_passwords_per_model'] = args.num_passwords
    
    # Run pipeline
    pipeline = PasswordCrackingPipeline(config)
    pipeline.run_full_pipeline()


if __name__ == "__main__":
    main()
