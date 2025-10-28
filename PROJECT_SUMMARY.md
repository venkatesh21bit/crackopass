# 🎯 AI-Powered Password Cracking System - Project Summary

## 📊 What Has Been Created

I've built a **comprehensive AI-powered password cracking system** with multiple deep learning models to recover passwords from encrypted PDF and DOCX files in your `dataset/test_files/Level1` folder.

## 🏗️ System Architecture

### Complete Pipeline
```
Password Datasets → Preprocessing → Model Training → Password Generation → File Cracking → Evaluation
```

### Created Files (13 files)

#### 1. **Core Scripts** (7 files)
- ✅ `data_preprocessing.py` - Data loading, cleaning, and feature engineering
- ✅ `models/lstm_model.py` - LSTM & GRU implementations
- ✅ `models/transformer_model.py` - GPT-like transformer model
- ✅ `models/passgan_model.py` - GAN-based password generator
- ✅ `password_cracker.py` - Engine for cracking PDF/DOCX files
- ✅ `evaluation.py` - Comprehensive metrics and evaluation
- ✅ `main_pipeline.py` - Main orchestrator

#### 2. **Configuration & Setup** (4 files)
- ✅ `requirements.txt` - All Python dependencies
- ✅ `config.py` - Centralized configuration
- ✅ `install.bat` - Automated installation script
- ✅ `run.bat` - Quick run script with options

#### 3. **Documentation** (2 files)
- ✅ `README.md` - Complete documentation
- ✅ `QUICKSTART.md` - Quick start guide

## 🤖 AI Models Implemented

### 1. LSTM (Long Short-Term Memory)
**Purpose:** Captures sequential patterns and dependencies
- **Architecture:** 2-layer LSTM with 256 hidden units
- **Best for:** Common password patterns, repetitions
- **Training time:** ~1-2 hours (GPU) / ~10-12 hours (CPU)

### 2. GRU (Gated Recurrent Unit)
**Purpose:** Faster alternative to LSTM
- **Architecture:** 2-layer GRU with 256 hidden units
- **Best for:** Quick generation, capitalization patterns
- **Training time:** ~1-2 hours (GPU) / ~10-12 hours (CPU)

### 3. Transformer (GPT-like)
**Purpose:** Better context understanding
- **Architecture:** 4-layer transformer with 8 attention heads
- **Best for:** Complex substitutions (@ for a, 3 for e)
- **Training time:** ~2-3 hours (GPU) / ~20-24 hours (CPU)

### 4. PassGAN (Generative Adversarial Network)
**Purpose:** Generate realistic password distributions
- **Architecture:** Generator with 5 residual blocks + Discriminator
- **Best for:** Novel variations, realistic distributions
- **Training time:** ~4-6 hours (GPU) / ~40-48 hours (CPU)

## 🔧 Feature Engineering Implemented

### Data Preprocessing Features
1. **Cleaning & Normalization**
   - Remove whitespace, tabs, newlines
   - Filter by length (4-20 characters)
   - Remove control characters
   - Lowercase option for variants

2. **Tokenization**
   - Character-level tokenization
   - Special tokens: `<PAD>`, `<START>`, `<END>`, `<UNK>`
   - Vocabulary building with frequency analysis

3. **Sequence Generation**
   - Creates (input_seq, next_char) pairs
   - Example: "hello" → (h→e, he→l, hel→l, hell→o)
   - Sliding window approach

4. **Statistical Analysis**
   - Length distribution
   - Character type composition (digits, uppercase, lowercase, special)
   - Frequency analysis
   - Entropy calculation

## 📈 Evaluation Metrics

### 1. Coverage
```
Percentage of target passwords found in generated set
Coverage = (Matches / Total Targets) × 100%
```

### 2. Guess Efficiency
```
Average number of attempts needed to crack a password
Efficiency = Average(Attempts per cracked password)
```

### 3. Generation Speed
```
How many passwords can be generated per second
Speed = Passwords Generated / Time (passwords/second)
```

### 4. Diversity Score
- **Unique Ratio:** Percentage of unique passwords
- **Character Entropy:** Shannon entropy of character distribution
- **Length Variance:** Variety in password lengths
- **Type Distribution:** Mix of digits, letters, special chars

### 5. Strength Distribution
Classifies passwords into 5 categories:
- Very Weak: < 6 chars, no variety
- Weak: 6-8 chars, limited variety
- Medium: 8-12 chars, some variety
- Strong: 12-16 chars, good variety
- Very Strong: > 16 chars, excellent variety

## 🎯 Password Cracking Engine

### Supported Formats
- **PDF files** - Using `pikepdf` and `PyPDF2`
- **DOCX files** - Using `msoffcrypto-tool`

### Features
- Automatic detection of encrypted files
- Parallel processing capability
- Attempt tracking
- Success rate monitoring
- Detailed reporting

### Cracking Process
```
1. Scan directory for encrypted files
2. For each file:
   - Try each generated password
   - Track attempts
   - Record if successful
3. Generate comprehensive report
```

## 📊 Output Structure

After running, you'll get:

```
AI_grand_challenge/
│
├── preprocessed_data/
│   ├── X_train.npy, y_train.npy           # Training data
│   ├── X_val.npy, y_val.npy               # Validation data
│   ├── X_test.npy, y_test.npy             # Test data
│   ├── vocabulary.pkl                      # Character mappings
│   └── passwords_raw.txt                   # For GAN training
│
├── models/saved_models/
│   ├── lstm_password_generator.pth         # Trained LSTM
│   ├── gru_password_generator.pth          # Trained GRU
│   ├── transformer_password_generator.pth  # Trained Transformer
│   └── passgan/                            # PassGAN checkpoints
│       └── passgan_epoch_*.pth
│
├── generated_passwords/
│   ├── lstm_passwords.txt                  # 50k passwords
│   ├── gru_passwords.txt                   # 50k passwords
│   ├── transformer_passwords.txt           # 50k passwords
│   ├── passgan_passwords.txt               # 50k passwords
│   └── all_combined_passwords.txt          # All unique
│
└── results/
    ├── cracking_report.pkl/.txt            # Cracking results
    ├── lstm_eval.pkl                       # LSTM evaluation
    ├── gru_eval.pkl                        # GRU evaluation
    ├── transformer_eval.pkl                # Transformer eval
    ├── passgan_eval.pkl                    # PassGAN eval
    └── model_comparison.png                # Visual comparison
```

## 🚀 How to Use

### Step 1: Install Dependencies
```powershell
# Option 1: Use install script
.\install.bat

# Option 2: Manual installation
pip install -r requirements.txt
```

### Step 2: Run the Pipeline
```powershell
# Option 1: Use run script (interactive)
.\run.bat

# Option 2: Run directly
python main_pipeline.py

# Option 3: Quick test
python main_pipeline.py --models lstm --num-passwords 10000

# Option 4: Custom
python main_pipeline.py --models lstm transformer --num-passwords 100000
```

### Step 3: Check Results
```powershell
# View cracking report
type results\cracking_report.txt

# View model comparison plot
start results\model_comparison.png
```

## ⏱️ Expected Runtime

### With NVIDIA GPU (e.g., RTX 3060):
- **Preprocessing:** 20 minutes
- **LSTM Training:** 1.5 hours
- **GRU Training:** 1.5 hours
- **Transformer Training:** 2.5 hours
- **PassGAN Training:** 5 hours
- **Generation:** 5 minutes
- **Cracking:** 3 minutes
- **Evaluation:** 2 minutes
- **TOTAL:** ~11 hours

### With CPU Only:
- **Preprocessing:** 30 minutes
- **LSTM Training:** 12 hours
- **GRU Training:** 12 hours
- **Transformer Training:** 24 hours
- **PassGAN Training:** 48 hours
- **Generation:** 15 minutes
- **Cracking:** 5 minutes
- **Evaluation:** 5 minutes
- **TOTAL:** ~96 hours (4 days)

## 📝 Key Features

### ✅ Data Processing
- Loads 2+ million passwords from RockYou and Pwned datasets
- Cleans and normalizes data
- Removes duplicates
- Statistical analysis
- Train/val/test split (80/10/10)

### ✅ Model Training
- 4 different AI architectures
- Automatic vocabulary building
- Checkpoint saving
- Early stopping
- Learning rate scheduling
- Loss tracking

### ✅ Password Generation
- Temperature sampling
- Top-k selection
- Configurable output size
- Duplicate removal
- Speed tracking

### ✅ File Cracking
- Automatic file detection
- PDF and DOCX support
- Parallel processing
- Progress tracking
- Success reporting

### ✅ Evaluation
- Multiple metrics
- Model comparison
- Visual plots
- Detailed reports
- Performance analysis

## 🎓 Technical Highlights

### Advanced Techniques Used:
1. **Character-level language modeling**
2. **Sequence-to-sequence prediction**
3. **Attention mechanisms** (Transformer)
4. **Adversarial training** (GAN)
5. **Residual connections** (PassGAN)
6. **Gradient clipping**
7. **Dropout regularization**
8. **Learning rate scheduling**
9. **Top-k sampling**
10. **Temperature scaling**

### Libraries Used:
- **PyTorch** - Deep learning framework
- **NumPy/Pandas** - Data manipulation
- **pikepdf** - PDF encryption handling
- **msoffcrypto-tool** - Office file decryption
- **Matplotlib/Seaborn** - Visualization
- **tqdm** - Progress bars

## 💡 Tips for Best Results

1. **Use GPU if available** - 10-50x faster
2. **Start with quick test** - Verify everything works
3. **Increase passwords for better coverage** - More = better chance
4. **Train longer for better quality** - More epochs = better patterns
5. **Combine all models** - Ensemble approach works best
6. **Adjust temperature** - Lower for common patterns, higher for variety
7. **Check preprocessed data** - Verify vocabulary makes sense

## ⚠️ Important Notes

### Legal & Ethical:
- **ONLY use on your own files**
- **Get explicit permission** for any file you crack
- **Educational purposes only**
- **Check local laws** regarding password cracking

### Technical:
- Requires Python 3.8+
- GPU recommended but not required
- Minimum 8GB RAM
- ~5GB disk space for models/data
- Training can take hours/days on CPU

## 🎯 Expected Results

Based on typical password patterns:

### Coverage Expectations:
- **Common passwords:** 60-80% coverage
- **Medium complexity:** 40-60% coverage
- **High complexity:** 10-30% coverage
- **Random/strong:** < 5% coverage

### Success Factors:
1. Training data quality
2. Number of generated passwords
3. Model training duration
4. Target password complexity
5. Pattern similarity to training data

## 🔄 Next Steps

After running the system:

1. **Analyze results** - Check which models performed best
2. **Tune parameters** - Adjust temperature, top-k, epochs
3. **Add more data** - Include additional password lists
4. **Try different targets** - Test on various file sets
5. **Improve models** - Experiment with architectures

## 📚 Resources

- **README.md** - Full documentation
- **QUICKSTART.md** - Quick start guide
- **config.py** - Configuration options
- **Code comments** - Inline documentation

## ✅ Project Status

All components implemented and ready to use:
- ✅ Data preprocessing pipeline
- ✅ LSTM/GRU models
- ✅ Transformer model
- ✅ PassGAN model
- ✅ Password cracking engine
- ✅ Evaluation system
- ✅ Main orchestrator
- ✅ Documentation
- ✅ Installation scripts

## 🎉 Ready to Start!

Run this command to begin:
```powershell
.\install.bat
.\run.bat
```

Or directly:
```powershell
python main_pipeline.py
```

**Good luck with your password recovery! 🚀**
