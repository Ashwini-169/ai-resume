"""
Test script for API endpoints
"""
import requests
import json
import sqlite3
from datetime import datetime

BASE_URL = "http://127.0.0.1:8080"
DB_PATH = "airesume.db"

# Use consistent credentials
TEST_EMAIL = "ashwini.test@example.com"
TEST_PASSWORD = "password123"
TEST_NAME = "Ashwini Kumar"

def test_registration():
    """Test user registration"""
    print("\n=== Testing Registration ===")
    url = f"{BASE_URL}/api/auth/register"
    
    data = {
        "name": TEST_NAME,
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        print("✅ Registration successful!")
        return response.json()
    elif response.status_code == 400 and "already registered" in response.json().get("detail", ""):
        print("⚠️ User already exists, will try login instead")
        return {"user": {"id": None}}  # Will be filled by login
    else:
        print(f"❌ Registration failed: {response.json()}")
        return None

def test_login():
    """Test user login"""
    print("\n=== Testing Login ===")
    url = f"{BASE_URL}/api/auth/login"
    
    data = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        print("✅ Login successful!")
        return response.json()
    else:
        print(f"❌ Login failed: {response.json()}")
        return None

def test_resume_upload(user_id: int):
    """Test resume upload"""
    print("\n=== Testing Resume Upload ===")
    url = f"{BASE_URL}/api/resume/upload"
    
    file_path = "C:/Users/Ashwini Kumar/Downloads/AshwiniKumarResume.pdf"
    
    try:
        with open(file_path, 'rb') as f:
            files = {'file': ('AshwiniKumarResume.pdf', f, 'application/pdf')}
            data = {'user_id': user_id}
            
            response = requests.post(url, files=files, data=data)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            
            if response.status_code == 200:
                print("✅ Resume upload successful!")
                return response.json()
            else:
                print(f"❌ Resume upload failed: {response.json()}")
                return None
                
    except FileNotFoundError:
        print(f"❌ File not found: {file_path}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def check_database():
    """Check and display all data in the database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        print("="*60)
        print("📊 DATABASE VERIFICATION REPORT")
        print("="*60)
        
        # Check Users
        print("\n👥 USERS TABLE:")
        print("-" * 60)
        cursor.execute("SELECT id, name, email, is_active, created_at FROM users")
        users = cursor.fetchall()
        
        if users:
            for user in users:
                print(f"\nUser ID: {user[0]}")
                print(f"  Name: {user[1]}")
                print(f"  Email: {user[2]}")
                print(f"  Active: {'Yes' if user[3] else 'No'}")
                print(f"  Created: {user[4]}")
        else:
            print("  ⚠️ No users found")
        
        # First, check what columns exist in master_resumes table
        print("\n\n📄 MASTER RESUMES TABLE:")
        print("-" * 60)
        
        cursor.execute("PRAGMA table_info(master_resumes)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        print(f"Available columns: {', '.join(column_names)}")
        
        # Query all columns
        cursor.execute(f"SELECT * FROM master_resumes")
        resumes = cursor.fetchall()
        
        if resumes:
            for resume in resumes:
                print(f"\nResume Record: {dict(zip(column_names, resume))}")
        else:
            print("  ⚠️ No resumes found")
        
        # Check Tailored Resumes
        print("\n\n🎯 TAILORED RESUMES TABLE:")
        print("-" * 60)
        
        # Check if table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tailored_resumes'")
        if cursor.fetchone():
            cursor.execute("SELECT * FROM tailored_resumes")
            tailored = cursor.fetchall()
            
            if tailored:
                cursor.execute("PRAGMA table_info(tailored_resumes)")
                tailored_columns = [col[1] for col in cursor.fetchall()]
                for item in tailored:
                    print(f"\nTailored Resume: {dict(zip(tailored_columns, item))}")
            else:
                print("  ⚠️ No tailored resumes found")
        else:
            print("  ⚠️ Table does not exist yet")
        
        # Check Job Descriptions
        print("\n\n💼 JOB DESCRIPTIONS TABLE:")
        print("-" * 60)
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='job_descriptions'")
        if cursor.fetchone():
            cursor.execute("SELECT * FROM job_descriptions")
            jds = cursor.fetchall()
            
            if jds:
                cursor.execute("PRAGMA table_info(job_descriptions)")
                jd_columns = [col[1] for col in cursor.fetchall()]
                for jd in jds:
                    print(f"\nJob Description: {dict(zip(jd_columns, jd))}")
            else:
                print("  ⚠️ No job descriptions found")
        else:
            print("  ⚠️ Table does not exist yet")
        
        # Statistics
        print("\n\n📈 STATISTICS:")
        print("-" * 60)
        print(f"Total Users: {len(users)}")
        print(f"Total Master Resumes: {len(resumes)}")
        
        # List all tables
        print("\n\n📋 ALL TABLES IN DATABASE:")
        print("-" * 60)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        for table in tables:
            print(f"  • {table[0]}")
        
        conn.close()
        print("\n" + "="*60)
        print("✅ Database verification complete!")
        print("="*60)
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
    except FileNotFoundError:
        print(f"❌ Database file not found: {DB_PATH}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🚀 Starting API Tests...")
    print(f"📧 Test Email: {TEST_EMAIL}")
    
    # Test 1: Register (or skip if exists)
    reg_result = test_registration()
    
    # Test 2: Login (always test login)
    login_result = test_login()
    if not login_result:
        print("\n❌ Cannot proceed without valid login")
        exit(1)
    
    user_id = login_result['user']['id']
    print(f"\n✅ User ID: {user_id}")
    
    # Test 3: Resume Upload
    upload_result = test_resume_upload(user_id)
    
    print("\n" + "="*50)
    print("📊 Test Summary:")
    print(f"  Registration/Login: {'✅ PASSED' if login_result else '❌ FAILED'}")
    print(f"  Resume Upload: {'✅ PASSED' if upload_result else '❌ FAILED'}")
    print("="*50)
    
    if login_result and upload_result:
        print("\n🎉 All tests PASSED!")
    else:
        print("\n⚠️ Some tests failed")
    
    # Database check
    print("\n" + "="*60)
    input("Press Enter to view database contents...")
    check_database()
