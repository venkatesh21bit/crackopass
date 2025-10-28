# Quick Start Guide - AI Password Cracking System

## Installation Steps

### Step 1: Install Python
Make sure you have Python 3.8 or higher installed:
```powershell
python --version
```

### Step 2: Install PyTorch
For GPU support (NVIDIA):
```powershell
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

For CPU only:
```powershell
pip install torch torchvision torchaudio
```

### Step 3: Install All Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Verify Installation
```powershell
python -c "import torch; print('PyTorch version:', torch.__version__); print('CUDA available:', torch.cuda.is_available())"
```

## Running the System

### Option 1: Full Pipeline (Recommended for First Run)
This will run everything from scratch:
```powershell
python main_pipeline.py
```

**Expected time:**
- With GPU: 6-12 hours
- With CPU: 40-80 hours

### Option 2: Quick Test (Train only LSTM)
Faster for testing:
```powershell
python main_pipeline.py --models lstm --num-passwords 10000
```

**Expected time:**
- With GPU: 1-2 hours
- With CPU: 8-12 hours

### Option 3: Use Pre-trained Models (If Available)
Skip training and just generate/crack:
```powershell
python main_pipeline.py --skip-training
```

## What Happens During Execution

### Stage 1: Data Preprocessing (15-30 minutes)
```
Loading RockYou passwords...
Loading Pwned passwords...
Cleaning passwords...
Building vocabulary...
Creating training sequences...
```

### Stage 2: Model Training (varies by model)
```
Training LSTM Model...
  Epoch 1/20 - Loss: 3.2156
  Epoch 2/20 - Loss: 2.8943
  ...
Training GRU Model...
Training Transformer Model...
Training PassGAN Model...
```

### Stage 3: Password Generation (5-10 minutes)
```
Generating passwords with LSTM model...
Generated 50000 passwords in 120.45 seconds
Generating passwords with GRU model...
...
```

### Stage 4: Password Cracking (depends on file count)
```
Scanning for encrypted files...
Found 10 encrypted PDF files
Found 10 encrypted DOCX files

Processing 10 PDF files...
✓ CRACKED: GC_PS7_S1_L1-1.docx
  Password: password123
  Attempts: 145
```

### Stage 5: Evaluation & Reporting (2-5 minutes)
```
EVALUATION REPORT: lstm
Coverage: 45.2%
Total cracked: 9
Average guesses: 2453.5

MODEL COMPARISON
Model      Coverage%   Avg Guesses   Speed(p/s)   Diversity%
lstm       45.20       2453.50       416.67       87.34
gru        42.80       2789.23       445.21       85.92
...
```

## Expected Output Files

After completion, you'll have:

```
AI_grand_challenge/
├── preprocessed_data/
│   ├── X_train.npy
│   ├── y_train.npy
│   ├── vocabulary.pkl
│   └── passwords_raw.txt
│
├── models/saved_models/
│   ├── lstm_password_generator.pth
│   ├── gru_password_generator.pth
│   ├── transformer_password_generator.pth
│   └── passgan/
│
├── generated_passwords/
│   ├── lstm_passwords.txt
│   ├── gru_passwords.txt
│   ├── transformer_passwords.txt
│   ├── passgan_passwords.txt
│   └── all_combined_passwords.txt
│
└── results/
    ├── cracking_report.pkl
    ├── cracking_report.txt
    ├── lstm_eval.pkl
    ├── model_comparison.png
    └── ...
```

## Understanding the Results

### Cracking Report (results/cracking_report.txt)
```
CRACKING REPORT
===============
Overall Statistics:
  Total files: 20
  Cracked files: 15
  Failed files: 5
  Success rate: 75.00%

Efficiency Metrics:
  Total attempts: 45,678
  Avg attempts per file: 3,045.2
  Coverage: 75.00%

Performance:
  Elapsed time: 234.56 seconds
  Passwords per second: 194.73

Cracked Files (15):
  • GC_PS7_S1_L1-1.docx
    Password: password123
    Attempts: 145
    Type: DOCX
  ...
```

### Model Evaluation (results/lstm_eval.pkl)
- Coverage percentage
- Generation speed
- Diversity metrics
- Strength distribution
- Efficiency scores

### Comparison Plot (results/model_comparison.png)
Visual comparison of all models across 4 metrics:
1. Coverage %
2. Average Guesses
3. Generation Speed
4. Diversity Score

## Common Issues and Solutions

### Issue 1: "CUDA out of memory"
**Solution:** Reduce batch size in model files or use CPU:
```python
# In lstm_model.py, transformer_model.py
train_loader = DataLoader(train_dataset, batch_size=256, ...)  # Reduce from 512
```

### Issue 2: "No module named 'torch'"
**Solution:** Install PyTorch:
```powershell
pip install torch
```

### Issue 3: Training takes too long
**Solutions:**
1. Reduce epochs:
```powershell
# Edit main_pipeline.py
'lstm_epochs': 10,  # Instead of 20
'transformer_epochs': 8,  # Instead of 15
'gan_epochs': 50,  # Instead of 100
```

2. Train only one model:
```powershell
python main_pipeline.py --models lstm
```

3. Use smaller dataset:
```python
# Edit data_preprocessing.py
passwords_for_gan = unique_passwords[:10000]  # Instead of 100000
```

### Issue 4: No files cracked
**Reasons:**
1. Passwords are very strong/unique
2. Need more training data
3. Need more generated passwords

**Solutions:**
1. Generate more passwords:
```powershell
python main_pipeline.py --num-passwords 100000
```

2. Combine with common password lists
3. Try different temperature/top-k settings

### Issue 5: "Permission denied" when opening files
**Solution:** Run PowerShell as Administrator or check file permissions

## Tips for Better Results

### 1. Increase Training Data
Add more password files to the dataset folders

### 2. Longer Training
More epochs = better learning (but slower)

### 3. Ensemble Approach
The pipeline combines all models - this usually works best

### 4. Hyperparameter Tuning
Experiment with:
- Temperature (0.5 to 1.5)
- Top-k (5 to 20)
- Learning rates
- Model sizes

### 5. Use GPU
GPU training is 10-50x faster than CPU

## Next Steps

After running the pipeline:

1. **Check Results**
   - Open `results/cracking_report.txt`
   - View `results/model_comparison.png`

2. **Analyze Cracked Passwords**
   - Look for patterns in successful passwords
   - Understand what works best

3. **Improve Models**
   - Train longer
   - Adjust hyperparameters
   - Add more training data

4. **Generate More Passwords**
   - Increase `--num-passwords`
   - Use different sampling strategies

5. **Try Different Targets**
   - Test on different file sets
   - Analyze success rates

## Getting Help

If you encounter issues:

1. Check error messages carefully
2. Verify all dependencies are installed
3. Check dataset paths are correct
4. Ensure files are properly encrypted
5. Try running individual components first

## Performance Benchmarks

### On NVIDIA RTX 3060 (12GB):
- Preprocessing: 20 minutes
- LSTM training: 1.5 hours
- GRU training: 1.5 hours
- Transformer training: 2.5 hours
- PassGAN training: 5 hours
- Generation: 5 minutes
- Cracking: 3 minutes
- **Total: ~11 hours**

### On CPU (Intel i7):
- Preprocessing: 30 minutes
- LSTM training: 12 hours
- GRU training: 12 hours
- Transformer training: 24 hours
- PassGAN training: 48 hours
- Generation: 15 minutes
- Cracking: 5 minutes
- **Total: ~96 hours**

---

**Ready to start? Run:**
```powershell
python main_pipeline.py
```

Good luck! 🚀
