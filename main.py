"""
Smart Attendance System - Main Entry Point
Professor Dashboard Application
"""
import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

# Add project root to path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

from utils import setup_logger
from config import settings
from database.connection import db_manager

logger = setup_logger(__name__)


def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = {
        'PyQt6': 'PyQt6',
        'sqlalchemy': 'sqlalchemy',
        'cryptography': 'cryptography',
        'cv2': 'opencv-python',
        'numpy': 'numpy',
    }
    
    missing = []
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
        except ImportError:
            missing.append(package_name)
    
    if missing:
        logger.error(f"Missing required packages: {', '.join(missing)}")
        logger.error("Please install: pip install -r requirements.txt")
        return False
    
    return True


def check_database():
    """Check if database is initialized and accessible"""
    if not db_manager.health_check():
        logger.error("Database is not accessible")
        logger.error("Please run: python scripts/init_db.py")
        return False
    
    return True


def check_environment():
    """Check if .env file exists and has required variables"""
    env_file = project_root / ".env"
    
    if not env_file.exists():
        logger.warning(".env file not found")
        logger.warning("Creating .env from .env.example...")
        
        # Copy .env.example to .env
        example_file = project_root / ".env.example"
        if example_file.exists():
            import shutil
            shutil.copy(example_file, env_file)
            logger.info("✅ .env file created")
            logger.warning("⚠️  Please update .env with your configuration")
        else:
            logger.error(".env.example not found")
            return False
    
    # Check critical settings
    try:
        if len(settings.SECRET_KEY) < 32:
            logger.error("SECRET_KEY in .env must be at least 32 characters")
            return False
        
        if len(settings.ENCRYPTION_KEY) < 64:
            logger.error("ENCRYPTION_KEY in .env must be at least 64 characters (32 bytes hex)")
            return False
    except Exception as e:
        logger.error(f"Error validating environment: {e}")
        return False
    
    return True


def main():
    """Main application entry point"""
    try:
        logger.info("="* 60)
        logger.info("Smart Attendance System - Professor Dashboard")
        logger.info(f"Version: {settings.APP_VERSION}")
        logger.info(f"Environment: {settings.ENVIRONMENT}")
        logger.info("="* 60)
        
        # Pre-flight checks
        logger.info("Running pre-flight checks...")
        
        if not check_dependencies():
            sys.exit(1)
        logger.info("✅ Dependencies check passed")
        
        if not check_environment():
            sys.exit(1)
        logger.info("✅ Environment check passed")
        
        if not check_database():
            logger.warning("⚠️  Database not initialized")
            logger.info("Initializing database...")
            from scripts.init_db import main as init_db_main
            init_db_main()
        logger.info("✅ Database check passed")
        
        logger.info("")
        logger.info("All checks passed! Starting application...")
        logger.info("")
        
        # Create QApplication
        app = QApplication(sys.argv)
        app.setApplicationName(settings.APP_NAME)
        app.setApplicationVersion(settings.APP_VERSION)
        # High DPI scaling is enabled by default in PyQt6
        
        # Import and show login window
        from gui.professor.login_window import LoginWindow
        from gui.professor.main_window import MainWindow
        
        login_window = LoginWindow()
        main_window = None
        
        def on_login_success(user):
            """Handle successful login"""
            nonlocal main_window
            logger.info(f"User {user.username} logged in successfully")
            
            # Show main dashboard window
            main_window = MainWindow(user)
            main_window.show()
            
            # Close login window
            login_window.close()
        
        login_window.login_successful.connect(on_login_success)
        login_window.show()
        
        # Start event loop
        return app.exec()
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
