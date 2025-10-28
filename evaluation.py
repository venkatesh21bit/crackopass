"""
Evaluation Metrics Module
Measures model performance for password generation and cracking
"""

import numpy as np
from typing import List, Dict, Set
from collections import Counter
import pickle
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import time


class PasswordEvaluator:
    """Evaluate password generation models"""
    
    def __init__(self):
        self.metrics = {}
    
    def calculate_coverage(self, generated: List[str], 
                          target: List[str], 
                          top_n: int = None) -> float:
        """
        Calculate coverage: percentage of target passwords found in generated set
        
        Args:
            generated: List of generated passwords
            target: List of target passwords to crack
            top_n: Only consider top N guesses (None = all)
        
        Returns:
            Coverage percentage (0-100)
        """
        if top_n:
            generated = generated[:top_n]
        
        generated_set = set(generated)
        target_set = set(target)
        
        matches = len(generated_set.intersection(target_set))
        coverage = (matches / len(target_set)) * 100 if target_set else 0
        
        return coverage
    
    def calculate_guess_efficiency(self, generated: List[str], 
                                   cracked_passwords: Dict[str, int]) -> Dict:
        """
        Calculate guess efficiency metrics
        
        Args:
            generated: List of generated passwords in order
            cracked_passwords: Dict mapping password -> attempt number it was cracked
        
        Returns:
            Dictionary of efficiency metrics
        """
        if not cracked_passwords:
            return {
                'avg_guesses': 0,
                'median_guesses': 0,
                'min_guesses': 0,
                'max_guesses': 0,
                'guess_distribution': []
            }
        
        attempts = list(cracked_passwords.values())
        
        return {
            'avg_guesses': np.mean(attempts),
            'median_guesses': np.median(attempts),
            'min_guesses': np.min(attempts),
            'max_guesses': np.max(attempts),
            'std_guesses': np.std(attempts),
            'guess_distribution': attempts
        }
    
    def calculate_diversity(self, passwords: List[str]) -> Dict:
        """
        Calculate diversity metrics for generated passwords
        
        Returns:
            Dictionary with diversity metrics
        """
        if not passwords:
            return {}
        
        # Unique ratio
        unique_ratio = len(set(passwords)) / len(passwords)
        
        # Character diversity
        all_chars = ''.join(passwords)
        char_counts = Counter(all_chars)
        char_entropy = self._calculate_entropy(list(char_counts.values()))
        
        # Length distribution
        lengths = [len(p) for p in passwords]
        length_variance = np.var(lengths)
        
        # Character type diversity
        has_digit = sum(1 for p in passwords if any(c.isdigit() for c in p))
        has_upper = sum(1 for p in passwords if any(c.isupper() for c in p))
        has_lower = sum(1 for p in passwords if any(c.islower() for c in p))
        has_special = sum(1 for p in passwords if any(not c.isalnum() for c in p))
        
        return {
            'unique_ratio': unique_ratio,
            'char_entropy': char_entropy,
            'length_variance': length_variance,
            'avg_length': np.mean(lengths),
            'has_digit_pct': (has_digit / len(passwords)) * 100,
            'has_upper_pct': (has_upper / len(passwords)) * 100,
            'has_lower_pct': (has_lower / len(passwords)) * 100,
            'has_special_pct': (has_special / len(passwords)) * 100,
        }
    
    def _calculate_entropy(self, counts: List[int]) -> float:
        """Calculate Shannon entropy"""
        total = sum(counts)
        if total == 0:
            return 0
        
        probs = [c / total for c in counts]
        entropy = -sum(p * np.log2(p) for p in probs if p > 0)
        return entropy
    
    def calculate_generation_speed(self, num_passwords: int, 
                                   elapsed_time: float) -> Dict:
        """
        Calculate generation speed metrics
        
        Args:
            num_passwords: Number of passwords generated
            elapsed_time: Time taken in seconds
        
        Returns:
            Dictionary with speed metrics
        """
        passwords_per_second = num_passwords / elapsed_time if elapsed_time > 0 else 0
        
        return {
            'passwords_generated': num_passwords,
            'elapsed_time': elapsed_time,
            'passwords_per_second': passwords_per_second,
            'time_per_password': elapsed_time / num_passwords if num_passwords > 0 else 0
        }
    
    def calculate_strength_distribution(self, passwords: List[str]) -> Dict:
        """
        Analyze password strength distribution
        
        Returns:
            Dictionary with strength metrics
        """
        strengths = {
            'very_weak': 0,  # < 6 chars, no variety
            'weak': 0,       # 6-8 chars, limited variety
            'medium': 0,     # 8-12 chars, some variety
            'strong': 0,     # 12-16 chars, good variety
            'very_strong': 0 # > 16 chars, excellent variety
        }
        
        for pwd in passwords:
            length = len(pwd)
            has_digit = any(c.isdigit() for c in pwd)
            has_upper = any(c.isupper() for c in pwd)
            has_lower = any(c.islower() for c in pwd)
            has_special = any(not c.isalnum() for c in pwd)
            
            variety_count = sum([has_digit, has_upper, has_lower, has_special])
            
            if length < 6:
                strengths['very_weak'] += 1
            elif length < 8 or variety_count <= 1:
                strengths['weak'] += 1
            elif length < 12 or variety_count <= 2:
                strengths['medium'] += 1
            elif length < 16 or variety_count <= 3:
                strengths['strong'] += 1
            else:
                strengths['very_strong'] += 1
        
        total = len(passwords)
        return {k: (v / total) * 100 if total > 0 else 0 
                for k, v in strengths.items()}
    
    def compare_models(self, results: Dict[str, Dict]) -> Dict:
        """
        Compare performance across different models
        
        Args:
            results: Dictionary mapping model_name -> metrics_dict
        
        Returns:
            Comparison dictionary
        """
        comparison = {
            'models': list(results.keys()),
            'coverage': [],
            'avg_guesses': [],
            'generation_speed': [],
            'diversity_score': []
        }
        
        for model_name, metrics in results.items():
            comparison['coverage'].append(metrics.get('coverage', 0))
            comparison['avg_guesses'].append(metrics.get('avg_guesses', 0))
            comparison['generation_speed'].append(
                metrics.get('passwords_per_second', 0)
            )
            diversity = metrics.get('diversity', {})
            comparison['diversity_score'].append(
                diversity.get('unique_ratio', 0) * 100
            )
        
        return comparison
    
    def plot_coverage_curve(self, generated: List[str], 
                           target: Set[str],
                           save_path: str = None):
        """
        Plot coverage vs number of guesses
        
        Args:
            generated: Ordered list of generated passwords
            target: Set of target passwords
            save_path: Path to save plot
        """
        coverages = []
        guess_counts = range(100, len(generated) + 1, 100)
        
        for n in guess_counts:
            coverage = self.calculate_coverage(generated, list(target), top_n=n)
            coverages.append(coverage)
        
        plt.figure(figsize=(10, 6))
        plt.plot(guess_counts, coverages, linewidth=2)
        plt.xlabel('Number of Guesses', fontsize=12)
        plt.ylabel('Coverage (%)', fontsize=12)
        plt.title('Password Cracking Coverage vs Number of Guesses', fontsize=14)
        plt.grid(True, alpha=0.3)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_model_comparison(self, comparison: Dict, 
                             save_path: str = None):
        """
        Plot comparison between models
        
        Args:
            comparison: Dictionary from compare_models()
            save_path: Path to save plot
        """
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        models = comparison['models']
        
        # Coverage
        axes[0, 0].bar(models, comparison['coverage'])
        axes[0, 0].set_title('Coverage (%)', fontsize=12, fontweight='bold')
        axes[0, 0].set_ylabel('Coverage (%)')
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # Average guesses
        axes[0, 1].bar(models, comparison['avg_guesses'])
        axes[0, 1].set_title('Average Guesses per Crack', fontsize=12, fontweight='bold')
        axes[0, 1].set_ylabel('Guesses')
        axes[0, 1].tick_params(axis='x', rotation=45)
        
        # Generation speed
        axes[1, 0].bar(models, comparison['generation_speed'])
        axes[1, 0].set_title('Generation Speed (passwords/sec)', fontsize=12, fontweight='bold')
        axes[1, 0].set_ylabel('Passwords/sec')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Diversity score
        axes[1, 1].bar(models, comparison['diversity_score'])
        axes[1, 1].set_title('Diversity Score (%)', fontsize=12, fontweight='bold')
        axes[1, 1].set_ylabel('Unique Ratio (%)')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
    
    def generate_report(self, model_name: str, 
                       generated_passwords: List[str],
                       cracking_results: Dict,
                       generation_time: float) -> Dict:
        """
        Generate comprehensive evaluation report
        
        Args:
            model_name: Name of the model
            generated_passwords: List of generated passwords
            cracking_results: Results from password cracker
            generation_time: Time taken to generate passwords
        
        Returns:
            Complete evaluation report
        """
        # Extract cracked passwords and their attempt numbers
        cracked_dict = {}
        target_passwords = []
        
        for file, result in cracking_results.items():
            if result.get('success'):
                pwd = result.get('password')
                attempts = result.get('attempts')
                if pwd:
                    cracked_dict[pwd] = attempts
                    target_passwords.append(pwd)
        
        # Calculate all metrics
        report = {
            'model_name': model_name,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'generation': self.calculate_generation_speed(
                len(generated_passwords), generation_time
            ),
            'diversity': self.calculate_diversity(generated_passwords),
            'efficiency': self.calculate_guess_efficiency(
                generated_passwords, cracked_dict
            ),
            'strength_distribution': self.calculate_strength_distribution(
                generated_passwords
            ),
            'coverage': self.calculate_coverage(
                generated_passwords, target_passwords
            ),
            'total_generated': len(generated_passwords),
            'total_cracked': len(cracked_dict),
        }
        
        return report
    
    def print_report(self, report: Dict):
        """Print evaluation report"""
        print("\n" + "="*60)
        print(f"EVALUATION REPORT: {report['model_name']}")
        print("="*60)
        
        print(f"\nGeneration Metrics:")
        gen = report['generation']
        print(f"  Passwords generated: {gen['passwords_generated']:,}")
        print(f"  Generation time: {gen['elapsed_time']:.2f} seconds")
        print(f"  Speed: {gen['passwords_per_second']:.2f} passwords/sec")
        
        print(f"\nCracking Performance:")
        print(f"  Coverage: {report['coverage']:.2f}%")
        print(f"  Total cracked: {report['total_cracked']}")
        
        eff = report['efficiency']
        if eff['avg_guesses'] > 0:
            print(f"  Average guesses: {eff['avg_guesses']:.2f}")
            print(f"  Median guesses: {eff['median_guesses']:.2f}")
            print(f"  Min guesses: {eff['min_guesses']}")
            print(f"  Max guesses: {eff['max_guesses']}")
        
        print(f"\nDiversity Metrics:")
        div = report['diversity']
        print(f"  Unique ratio: {div['unique_ratio']*100:.2f}%")
        print(f"  Character entropy: {div['char_entropy']:.2f}")
        print(f"  Average length: {div['avg_length']:.2f}")
        print(f"  Contains digits: {div['has_digit_pct']:.1f}%")
        print(f"  Contains uppercase: {div['has_upper_pct']:.1f}%")
        print(f"  Contains lowercase: {div['has_lower_pct']:.1f}%")
        print(f"  Contains special: {div['has_special_pct']:.1f}%")
        
        print(f"\nStrength Distribution:")
        strength = report['strength_distribution']
        for level, pct in strength.items():
            print(f"  {level.replace('_', ' ').title()}: {pct:.1f}%")
        
        print("="*60)
    
    def save_report(self, report: Dict, save_path: str):
        """Save report to file"""
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(save_path, 'wb') as f:
            pickle.dump(report, f)
        
        print(f"\nReport saved to {save_path}")


def main():
    """Test evaluation module"""
    evaluator = PasswordEvaluator()
    
    # Test with sample data
    generated = ["password123", "admin", "test", "qwerty", "12345"]
    target = ["password123", "admin", "secret"]
    
    coverage = evaluator.calculate_coverage(generated, target)
    print(f"Coverage: {coverage:.2f}%")
    
    diversity = evaluator.calculate_diversity(generated)
    print(f"Diversity: {diversity}")


if __name__ == "__main__":
    main()
