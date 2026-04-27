#!/usr/bin/env python3
"""
Simple script to start the API server and test it
"""

import subprocess
import time
import sys
import requests
import json

def test_api():
    """Test API functionality"""
    print("🧪 Testing API functionality...")
    
    # Test data
    test_application = {
        "ACC_NO": 27010017245,
        "INVESTMENT_TOTAL": 10000000,
        "ACCCURRENTBALANCE": 500000,
        "INF_MARITAL_STATUS": "M",
        "INF_GENDER": "M",
        "INSTALL_SIZE": 25000.0,
        "DUE_PAYMENT": 0,
        "COMPENSATION_CHARGED": "N",
        "CLIENT_TYPE": "Urban",
        "REPAY_MODE": "N"
    }
    
    try:
        # Test health endpoint
        response = requests.get('http://localhost:8000/api/v1/health', timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
        
        # Test prediction endpoint
        payload = {
            "application": test_application,
            "include_explanation": True
        }
        
        response = requests.post('http://localhost:8000/api/v1/predict', json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            print("✅ Prediction test passed")
            print(f"   Risk Level: {result['risk_level']}")
            print(f"   Default Probability: {result['prediction']:.1%}")
            print(f"   Recommendation: {result['recommendation']}")
        else:
            print(f"❌ Prediction test failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API server")
        return False
    except Exception as e:
        print(f"❌ API test failed: {str(e)}")
        return False

def main():
    print("🚀 Starting Loan Underwriting Copilot API...")
    
    try:
        # Start API server
        print("📡 Starting API server on http://localhost:8000")
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", "src.api.main:app", 
            "--host", "0.0.0.0", "--port", "8000"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for server to start
        print("⏳ Waiting for server to start...")
        time.sleep(8)
        
        # Test API
        if test_api():
            print("\n🎉 API is running successfully!")
            print("📖 API Documentation: http://localhost:8000/docs")
            print("🏦 Frontend: Run 'streamlit run frontend/app.py' in another terminal")
            print("\nPress Ctrl+C to stop the server")
            
            try:
                # Keep server running
                process.wait()
            except KeyboardInterrupt:
                print("\n🛑 Stopping API server...")
                process.terminate()
                process.wait()
        else:
            print("\n❌ API failed to start properly")
            process.terminate()
            process.wait()
            
    except Exception as e:
        print(f"❌ Failed to start API: {str(e)}")

if __name__ == "__main__":
    main()
