# 🔧 Troubleshooting Guide

Common issues and solutions for the AI Password Cracking System

## 📋 Table of Contents
1. [Installation Issues](#installation-issues)
2. [Training Issues](#training-issues)
3. [Memory Issues](#memory-issues)
4. [Cracking Issues](#cracking-issues)
5. [Performance Issues](#performance-issues)
6. [Data Issues](#data-issues)

---

## Installation Issues

### Problem: "Python is not recognized"
**Symptoms:**
```
'python' is not recognized as an internal or external command
```

**Solutions:**
1. Install Python 3.8+ from https://www.python.org/
2. Make sure to check "Add Python to PATH" during installation
3. Restart PowerShell after installation

**Verify:**
```powershell
python --version
```

---

### Problem: "pip install fails"
**Symptoms:**
```
ERROR: Could not find a version that satisfies the requirement torch
```

**Solutions:**
1. Upgrade pip:
```powershell
python -m pip install --upgrade pip
```

2. Install PyTorch separately:
```powershell
# For GPU
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CPU
pip install torch torchvision torchaudio
```

3. Then install other requirements:
```powershell
pip install -r requirements.txt
```

---

### Problem: "pikepdf installation fails"
**Symptoms:**
```
ERROR: Failed building wheel for pikepdf
```

**Solutions:**
1. Install Microsoft Visual C++ Build Tools
2. Or use conda:
```powershell
conda install -c conda-forge pikepdf
```

3. Alternative: Use PyPDF2 only (less features but works):
```powershell
pip install PyPDF2
```

---

## Training Issues

### Problem: "CUDA out of memory"
**Symptoms:**
```
RuntimeError: CUDA out of memory. Tried to allocate XXX MiB
```

**Solutions:**
1. Reduce batch size in model files:
```python
# In lstm_model.py, transformer_model.py
train_loader = DataLoader(train_dataset, batch_size=256, ...)  # Reduce from 512
```

2. Train on CPU instead:
```python
# In main_pipeline.py or config.py
DEVICE = 'cpu'
```

3. Train models one at a time:
```powershell
python main_pipeline.py --models lstm
python main_pipeline.py --models gru --skip-preprocessing
```

4. Close other GPU applications

---

### Problem: "Training is very slow"
**Symptoms:**
- Each epoch takes hours
- Progress bar barely moves

**Solutions:**
1. Check if using GPU:
```python
import torch
print(torch.cuda.is_available())  # Should be True
print(torch.cuda.get_device_name(0))  # Should show your GPU
```

2. Reduce dataset size:
```python
# In data_preprocessing.py
unique_passwords = unique_passwords[:100000]  # Use subset
```

3. Reduce epochs:
```python
# In config.py
LSTM_CONFIG['epochs'] = 10  # Instead of 20
```

4. Use smaller models:
```python
# In lstm_model.py
lstm_model = LSTMPasswordGenerator(
    vocab_size=vocab_size,
    embedding_dim=64,      # Reduced from 128
    hidden_dim=128,        # Reduced from 256
    num_layers=1,          # Reduced from 2
)
```

---

### Problem: "Loss is not decreasing"
**Symptoms:**
```
Epoch 10/20 - Loss: 4.2156
Epoch 11/20 - Loss: 4.2134
Epoch 12/20 - Loss: 4.2189
```

**Solutions:**
1. Increase learning rate:
```python
# In model files
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)  # Increased from 0.001
```

2. Train longer (more epochs)

3. Check data quality:
```powershell
python data_preprocessing.py
# Review the analysis output
```

4. Try different model architecture

---

## Memory Issues

### Problem: "Out of RAM"
**Symptoms:**
```
MemoryError: Unable to allocate array
```

**Solutions:**
1. Close other applications

2. Reduce data loaded at once:
```python
# In data_preprocessing.py
# Load files in chunks instead of all at once
```

3. Use 64-bit Python (not 32-bit)

4. Increase virtual memory (Windows):
   - System Properties → Advanced → Performance Settings → Advanced → Virtual Memory

---

### Problem: "Disk space full"
**Symptoms:**
```
OSError: [Errno 28] No space left on device
```

**Solutions:**
1. Free up disk space (need ~5GB minimum)

2. Change output directories to different drive:
```python
# In config.py
BASE_DIR = r"D:\AI_grand_challenge"  # Use different drive
```

3. Delete unnecessary files:
   - Old model checkpoints
   - Generated password files
   - Preprocessed data (can regenerate)

---

## Cracking Issues

### Problem: "No files found"
**Symptoms:**
```
Found 0 encrypted PDF files
Found 0 encrypted DOCX files
```

**Solutions:**
1. Check target directory path:
```python
# In config.py or main_pipeline.py
TARGET_DIR = r"c:\Users\91902\Documents\AI_grand_challenge\dataset\test_files\Level1\Level1"
```

2. Verify files exist:
```powershell
dir "c:\Users\91902\Documents\AI_grand_challenge\dataset\test_files\Level1\Level1"
```

3. Check file extensions (case-sensitive):
   - Should be .pdf or .docx (lowercase)

---

### Problem: "No passwords cracked"
**Symptoms:**
```
Cracked files: 0
Failed files: 20
Success rate: 0.00%
```

**Solutions:**
1. Generate more passwords:
```powershell
python main_pipeline.py --num-passwords 100000
```

2. Train longer:
```python
# In config.py
LSTM_CONFIG['epochs'] = 30  # More training
```

3. Check password complexity:
   - System works best on common patterns
   - Very strong random passwords are hard to crack

4. Add more training data

5. Try multiple runs with different temperatures:
```python
# In config.py
TEMPERATURE = 0.8  # Try 0.5, 0.8, 1.0, 1.2
```

---

### Problem: "msoffcrypto not found"
**Symptoms:**
```
WARNING: msoffcrypto-tool not installed. Cannot crack DOCX files.
```

**Solutions:**
1. Install msoffcrypto:
```powershell
pip install msoffcrypto-tool
```

2. If fails, try:
```powershell
pip install msoffcrypto-tool --no-cache-dir
```

3. Or use conda:
```powershell
conda install -c conda-forge msoffcrypto-tool
```

---

## Performance Issues

### Problem: "Generation is too slow"
**Symptoms:**
- Takes hours to generate 50k passwords
- Speed < 10 passwords/second

**Solutions:**
1. Use GPU:
```python
# Ensure model is on GPU
model = model.to('cuda')
```

2. Reduce max_length:
```python
# In config.py
MAX_PASSWORD_LENGTH = 15  # Instead of 20
```

3. Increase batch size for generation:
```python
# In model generation code
# Generate multiple passwords at once
```

4. Use faster model (GRU instead of Transformer)

---

### Problem: "Cracking takes too long"
**Symptoms:**
- Hours per file
- Extremely slow progress

**Solutions:**
1. Reduce number of passwords:
```powershell
python main_pipeline.py --num-passwords 10000
```

2. Use parallel processing:
```python
# In password_cracker.py
# Increase NUM_WORKERS if you have multiple cores
```

3. Test on fewer files first

4. Use smart ordering (most common passwords first)

---

## Data Issues

### Problem: "Vocabulary too large"
**Symptoms:**
```
Vocabulary size: 25000
CUDA out of memory during embedding
```

**Solutions:**
1. Filter rare characters:
```python
# In data_preprocessing.py
# Only keep characters that appear > N times
min_char_frequency = 100
```

2. Limit character set:
```python
# Keep only common ASCII
allowed_chars = set(string.ascii_letters + string.digits + "!@#$%^&*")
```

---

### Problem: "Dataset loading fails"
**Symptoms:**
```
Error reading file: UnicodeDecodeError
```

**Solutions:**
1. Use error handling:
```python
# In data_preprocessing.py
with open(file, 'r', encoding='utf-8', errors='ignore') as f:
    # Add errors='ignore'
```

2. Check file encoding:
```powershell
file -i filename.txt  # On Linux
# Or open in text editor and check encoding
```

3. Convert files to UTF-8

---

### Problem: "Passwords not loading"
**Symptoms:**
```
Loaded 0 passwords from RockYou
```

**Solutions:**
1. Check file paths:
```python
# In config.py
ROCKYOU_PATH = r"c:\Users\91902\Documents\AI_grand_challenge\dataset\rockyou_passwords"
```

2. Verify files exist:
```powershell
dir dataset\rockyou_passwords\*.txt\*.txt
```

3. Check file format:
   - RockYou format: "metadata password"
   - Pwned format: CSV with columns

---

## Quick Diagnostic Commands

### Check Installation
```powershell
python -c "import torch; import numpy; import pandas; print('All OK')"
```

### Check GPU
```powershell
python -c "import torch; print('CUDA:', torch.cuda.is_available())"
```

### Check Disk Space
```powershell
wmic logicaldisk get size,freespace,caption
```

### Check Memory Usage
```powershell
python -c "import psutil; print('RAM:', psutil.virtual_memory().percent, '%')"
```

### Test Single File Crack
```powershell
python password_cracker.py
```

### Test Preprocessing Only
```powershell
python data_preprocessing.py
```

### View Model Architecture
```powershell
python architecture_diagram.py
```

---

## Getting More Help

### Check Logs
Look for error messages in:
- Console output
- training_logs/ directory (if enabled)
- results/ directory

### Enable Debug Mode
```python
# In config.py
LOG_LEVEL = 'DEBUG'
SHOW_PROGRESS_BARS = True
```

### Test Components Individually
1. Test preprocessing:
```powershell
python data_preprocessing.py
```

2. Test model training:
```powershell
python models/lstm_model.py
```

3. Test cracking:
```powershell
python password_cracker.py
```

### Common Error Messages

| Error | Meaning | Solution |
|-------|---------|----------|
| `ModuleNotFoundError` | Package not installed | `pip install <package>` |
| `FileNotFoundError` | Path incorrect | Check file paths |
| `RuntimeError: CUDA` | GPU memory issue | Reduce batch size or use CPU |
| `MemoryError` | Out of RAM | Close apps or reduce data size |
| `OSError: [Errno 28]` | Disk full | Free up space |
| `KeyboardInterrupt` | User cancelled | Normal if you pressed Ctrl+C |

---

## Still Having Issues?

1. **Check system requirements:**
   - Python 3.8+
   - 8GB+ RAM
   - 5GB+ disk space

2. **Try minimal configuration:**
```powershell
python main_pipeline.py --models lstm --num-passwords 5000
```

3. **Start fresh:**
```powershell
# Delete preprocessed_data/ and models/saved_models/
# Then run again
```

4. **Read error messages carefully:**
   - They usually tell you exactly what's wrong
   - Google the error message
   - Check line numbers in code

5. **Test Python basics:**
```python
# In Python shell
import torch
print(torch.__version__)
import numpy
import pandas
# All should work without errors
```

---

**Remember:** Most issues are due to:
1. Missing dependencies
2. Incorrect file paths
3. Insufficient memory
4. Wrong Python version

Double-check these first! 🔍
