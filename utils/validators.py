"""
Input validators for Smart Attendance System
"""
import re
from typing import Optional
import phonenumbers
from email_validator import validate_email, EmailNotValidError


class Validators:
    """Collection of validation functions"""
    
    @staticmethod
    def validate_email_address(email: str) -> tuple[bool, Optional[str]]:
        """
        Validate email address
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            validate_email(email, check_deliverability=False)
            return True, None
        except EmailNotValidError as e:
            return False, str(e)
    
    @staticmethod
    def validate_phone_number(phone: str, country: str = "IN") -> tuple[bool, Optional[str]]:
        """
        Validate phone number
        
        Args:
            phone: Phone number string
            country: Country code (default: IN for India)
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            parsed = phonenumbers.parse(phone, country)
            if phonenumbers.is_valid_number(parsed):
                return True, None
            return False, "Invalid phone number"
        except phonenumbers.NumberParseException as e:
            return False, str(e)
    
    @staticmethod
    def validate_roll_number(roll_number: str) -> tuple[bool, Optional[str]]:
        """
        Validate roll number format
        Accepts alphanumeric with optional hyphens/underscores
        """
        if not roll_number:
            return False, "Roll number cannot be empty"
        
        if len(roll_number) < 3 or len(roll_number) > 20:
            return False, "Roll number must be between 3 and 20 characters"
        
        if not re.match(r'^[A-Za-z0-9_-]+$', roll_number):
            return False, "Roll number can only contain letters, numbers, hyphens, and underscores"
        
        return True, None
    
    @staticmethod
    def validate_student_id(student_id: str) -> tuple[bool, Optional[str]]:
        """Validate student ID format"""
        if not student_id:
            return False, "Student ID cannot be empty"
        
        if len(student_id) < 3 or len(student_id) > 50:
            return False, "Student ID must be between 3 and 50 characters"
        
        return True, None
    
    @staticmethod
    def validate_name(name: str, field_name: str = "Name") -> tuple[bool, Optional[str]]:
        """Validate person name"""
        if not name or not name.strip():
            return False, f"{field_name} cannot be empty"
        
        if len(name.strip()) < 2:
            return False, f"{field_name} must be at least 2 characters"
        
        if len(name) > 100:
            return False, f"{field_name} must not exceed 100 characters"
        
        # Allow letters, spaces, hyphens, apostrophes
        if not re.match(r"^[A-Za-z\s\-']+$", name):
            return False, f"{field_name} can only contain letters, spaces, hyphens, and apostrophes"
        
        return True, None
    
    @staticmethod
    def validate_password(password: str) -> tuple[bool, Optional[str]]:
        """
        Validate password strength
        Requirements: min 8 chars, 1 uppercase, 1 lowercase, 1 digit, 1 special char
        """
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        
        if not re.search(r'\d', password):
            return False, "Password must contain at least one digit"
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain at least one special character"
        
        return True, None
    
    @staticmethod
    def validate_username(username: str) -> tuple[bool, Optional[str]]:
        """Validate username format"""
        if not username:
            return False, "Username cannot be empty"
        
        if len(username) < 3 or len(username) > 50:
            return False, "Username must be between 3 and 50 characters"
        
        if not re.match(r'^[A-Za-z0-9_.-]+$', username):
            return False, "Username can only contain letters, numbers, dots, hyphens, and underscores"
        
        return True, None


# Convenience functions
def validate_email_address(email: str) -> tuple[bool, Optional[str]]:
    return Validators.validate_email_address(email)


def validate_phone_number(phone: str, country: str = "IN") -> tuple[bool, Optional[str]]:
    return Validators.validate_phone_number(phone, country)


def validate_roll_number(roll_number: str) -> tuple[bool, Optional[str]]:
    return Validators.validate_roll_number(roll_number)


def validate_name(name: str, field_name: str = "Name") -> tuple[bool, Optional[str]]:
    return Validators.validate_name(name, field_name)


def validate_password(password: str) -> tuple[bool, Optional[str]]:
    return Validators.validate_password(password)


def validate_username(username: str) -> tuple[bool, Optional[str]]:
    return Validators.validate_username(username)
