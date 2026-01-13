"""
00_setup_environment.py
Setup and verify the analysis environment
"""
import os
import sys
import subprocess
import importlib

def check_packages():
    """Check if required packages are installed"""
    required_packages = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'matplotlib': 'matplotlib',
        'seaborn': 'seaborn',
        'scipy': 'scipy',
        'sklearn': 'scikit-learn',
    }
    
    missing_packages = []
    
    for package, import_name in required_packages.items():
        try:
            importlib.import_module(import_name)
            print(f" {package} is installed")
        except ImportError:
            missing_packages.append(package)
            print(f" {package} is NOT installed")
    
    return missing_packages

def create_directory_structure():
    """Create necessary directories"""
    directories = [
        'data',
        'scripts/utils',
        'notebooks',
        'output/plots',
        'output/tables',
        'output/matrices',
        'output/reports',
        'config'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f" Created directory: {directory}")
    
    return True

def setup_environment():
    """Main setup function"""
    print(" Setting up Cowpea Analysis Environment")
    print("="*50)
    
    # Check current working directory
    print(f"\n Current working directory: {os.getcwd()}")
    
    # Create directory structure
    print("\n Creating directory structure...")
    create_directory_structure()
    
    # Check packages
    print("\n Checking required packages...")
    missing = check_packages()
    
    if missing:
        print(f"\n⚠️ Missing packages: {missing}")
        print("Run: pip install " + " ".join(missing))
        return False
    
    print("\n Environment setup completed successfully!")
    return True

if __name__ == "__main__":
    setup_environment()