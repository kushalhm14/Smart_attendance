"""
Database initialization script
Creates tables and adds initial data
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from database.connection import init_db, get_db
from database.models import User, SystemConfig, UserRole
from services import hash_password
from utils import setup_logger
from config import settings
import uuid

logger = setup_logger(__name__)


def create_default_admin():
    """Create default admin user if it doesn't exist"""
    with get_db() as db:
        # Check if admin exists
        admin = db.query(User).filter(User.username == "admin").first()
        
        if not admin:
            logger.info("Creating default admin user...")
            admin = User(
                id=str(uuid.uuid4()),
                username="admin",
                email="admin@attendance.system",
                password_hash=hash_password("Admin123"),  # Change this password!
                role=UserRole.ADMIN,
                department="Administration",
                is_active=True
            )
            db.add(admin)
            db.commit()
            logger.info("✅ Default admin user created (username: admin, password: Admin@123)")
            logger.warning("⚠️  Please change the default admin password immediately!")
        else:
            logger.info("Admin user already exists")


def create_default_config():
    """Create default system configuration"""
    with get_db() as db:
        default_configs = [
            ("recognition_threshold", "0.6", "Face recognition confidence threshold"),
            ("liveness_threshold", "0.8", "Liveness detection confidence threshold"),
            ("min_images_per_student", "5", "Minimum training images required per student"),
            ("max_images_per_student", "10", "Maximum training images allowed per student"),
            ("late_threshold_minutes", "15", "Minutes after class start to mark as late"),
            ("auto_close_minutes", "30", "Minutes after class end to auto-close session"),
            ("session_timeout_minutes", "30", "User session timeout in minutes"),
        ]
        
        for key, value, description in default_configs:
            existing = db.query(SystemConfig).filter(SystemConfig.key == key).first()
            if not existing:
                config = SystemConfig(
                    key=key,
                    value=value,
                    description=description
                )
                db.add(config)
        
        db.commit()
        logger.info("✅ Default system configuration created")


def main():
    """Main initialization function"""
    try:
        logger.info("Starting database initialization...")
        
        # Create tables
        init_db()
        logger.info("✅ Database tables created")
        
        # Create default admin
        create_default_admin()
        
        # Create default config
        create_default_config()
        
        logger.info("🎉 Database initialization completed successfully!")
        logger.info("")
        logger.info("Next steps:")
        logger.info("1. Create a .env file from .env.example")
        logger.info("2. Update encryption keys and database URL in .env")
        logger.info("3. Change the default admin password")
        logger.info("4. Run the application: python main.py")
        
    except Exception as e:
        logger.error(f"❌ Error during initialization: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
