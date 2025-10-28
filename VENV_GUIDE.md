# ✅ SETUP COMPLETE - Quick Reference

## 🎉 What Just Happened

Your virtual environment has been created and all dependencies are installed!

### ✅ Installed Successfully:
- ✅ Virtual environment created in `venv/` folder
- ✅ PyTorch 2.9.0 (CPU version)
- ✅ All required packages (pandas, numpy, matplotlib, etc.)
- ✅ PDF cracking library (pikepdf)
- ✅ DOCX cracking library (msoffcrypto-tool)
- ✅ Deep learning libraries (transformers, tensorboard)

### 📊 Current Status:
- ✅ Preprocessing is currently running (~15-30 minutes)
- ✅ Loading 176+ million passwords from RockYou dataset
- ✅ Cleaning and preparing data for training

---

## 🚀 How to Use Your Virtual Environment

### Activate Virtual Environment
```powershell
# In PowerShell
.\venv\Scripts\Activate.ps1

# Or in Command Prompt
venv\Scripts\activate.bat
```

### Deactivate When Done
```powershell
deactivate
```

---

## 🎯 What to Do Next

### After Preprocessing Completes:

#### Option 1: Start Training (Recommended)
```powershell
# Make sure venv is activated
.\venv\Scripts\Activate.ps1

# Run full pipeline
python main_pipeline.py

# Or quick test (LSTM only, faster)
python main_pipeline.py --models lstm --num-passwords 10000
```

#### Option 2: Train Specific Models
```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# Train only LSTM and Transformer
python main_pipeline.py --models lstm transformer

# Skip preprocessing (already done)
python main_pipeline.py --skip-preprocessing
```

#### Option 3: Generate Passwords Only
```powershell
# If you have trained models, just generate passwords
python main_pipeline.py --skip-preprocessing --skip-training
```

---

## 📁 Your Virtual Environment Structure

```
AI_grand_challenge/
│
├── venv/                          # ← Virtual environment (isolated Python)
│   ├── Scripts/
│   │   ├── activate.bat          # Activation script
│   │   ├── Activate.ps1          # PowerShell activation
│   │   ├── python.exe            # Isolated Python
│   │   └── pip.exe               # Isolated pip
│   └── Lib/site-packages/        # Installed packages
│
├── preprocessed_data/             # ← Data being created now
│   ├── X_train.npy               # Training data
│   ├── y_train.npy
│   ├── vocabulary.pkl            # Character mappings
│   └── passwords_raw.txt
│
└── [all your project files]
```

---

## ⚡ Quick Commands Reference

### Always activate venv first!
```powershell
.\venv\Scripts\Activate.ps1
```

### Run Commands:
```powershell
# Full pipeline (all 4 models)
python main_pipeline.py

# Quick test (1-2 hours)
python main_pipeline.py --models lstm --num-passwords 10000

# Custom configuration
python main_pipeline.py --models lstm gru --num-passwords 50000

# Skip preprocessing (already done)
python main_pipeline.py --skip-preprocessing

# Skip training (use existing models)
python main_pipeline.py --skip-training

# Individual components
python data_preprocessing.py      # Just preprocessing
python models/lstm_model.py       # Just train LSTM
python password_cracker.py        # Just crack files
python evaluation.py              # Just evaluate
```

### Check Status:
```powershell
# Check if venv is active (should show (venv) in prompt)
# Your prompt should look like: (venv) PS C:\...\AI_grand_challenge>

# Check installed packages
pip list

# Check PyTorch
python -c "import torch; print(torch.__version__); print('CUDA:', torch.cuda.is_available())"

# View current config
python config.py
```

---

## 📊 Expected Timeline

### ✅ Already Done:
- Installation: ~5 minutes ✓
- Preprocessing: ~15-30 minutes (running now)

### 🔜 Next Steps:
**With CPU (what you have):**
- LSTM training: ~10-12 hours
- GRU training: ~10-12 hours
- Transformer training: ~20-24 hours
- PassGAN training: ~40-48 hours
- **Total: ~80-96 hours (3-4 days)**

**Quick test option (LSTM only):**
- LSTM training: ~10-12 hours
- Generation: ~15 minutes
- Cracking: ~5 minutes
- **Total: ~10-12 hours**

---

## 💡 Pro Tips

### 1. Start with Quick Test
```powershell
python main_pipeline.py --models lstm --num-passwords 10000
```
This tests everything in 10-12 hours instead of 96 hours.

### 2. Train Overnight
Start training before bed, check results in the morning.

### 3. Use Task Manager
Monitor CPU usage to see training progress.

### 4. Check Output Files
Watch for files appearing in `preprocessed_data/`, `models/saved_models/`, etc.

### 5. Save Checkpoints
Models automatically save best versions during training.

---

## 🔍 Verify Everything is Working

```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# Check Python in venv
python --version
# Should show: Python 3.12.3

# Check PyTorch
python -c "import torch; print('PyTorch:', torch.__version__); print('CPU available:', True)"
# Should show: PyTorch: 2.9.0+cpu

# Check other libraries
python -c "import numpy, pandas, sklearn, matplotlib, pikepdf; print('All libraries OK!')"
# Should show: All libraries OK!

# Test preprocessing (if not already running)
python data_preprocessing.py

# View system architecture
python architecture_diagram.py
```

---

## 🛠️ Common Issues

### Issue: "venv not activated"
**Solution:**
```powershell
.\venv\Scripts\Activate.ps1
# Your prompt should show (venv) at the start
```

### Issue: "Module not found"
**Solution:**
```powershell
# Make sure venv is activated first!
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Issue: "Training too slow"
**Solution:**
- You're on CPU (expected to be slow)
- Use quick test: `python main_pipeline.py --models lstm --num-passwords 10000`
- Or reduce epochs in `config.py`

### Issue: "Out of memory"
**Solution:**
- Reduce batch size in model files
- Or use smaller dataset in `data_preprocessing.py`

---

## 📈 Monitor Progress

### Watch Files Being Created:
```powershell
# Check preprocessed data
dir preprocessed_data\

# Check models being saved
dir models\saved_models\

# Check generated passwords
dir generated_passwords\

# Check results
dir results\
```

### Watch Console Output:
- Training shows loss decreasing
- Progress bars show completion
- Time estimates displayed

---

## 🎯 Next Action Items

1. ✅ Wait for preprocessing to complete (~5-10 more minutes)
2. ⏭️ Decide: Quick test (12 hours) or full pipeline (96 hours)?
3. ⏭️ Run training command
4. ⏭️ Wait for training to complete
5. ⏭️ Check results in `results/` folder

---

## 🔄 Restart Instructions

If you close your terminal and want to continue:

```powershell
# Navigate to project
cd c:\Users\91902\Documents\AI_grand_challenge

# Activate venv
.\venv\Scripts\Activate.ps1

# Continue where you left off
python main_pipeline.py --skip-preprocessing  # If preprocessing done
```

---

## 📞 Quick Help

### See all options:
```powershell
python main_pipeline.py --help
```

### Read documentation:
- `README.md` - Complete guide
- `QUICKSTART.md` - Quick start
- `TROUBLESHOOTING.md` - Fix issues
- `PROJECT_SUMMARY.md` - Overview

---

## ✅ You're All Set!

Your environment is ready. Once preprocessing completes, run:

```powershell
# Quick test (recommended first)
python main_pipeline.py --models lstm --num-passwords 10000

# Or full pipeline
python main_pipeline.py
```

**Happy password cracking! 🚀🔓**

---

**Note:** The virtual environment keeps all packages isolated. You must activate it every time you open a new terminal:
```powershell
.\venv\Scripts\Activate.ps1
```
