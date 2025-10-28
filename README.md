# AI-Powered Password Cracking System

A comprehensive AI-based password cracking system that uses multiple deep learning models (LSTM, GRU, Transformer, and PassGAN) to generate and test passwords against encrypted PDF and DOCX files.

## 🎯 Features

### Multiple AI Models
1. **LSTM (Long Short-Term Memory)** - Captures sequential dependencies and character patterns
2. **GRU (Gated Recurrent Unit)** - Learns repetition, capitalization, and numeric patterns
3. **Transformer (GPT-like)** - Better context understanding for substitutions and long-range patterns
4. **PassGAN** - Generative Adversarial Network for realistic password generation

### Advanced Features
- ✅ Comprehensive data preprocessing with feature engineering
- ✅ Character-level language modeling
- ✅ Multiple generation strategies (temperature, top-k sampling)
- ✅ Parallel password cracking engine for PDF and DOCX files
- ✅ Detailed evaluation metrics (coverage, efficiency, diversity)
- ✅ Model comparison and visualization
- ✅ Complete reporting system

## 📋 Requirements

### Python Version
- Python 3.8 or higher

### Dependencies
Install all required packages:
```bash
pip install -r requirements.txt
```

### Required Packages
- torch>=2.0.0
- numpy>=1.24.0
- pandas>=2.0.0
- scikit-learn>=1.3.0
- matplotlib>=3.7.0
- seaborn>=0.12.0
- tqdm>=4.65.0
- pikepdf>=8.0.0
- msoffcrypto-tool>=5.0.0
- python-docx>=1.0.0
- PyPDF2>=3.0.0
- transformers>=4.30.0
- tensorboard>=2.13.0

## 🚀 Quick Start

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Run the Complete Pipeline
```powershell
python main_pipeline.py
```

This will:
1. Preprocess password datasets (RockYou + Pwned Passwords)
2. Train all four AI models
3. Generate passwords using each model
4. Attempt to crack files in `dataset/test_files/Level1/Level1`
5. Evaluate and compare model performance

## 📂 Project Structure

```
AI_grand_challenge/
│
├── dataset/
│   ├── rockyou_passwords/       # RockYou password dataset
│   ├── pawned_password/         # Pwned passwords dataset
│   └── test_files/
│       └── Level1/Level1/       # Target encrypted files (PDF/DOCX)
│
├── models/
│   ├── lstm_model.py           # LSTM/GRU implementation
│   ├── transformer_model.py    # Transformer (GPT-like) implementation
│   └── passgan_model.py        # PassGAN implementation
│
├── data_preprocessing.py       # Data preprocessing pipeline
├── password_cracker.py         # Password cracking engine
├── evaluation.py               # Evaluation metrics and reporting
├── main_pipeline.py           # Main orchestrator
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## 🔧 Usage

### Run Complete Pipeline
```powershell
python main_pipeline.py
```

### Run Specific Models Only
```powershell
python main_pipeline.py --models lstm transformer
```

### Skip Preprocessing (if already done)
```powershell
python main_pipeline.py --skip-preprocessing
```

### Skip Training (use existing models)
```powershell
python main_pipeline.py --skip-training
```

### Generate More Passwords
```powershell
python main_pipeline.py --num-passwords 100000
```

### Run Individual Components

#### 1. Data Preprocessing Only
```powershell
python data_preprocessing.py
```

#### 2. Train LSTM/GRU Models
```powershell
python models/lstm_model.py
```

#### 3. Train Transformer Model
```powershell
python models/transformer_model.py
```

#### 4. Train PassGAN Model
```powershell
python models/passgan_model.py
```

#### 5. Test Password Cracking
```powershell
python password_cracker.py
```

#### 6. Evaluate Results
```powershell
python evaluation.py
```

## 📊 Pipeline Stages

### Stage 1: Data Preprocessing
- Loads RockYou and Pwned password datasets
- Cleans and normalizes passwords
- Filters by length (4-20 characters)
- Removes duplicates and invalid characters
- Builds character vocabulary
- Creates training sequences
- Splits into train/validation/test sets (80%/10%/10%)

**Output:**
- `preprocessed_data/X_train.npy`, `y_train.npy`
- `preprocessed_data/X_val.npy`, `y_val.npy`
- `preprocessed_data/X_test.npy`, `y_test.npy`
- `preprocessed_data/vocabulary.pkl`
- `preprocessed_data/passwords_raw.txt`

### Stage 2: Model Training

#### LSTM Model
- Character-level sequence prediction
- 2 layers, 256 hidden units
- Embedding dimension: 128
- Dropout: 0.3
- Training: 20 epochs

#### GRU Model
- Similar to LSTM but with GRU cells
- Faster training than LSTM
- Better for shorter sequences

#### Transformer Model
- GPT-like decoder architecture
- 4 layers, 8 attention heads
- Hidden dimension: 256
- Better context understanding
- Training: 15 epochs

#### PassGAN Model
- Generator: 5 residual blocks
- Discriminator: 3 convolutional layers
- Latent dimension: 128
- Adversarial training: 100 epochs

**Output:**
- `models/saved_models/lstm_password_generator.pth`
- `models/saved_models/gru_password_generator.pth`
- `models/saved_models/transformer_password_generator.pth`
- `models/saved_models/passgan/passgan_epoch_*.pth`

### Stage 3: Password Generation
- Each model generates 50,000 passwords (configurable)
- Uses temperature sampling and top-k selection
- Combines all generated passwords
- Removes duplicates

**Output:**
- `generated_passwords/lstm_passwords.txt`
- `generated_passwords/gru_passwords.txt`
- `generated_passwords/transformer_passwords.txt`
- `generated_passwords/passgan_passwords.txt`
- `generated_passwords/all_combined_passwords.txt`

### Stage 4: Password Cracking
- Scans target directory for encrypted files
- Tests each password against each file
- Supports PDF and DOCX formats
- Tracks attempts and success rate

**Output:**
- `results/cracking_report.pkl`
- `results/cracking_report.txt`

### Stage 5: Evaluation
- **Coverage**: % of target passwords found
- **Guess Efficiency**: Average attempts per crack
- **Generation Speed**: Passwords generated per second
- **Diversity**: Unique ratio, character entropy
- **Strength Distribution**: Password complexity analysis

**Output:**
- `results/lstm_eval.pkl`
- `results/gru_eval.pkl`
- `results/transformer_eval.pkl`
- `results/passgan_eval.pkl`
- `results/model_comparison.png`

## 📈 Evaluation Metrics

### 1. Coverage
Percentage of target passwords successfully cracked:
```
Coverage = (Cracked Passwords / Total Target Passwords) × 100%
```

### 2. Guess Efficiency
Average number of attempts needed to crack a password:
```
Efficiency = Average(Attempts for each cracked password)
```

### 3. Generation Speed
How fast the model generates passwords:
```
Speed = Passwords Generated / Time Elapsed (passwords/second)
```

### 4. Diversity Score
Uniqueness and variety in generated passwords:
- **Unique Ratio**: % of unique passwords
- **Character Entropy**: Shannon entropy of character distribution
- **Length Variance**: Variance in password lengths

### 5. Strength Distribution
Classification by password strength:
- Very Weak: < 6 chars, no variety
- Weak: 6-8 chars, limited variety
- Medium: 8-12 chars, some variety
- Strong: 12-16 chars, good variety
- Very Strong: > 16 chars, excellent variety

## 🎓 Model Comparison

| Model       | Strengths                          | Best For                     |
|-------------|-----------------------------------|------------------------------|
| LSTM        | Sequential patterns, repetitions  | Common password patterns     |
| GRU         | Faster training, capitalization   | Quick password generation    |
| Transformer | Long-range dependencies          | Complex substitution patterns|
| PassGAN     | Realistic distributions          | Novel password variations    |

## ⚠️ Important Notes

### Hardware Requirements
- **Minimum**: 8GB RAM, CPU only (slow training)
- **Recommended**: 16GB RAM, NVIDIA GPU with CUDA support
- GPU training is 10-50x faster than CPU

### Training Time Estimates
On GPU (NVIDIA RTX 3060):
- LSTM/GRU: ~1-2 hours
- Transformer: ~2-3 hours
- PassGAN: ~4-6 hours

On CPU:
- LSTM/GRU: ~10-20 hours
- Transformer: ~20-30 hours
- PassGAN: ~40-60 hours

### Dataset Size
- RockYou: ~2.2 million passwords
- Pwned: ~6,800 passwords
- After cleaning: ~1-2 million unique passwords

## 🔒 Legal and Ethical Considerations

⚠️ **IMPORTANT**: This tool is for EDUCATIONAL and RESEARCH purposes only.

- Only use on files you own or have explicit permission to access
- Unauthorized access to protected files is illegal
- Check local laws regarding password cracking tools
- This project is for learning AI/ML techniques

## 🐛 Troubleshooting

### "Import torch could not be resolved"
```powershell
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### "pikepdf not found"
```powershell
pip install pikepdf
```

### "msoffcrypto-tool not found"
```powershell
pip install msoffcrypto-tool
```

### Out of Memory Error
- Reduce batch size in model files
- Use fewer passwords for training
- Close other applications

### CUDA not available
- Install CUDA toolkit
- Or train on CPU (will be slower)

## 📚 References

1. **PassGAN**: Melicher et al., "PassGAN: A Deep Learning Approach for Password Guessing" (2018)
2. **Attention Is All You Need**: Vaswani et al. (2017)
3. **LSTM**: Hochreiter & Schmidhuber (1997)

## 🤝 Contributing

This is an educational project. Feel free to:
- Report issues
- Suggest improvements
- Add new models
- Improve documentation

## 📝 License

This project is for educational purposes. Use responsibly.

## 👨‍💻 Author

Created for AI Grand Challenge - Password Recovery System

---

**Remember**: Always use this tool ethically and legally! 🔐
