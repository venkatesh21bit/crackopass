"""
Password Cracking Engine
Tests generated passwords against encrypted PDF and DOCX files
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Tuple
import time
from tqdm import tqdm
import threading
import queue
import pickle


class PasswordCracker:
    """Main password cracking engine"""
    
    def __init__(self, target_dir: str, num_workers: int = 4):
        self.target_dir = Path(target_dir)
        self.num_workers = num_workers
        self.results = {}
        self.attempt_counts = {}
        self.start_time = None
    
    def find_encrypted_files(self) -> Dict[str, List[Path]]:
        """Find all encrypted PDF and DOCX files"""
        files = {
            'pdf': [],
            'docx': []
        }
        
        for file in self.target_dir.rglob('*'):
            if file.is_file():
                if file.suffix.lower() == '.pdf':
                    if self.is_pdf_encrypted(file):
                        files['pdf'].append(file)
                elif file.suffix.lower() == '.docx':
                    if self.is_docx_encrypted(file):
                        files['docx'].append(file)
        
        return files
    
    def is_pdf_encrypted(self, file_path: Path) -> bool:
        """Check if PDF is encrypted"""
        try:
            import pikepdf
            try:
                with pikepdf.open(file_path):
                    return False
            except pikepdf.PasswordError:
                return True
        except ImportError:
            # Fallback: try PyPDF2
            try:
                from PyPDF2 import PdfReader
                reader = PdfReader(str(file_path))
                return reader.is_encrypted
            except Exception:
                return False
        except Exception:
            return False
    
    def is_docx_encrypted(self, file_path: Path) -> bool:
        """Check if DOCX is encrypted"""
        try:
            import msoffcrypto
            import io
            
            with open(file_path, 'rb') as f:
                file_obj = msoffcrypto.OfficeFile(f)
                return file_obj.is_encrypted()
        except ImportError:
            # Fallback: try to open with zipfile
            try:
                import zipfile
                with zipfile.ZipFile(file_path, 'r') as zip_ref:
                    return False
            except Exception:
                return True
        except Exception:
            return True
    
    def try_pdf_password(self, file_path: Path, password: str) -> bool:
        """Try to decrypt PDF with password"""
        try:
            import pikepdf
            try:
                with pikepdf.open(file_path, password=password):
                    return True
            except pikepdf.PasswordError:
                return False
        except ImportError:
            # Fallback: try PyPDF2
            try:
                from PyPDF2 import PdfReader
                reader = PdfReader(str(file_path))
                if reader.is_encrypted:
                    result = reader.decrypt(password)
                    return result != 0
                return False
            except Exception:
                return False
        except Exception:
            return False
    
    def try_docx_password(self, file_path: Path, password: str) -> bool:
        """Try to decrypt DOCX with password"""
        try:
            import msoffcrypto
            import io
            
            with open(file_path, 'rb') as f:
                file_obj = msoffcrypto.OfficeFile(f)
                
                # Try to decrypt
                output = io.BytesIO()
                try:
                    file_obj.load_key(password=password)
                    file_obj.decrypt(output)
                    return True
                except Exception:
                    return False
        except ImportError:
            print("Warning: msoffcrypto-tool not installed. Cannot crack DOCX files.")
            return False
        except Exception:
            return False
    
    def crack_file(self, file_path: Path, passwords: List[str], 
                   file_type: str) -> Tuple[bool, str, int]:
        """Try to crack a single file"""
        for attempt, password in enumerate(passwords, 1):
            if file_type == 'pdf':
                success = self.try_pdf_password(file_path, password)
            elif file_type == 'docx':
                success = self.try_docx_password(file_path, password)
            else:
                success = False
            
            if success:
                return True, password, attempt
        
        return False, None, len(passwords)
    
    def crack_files_parallel(self, files: Dict[str, List[Path]], 
                            passwords: List[str]) -> Dict[str, Dict]:
        """Crack files using parallel processing"""
        print("\n" + "="*60)
        print("PASSWORD CRACKING ENGINE")
        print("="*60)
        
        self.start_time = time.time()
        results = {}
        
        # Process each file type
        for file_type, file_list in files.items():
            if not file_list:
                continue
            
            print(f"\n Processing {len(file_list)} {file_type.upper()} files...")
            
            for file_path in tqdm(file_list, desc=f"Cracking {file_type.upper()}"):
                success, password, attempts = self.crack_file(
                    file_path, passwords, file_type
                )
                
                results[str(file_path)] = {
                    'success': success,
                    'password': password,
                    'attempts': attempts,
                    'file_type': file_type
                }
                
                if success:
                    print(f"\n✓ CRACKED: {file_path.name}")
                    print(f"  Password: {password}")
                    print(f"  Attempts: {attempts}")
        
        return results
    
    def generate_report(self, results: Dict[str, Dict], 
                       total_passwords: int) -> Dict:
        """Generate cracking report"""
        total_files = len(results)
        cracked_files = sum(1 for r in results.values() if r['success'])
        total_attempts = sum(r['attempts'] for r in results.values())
        
        elapsed_time = time.time() - self.start_time
        
        report = {
            'total_files': total_files,
            'cracked_files': cracked_files,
            'failed_files': total_files - cracked_files,
            'success_rate': (cracked_files / total_files * 100) if total_files > 0 else 0,
            'total_attempts': total_attempts,
            'avg_attempts_per_file': total_attempts / total_files if total_files > 0 else 0,
            'total_passwords_tried': total_passwords,
            'coverage': (cracked_files / total_files * 100) if total_files > 0 else 0,
            'elapsed_time': elapsed_time,
            'passwords_per_second': total_attempts / elapsed_time if elapsed_time > 0 else 0,
            'cracked_details': []
        }
        
        # Add details of cracked files
        for file_path, result in results.items():
            if result['success']:
                report['cracked_details'].append({
                    'file': Path(file_path).name,
                    'password': result['password'],
                    'attempts': result['attempts'],
                    'file_type': result['file_type']
                })
        
        return report
    
    def print_report(self, report: Dict):
        """Print cracking report"""
        print("\n" + "="*60)
        print("CRACKING REPORT")
        print("="*60)
        
        print(f"\nOverall Statistics:")
        print(f"  Total files: {report['total_files']}")
        print(f"  Cracked files: {report['cracked_files']}")
        print(f"  Failed files: {report['failed_files']}")
        print(f"  Success rate: {report['success_rate']:.2f}%")
        
        print(f"\nEfficiency Metrics:")
        print(f"  Total attempts: {report['total_attempts']:,}")
        print(f"  Avg attempts per file: {report['avg_attempts_per_file']:.2f}")
        print(f"  Total passwords in dictionary: {report['total_passwords_tried']:,}")
        print(f"  Coverage: {report['coverage']:.2f}%")
        
        print(f"\nPerformance:")
        print(f"  Elapsed time: {report['elapsed_time']:.2f} seconds")
        print(f"  Passwords tested per second: {report['passwords_per_second']:.2f}")
        
        if report['cracked_details']:
            print(f"\nCracked Files ({len(report['cracked_details'])}):")
            for detail in report['cracked_details']:
                print(f"  • {detail['file']}")
                print(f"    Password: {detail['password']}")
                print(f"    Attempts: {detail['attempts']}")
                print(f"    Type: {detail['file_type'].upper()}")
        
        print("="*60)
    
    def save_report(self, report: Dict, save_path: str):
        """Save report to file"""
        with open(save_path, 'wb') as f:
            pickle.dump(report, f)
        
        # Also save as text
        text_path = save_path.replace('.pkl', '.txt')
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write("="*60 + "\n")
            f.write("PASSWORD CRACKING REPORT\n")
            f.write("="*60 + "\n\n")
            
            f.write("Overall Statistics:\n")
            f.write(f"  Total files: {report['total_files']}\n")
            f.write(f"  Cracked files: {report['cracked_files']}\n")
            f.write(f"  Failed files: {report['failed_files']}\n")
            f.write(f"  Success rate: {report['success_rate']:.2f}%\n\n")
            
            f.write("Efficiency Metrics:\n")
            f.write(f"  Total attempts: {report['total_attempts']:,}\n")
            f.write(f"  Avg attempts per file: {report['avg_attempts_per_file']:.2f}\n")
            f.write(f"  Coverage: {report['coverage']:.2f}%\n\n")
            
            f.write("Performance:\n")
            f.write(f"  Elapsed time: {report['elapsed_time']:.2f} seconds\n")
            f.write(f"  Passwords per second: {report['passwords_per_second']:.2f}\n\n")
            
            if report['cracked_details']:
                f.write(f"Cracked Files ({len(report['cracked_details'])}):\n")
                for detail in report['cracked_details']:
                    f.write(f"  • {detail['file']}\n")
                    f.write(f"    Password: {detail['password']}\n")
                    f.write(f"    Attempts: {detail['attempts']}\n")
                    f.write(f"    Type: {detail['file_type'].upper()}\n\n")


def main():
    """Test password cracking engine"""
    target_dir = r"c:\Users\91902\Documents\AI_grand_challenge\dataset\test_files\Level1\Level1"
    
    # Initialize cracker
    cracker = PasswordCracker(target_dir, num_workers=4)
    
    # Find encrypted files
    print("Scanning for encrypted files...")
    files = cracker.find_encrypted_files()
    
    print(f"\nFound {len(files['pdf'])} encrypted PDF files")
    print(f"Found {len(files['docx'])} encrypted DOCX files")
    
    # Load sample passwords for testing
    # In practice, this will be replaced with AI-generated passwords
    test_passwords = ["password", "123456", "admin", "test", "qwerty"]
    
    # Crack files
    results = cracker.crack_files_parallel(files, test_passwords)
    
    # Generate and print report
    report = cracker.generate_report(results, len(test_passwords))
    cracker.print_report(report)
    
    # Save report
    report_path = r"c:\Users\91902\Documents\AI_grand_challenge\results\cracking_report.pkl"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    cracker.save_report(report, report_path)
    print(f"\nReport saved to {report_path}")


if __name__ == "__main__":
    main()
