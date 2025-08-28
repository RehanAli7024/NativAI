#!/usr/bin/env python3

"""
Test script to verify the NativAI Voice Agent setup.

This script performs basic validation of the environment, configuration,
and dependencies to ensure everything is properly set up.
"""

import sys
import importlib
from pathlib import Path
from config import Config


def test_imports():
    """Test that all required packages can be imported."""
    print("🧪 Testing package imports...")
    
    required_packages = [
        ('livekit', 'LiveKit core'),
        ('livekit.agents', 'LiveKit agents'),
        ('livekit.plugins.openai', 'OpenAI plugin'),
        ('livekit.plugins.deepgram', 'Deepgram plugin'),
        ('livekit.plugins.cartesia', 'Cartesia plugin'),
        ('livekit.plugins.silero', 'Silero plugin'),
        ('dotenv', 'python-dotenv'),
    ]
    
    failed_imports = []
    
    for package, description in required_packages:
        try:
            importlib.import_module(package)
            print(f"  ✅ {description}")
        except ImportError as e:
            print(f"  ❌ {description}: {e}")
            failed_imports.append(package)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("✅ All required packages imported successfully")
    return True


def test_configuration():
    """Test configuration validation."""
    print("\n🔧 Testing configuration...")
    
    config = Config()
    validation = config.validate()
    
    print(f"LiveKit URL: {config.livekit.url[:20]}..." if config.livekit.url else "Not set")
    print(f"OpenAI API Key: {'Set' if config.ai.openai_api_key else 'Not set'}")
    print(f"Deepgram API Key: {'Set' if config.ai.deepgram_api_key else 'Not set'}")
    print(f"Cartesia API Key: {'Set' if config.ai.cartesia_api_key else 'Not set'}")
    
    if validation['valid']:
        print("✅ Configuration is valid")
        
        if validation['warnings']:
            print("\n⚠️  Configuration warnings:")
            for warning in validation['warnings']:
                print(f"  • {warning}")
    else:
        print("❌ Configuration has errors:")
        for error in validation['errors']:
            print(f"  • {error}")
        
        if validation['warnings']:
            print("\nWarnings:")
            for warning in validation['warnings']:
                print(f"  • {warning}")
    
    return validation['valid']


def test_files():
    """Test that all required files exist."""
    print("\n📁 Testing file structure...")
    
    required_files = [
        ('agent.py', 'Main agent implementation'),
        ('config.py', 'Configuration management'),
        ('requirements.txt', 'Python dependencies'),
        ('README.md', 'Documentation'),
    ]
    
    optional_files = [
        ('.env', 'Environment variables'),
        ('setup.py', 'Setup script'),
        ('example_custom_agent.py', 'Example customization'),
    ]
    
    missing_required = []
    missing_optional = []
    
    for filename, description in required_files:
        if Path(filename).exists():
            print(f"  ✅ {description} ({filename})")
        else:
            print(f"  ❌ {description} ({filename})")
            missing_required.append(filename)
    
    for filename, description in optional_files:
        if Path(filename).exists():
            print(f"  ✅ {description} ({filename})")
        else:
            print(f"  ⚠️  {description} ({filename}) - optional")
            missing_optional.append(filename)
    
    if missing_required:
        print(f"\n❌ Missing required files: {', '.join(missing_required)}")
        return False
    
    if missing_optional:
        print(f"\n⚠️  Missing optional files: {', '.join(missing_optional)}")
    
    print("✅ All required files present")
    return True


def test_agent_instantiation():
    """Test that the agent can be instantiated without errors."""
    print("\n🤖 Testing agent instantiation...")
    
    try:
        from agent import VoiceAssistant
        agent = VoiceAssistant()
        print("✅ VoiceAssistant can be instantiated")
        return True
    except Exception as e:
        print(f"❌ Failed to instantiate VoiceAssistant: {e}")
        return False


def run_all_tests():
    """Run all tests and return overall result."""
    print("🎤 NativAI Voice Agent - Setup Test")
    print("=" * 50)
    
    tests = [
        ("File Structure", test_files),
        ("Package Imports", test_imports),
        ("Configuration", test_configuration),
        ("Agent Instantiation", test_agent_instantiation),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} {test_name}")
        if result:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Ensure your .env file has the correct API keys")
        print("2. Run: python agent.py console")
        print("3. Or run: python agent.py dev")
        return True
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        return False


def main():
    """Main test function."""
    success = run_all_tests()
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
