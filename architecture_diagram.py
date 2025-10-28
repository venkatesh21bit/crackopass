"""
System Architecture Visualization
Creates a simple text-based diagram of the system
"""

def print_architecture():
    """Print system architecture diagram"""
    
    diagram = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                  AI-POWERED PASSWORD CRACKING SYSTEM                         ║
║                            Architecture Overview                             ║
╚══════════════════════════════════════════════════════════════════════════════╝

┌──────────────────────────────────────────────────────────────────────────────┐
│ STAGE 1: DATA PREPROCESSING                                                 │
└──────────────────────────────────────────────────────────────────────────────┘

    ┌─────────────────────┐        ┌─────────────────────┐
    │   RockYou Dataset   │        │  Pwned Passwords    │
    │   (~2M passwords)   │        │    (~7K passwords)  │
    └──────────┬──────────┘        └──────────┬──────────┘
               │                              │
               └──────────────┬───────────────┘
                              │
                              ▼
                   ┌────────────────────┐
                   │  Clean & Normalize │
                   │  • Remove invalid  │
                   │  • Length filter   │
                   │  • Deduplicate     │
                   └─────────┬──────────┘
                             │
                             ▼
                   ┌────────────────────┐
                   │ Build Vocabulary   │
                   │  • Character map   │
                   │  • Special tokens  │
                   └─────────┬──────────┘
                             │
                             ▼
                   ┌────────────────────┐
                   │ Create Sequences   │
                   │  • Input → Target  │
                   │  • Padding         │
                   └─────────┬──────────┘
                             │
                             ▼
            ┌────────────────┴────────────────┐
            │                                  │
            ▼                                  ▼
    ┌──────────────┐                  ┌──────────────┐
    │  Train Set   │                  │  Val/Test    │
    │    (80%)     │                  │   (20%)      │
    └──────────────┘                  └──────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│ STAGE 2: MODEL TRAINING                                                      │
└──────────────────────────────────────────────────────────────────────────────┘

                        ┌─────────────────┐
                        │  Training Data  │
                        └────────┬────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              │                  │                  │
              ▼                  ▼                  ▼
    ┌──────────────────┐  ┌──────────────┐  ┌─────────────┐
    │   LSTM Model     │  │  GRU Model   │  │ Transformer │
    │                  │  │              │  │    Model    │
    │ • 2 layers       │  │ • 2 layers   │  │ • 4 layers  │
    │ • 256 hidden     │  │ • 256 hidden │  │ • 8 heads   │
    │ • 20 epochs      │  │ • 20 epochs  │  │ • 15 epochs │
    └──────┬───────────┘  └──────┬───────┘  └──────┬──────┘
           │                     │                  │
           │                     │                  │
           │      ┌──────────────┴────┐            │
           │      │                   │            │
           │      ▼                   │            │
           │  ┌─────────────────┐    │            │
           │  │  PassGAN Model  │    │            │
           │  │                 │    │            │
           │  │ • Generator     │    │            │
           │  │ • Discriminator │    │            │
           │  │ • 100 epochs    │    │            │
           │  └────────┬────────┘    │            │
           │           │              │            │
           └───────────┴──────────────┴────────────┘
                                │
                                ▼
                        ┌───────────────┐
                        │ Trained Models│
                        └───────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│ STAGE 3: PASSWORD GENERATION                                                 │
└──────────────────────────────────────────────────────────────────────────────┘

    ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
    │ LSTM Model │   │ GRU Model  │   │Transformer │   │  PassGAN   │
    └─────┬──────┘   └─────┬──────┘   └─────┬──────┘   └─────┬──────┘
          │                │                │                │
          ▼                ▼                ▼                ▼
    ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
    │ Generate   │   │ Generate   │   │ Generate   │   │ Generate   │
    │ 50k pwds   │   │ 50k pwds   │   │ 50k pwds   │   │ 50k pwds   │
    └─────┬──────┘   └─────┬──────┘   └─────┬──────┘   └─────┬──────┘
          │                │                │                │
          └────────────────┴────────────────┴────────────────┘
                                   │
                                   ▼
                          ┌─────────────────┐
                          │  Combine & Merge│
                          │  • Remove dupes │
                          │  • ~200k unique │
                          └────────┬────────┘
                                   │
                                   ▼
                          ┌─────────────────┐
                          │ Password List   │
                          └─────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│ STAGE 4: PASSWORD CRACKING                                                   │
└──────────────────────────────────────────────────────────────────────────────┘

                    ┌────────────────────┐
                    │  Password List     │
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │   Scan Directory   │
                    │  • Find PDF files  │
                    │  • Find DOCX files │
                    └──────────┬─────────┘
                               │
            ┌──────────────────┴──────────────────┐
            │                                     │
            ▼                                     ▼
    ┌───────────────┐                    ┌───────────────┐
    │  PDF Files    │                    │  DOCX Files   │
    │  (pikepdf)    │                    │ (msoffcrypto) │
    └───────┬───────┘                    └───────┬───────┘
            │                                     │
            └──────────────────┬──────────────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │  Try Each Password │
                    │  • Track attempts  │
                    │  • Record success  │
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │  Cracking Results  │
                    │  • Success list    │
                    │  • Failed list     │
                    │  • Statistics      │
                    └────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│ STAGE 5: EVALUATION & REPORTING                                              │
└──────────────────────────────────────────────────────────────────────────────┘

                    ┌────────────────────┐
                    │ Cracking Results   │
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │  Calculate Metrics │
                    │  • Coverage %      │
                    │  • Efficiency      │
                    │  • Speed           │
                    │  • Diversity       │
                    └──────────┬─────────┘
                               │
            ┌──────────────────┼──────────────────┐
            │                  │                  │
            ▼                  ▼                  ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │ Model Reports│  │  Comparison  │  │    Plots     │
    │  (per model) │  │   Analysis   │  │ (visual)     │
    └──────────────┘  └──────────────┘  └──────────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │  Final Report      │
                    │  • Success rate    │
                    │  • Best model      │
                    │  • Recommendations │
                    └────────────────────┘

═══════════════════════════════════════════════════════════════════════════════

KEY COMPONENTS:

• Data Preprocessing    : Clean, normalize, tokenize passwords
• LSTM/GRU Models      : Sequential pattern learning
• Transformer Model    : Attention-based context learning
• PassGAN Model        : Adversarial realistic generation
• Cracking Engine      : PDF/DOCX password testing
• Evaluation System    : Comprehensive metrics & reports

═══════════════════════════════════════════════════════════════════════════════
"""
    
    print(diagram)


if __name__ == "__main__":
    print_architecture()
