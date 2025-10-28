# Dataset Information

This folder contains the password datasets and test files for the AI Password Cracking system.

## Password Datasets (Zipped)

The large password datasets are stored as ZIP files to save space:

- **rockyou_passwords.zip** (461.75 MB) - Contains 176M+ passwords from RockYou leak
- **pawned_password.zip** (0.21 MB) - Contains 6,845 passwords from Pwned Passwords

### How to Extract

Before running the preprocessing, extract these ZIP files:

**Windows PowerShell:**
```powershell
Expand-Archive -Path "dataset\rockyou_passwords.zip" -DestinationPath "dataset\" -Force
Expand-Archive -Path "dataset\pawned_password.zip" -DestinationPath "dataset\" -Force
```

**Windows Command Prompt:**
```cmd
powershell -command "Expand-Archive -Path 'dataset\rockyou_passwords.zip' -DestinationPath 'dataset\' -Force"
powershell -command "Expand-Archive -Path 'dataset\pawned_password.zip' -DestinationPath 'dataset\' -Force"
```

**Linux/Mac:**
```bash
unzip dataset/rockyou_passwords.zip -d dataset/
unzip dataset/pawned_password.zip -d dataset/
```

## Test Files

The `test_files/` directory contains encrypted PDF and DOCX files for testing:
- **Level1/** - 20 password-protected files (main testing set)
- **Files/** - 25 additional test files
- **Mock/** - 50 mock test files

These files are included in the repository and ready to use.

## After Extraction

After extracting, your dataset folder should have:
```
dataset/
├── rockyou_passwords/      (extracted)
│   ├── 0.txt/
│   ├── 1.txt/
│   ├── A.txt/
│   └── ... (39 text files total)
├── pawned_password/        (extracted)
│   └── part-00000-*.csv
├── test_files/             (already present)
│   ├── Level1/
│   ├── Files/
│   └── Mock/
├── rockyou_passwords.zip   (keep for backup)
├── pawned_password.zip     (keep for backup)
└── README.md
```

You can now run the preprocessing:
```bash
python data_preprocessing.py
```
