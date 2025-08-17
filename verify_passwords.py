#!/usr/bin/env python
"""
Password verification script for TAG Greenland project
Run this script to verify password hashing is working correctly
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from django.contrib.auth.hashers import make_password, check_password
from TAG_app.models import CustomUser


def verify_password_hashing():
    """Verify that password hashing works correctly"""
    print("🔐 Testing Password Hashing...")
    
    # Test basic password hashing
    test_password = 'test123'
    hashed = make_password(test_password)
    
    print(f"Original password: {test_password}")
    print(f"Hashed password: {hashed[:50]}...")
    
    # Test password verification
    is_valid = check_password(test_password, hashed)
    is_invalid = check_password('wrong_password', hashed)
    
    print(f"Correct password check: {'✅ PASS' if is_valid else '❌ FAIL'}")
    print(f"Wrong password check: {'✅ PASS' if not is_invalid else '❌ FAIL'}")
    
    return is_valid and not is_invalid


def check_existing_users():
    """Check existing users and their password status"""
    print("\n👥 Checking Existing Users...")
    
    users = CustomUser.objects.all()
    print(f"Total users in database: {users.count()}")
    
    for user in users:
        print(f"\nUser: {user.username}")
        print(f"  - Full name: {user.get_full_name()}")
        print(f"  - Role: {user.role}")
        print(f"  - Active: {user.is_active}")
        print(f"  - Staff: {user.is_staff}")
        print(f"  - Superuser: {user.is_superuser}")
        
        # Test password
        if user.check_password('test123'):
            print(f"  - Password 'test123': ✅ VALID")
        else:
            print(f"  - Password 'test123': ❌ INVALID")
        
        if user.check_password('admin123'):
            print(f"  - Password 'admin123': ✅ VALID")
        else:
            print(f"  - Password 'admin123': ❌ INVALID")


def reset_user_password(username, new_password):
    """Reset password for a specific user"""
    print(f"\n🔄 Resetting password for user '{username}'...")
    
    try:
        user = CustomUser.objects.get(username=username)
        user.set_password(new_password)
        user.save()
        
        # Verify the new password
        if user.check_password(new_password):
            print(f"✅ Successfully reset password for '{username}' to '{new_password}'")
            return True
        else:
            print(f"❌ Password reset failed for '{username}'")
            return False
            
    except CustomUser.DoesNotExist:
        print(f"❌ User '{username}' does not exist")
        return False


def main():
    """Main function"""
    print("=" * 60)
    print("TAG Greenland - Password Verification Tool")
    print("=" * 60)
    
    # Test password hashing
    hashing_ok = verify_password_hashing()
    
    # Check existing users
    check_existing_users()
    
    # Interactive password reset
    print("\n" + "=" * 60)
    print("Password Reset Options:")
    print("1. Reset admin password to 'test123'")
    print("2. Reset admin password to 'admin123'")
    print("3. Reset specific user password")
    print("4. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            reset_user_password('admin', 'test123')
            break
        elif choice == '2':
            reset_user_password('admin', 'admin123')
            break
        elif choice == '3':
            username = input("Enter username: ").strip()
            password = input("Enter new password: ").strip()
            reset_user_password(username, password)
            break
        elif choice == '4':
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please enter 1-4.")
    
    print("\n" + "=" * 60)
    if hashing_ok:
        print("✅ Password hashing is working correctly!")
    else:
        print("❌ Password hashing has issues!")
    print("=" * 60)


if __name__ == '__main__':
    main() 
 
 