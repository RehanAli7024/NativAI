#!/usr/bin/env python3

"""
Setup script for NativAI Voice Agent.

This script helps with initial setup and validation of the voice agent environment.
"""

import os
import sys
import subprocess
from pathlib import Path
from config import Config


def create_env_file():
    """Create a .env file from template if it doesn't exist."""
    env_file = Path('.env')
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    config = Config()
    template = config.get_env_template()
    
    try:
        with open('.env', 'w') as f:
            f.write(template)
        print("✅ Created .env file from template")
        print("📝 Please edit .env file with your actual API keys")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False


def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True, text=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print(f"Error output: {e.stderr}")
        return False


def validate_environment():
    """Validate the environment configuration."""
    print("🔍 Validating environment...")
    config = Config()
    validation = config.validate()
    
    if validation['valid']:
        print("✅ Environment validation passed")
        
        if validation['warnings']:
            print("\n⚠️  Warnings:")
            for warning in validation['warnings']:
                print(f"  • {warning}")
    else:
        print("❌ Environment validation failed")
        print("\nErrors:")
        for error in validation['errors']:
            print(f"  • {error}")
        
        if validation['warnings']:
            print("\nWarnings:")
            for warning in validation['warnings']:
                print(f"  • {warning}")
    
    return validation['valid']


def download_models():
    """Download required model files."""
    print("🤖 Downloading model files...")
    try:
        subprocess.run([sys.executable, 'agent.py', 'download-files'], 
                      check=True, capture_output=True, text=True)
        print("✅ Model files downloaded successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Model download failed (this is normal if agent.py doesn't support download-files): {e}")
        return True  # Not critical for basic setup
    except FileNotFoundError:
        print("⚠️  agent.py not found, skipping model download")
        return True


def main():
    """Run the complete setup process."""
    print("🎤 NativAI Voice Agent Setup")
    print("=" * 50)
    
    steps = [
        ("Creating environment file", create_env_file),
        ("Installing dependencies", install_dependencies),
        ("Validating environment", validate_environment),
        ("Downloading models", download_models),
    ]
    
    all_success = True
    for step_name, step_func in steps:
        print(f"\n{step_name}...")
        success = step_func()
        if not success:
            all_success = False
    
    print("\n" + "=" * 50)
    if all_success:
        print("🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file with your API keys")
        print("2. Run: python agent.py console (for testing)")
        print("3. Run: python agent.py dev (for web interface)")
    else:
        print("⚠️  Setup completed with some issues")
        print("Please review the errors above and fix them before running the agent")
    
    return 0 if all_success else 1


if __name__ == "__main__":
    sys.exit(main())
