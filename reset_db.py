"""Database cleanup and recovery utility"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

try:
    from selenium_scraper.core.database import DatabaseManager
    from selenium_scraper.config import settings
    from selenium_scraper.logger import setup_logger
    logger = setup_logger(__name__)
except ImportError:
    # Fallback if imports fail
    logger = None
    settings = None
    DatabaseManager = None


def cleanup_database():
    """Clean up corrupted database"""
    print("\n" + "="*60)
    print("DATABASE CLEANUP UTILITY")
    print("="*60)
    
    # Get database file path - use hardcoded default
    base_dir = Path(__file__).parent
    db_path = base_dir / "data" / "scraper.db"
    
    if db_path.exists():
        print(f"\n📁 Found database file: {db_path}")
        try:
            os.remove(db_path)
            print(f"✅ Deleted corrupted database file")
            return True
        except Exception as e:
            print(f"❌ Failed to delete: {e}")
            return False
    else:
        print(f"ℹ️  Database file not found: {db_path}")
        print(f"ℹ️  It will be created when you run the application")
        return True


def reset_database():
    """Full database reset"""
    print("\n" + "="*60)
    print("DATABASE RESET")
    print("="*60)
    
    # Remove database file
    base_dir = Path(__file__).parent
    db_path = base_dir / "data" / "scraper.db"
    
    if db_path.exists():
        print(f"\n📁 Database file: {db_path}")
        try:
            os.remove(db_path)
            print(f"✅ Deleted database file")
            return True
        except Exception as e:
            print(f"❌ Failed to delete: {e}")
            return False
    else:
        print(f"ℹ️  Database file not found: {db_path}")
        print(f"ℹ️  It will be created when you run the application")
        return True


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Database cleanup and recovery utility",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python reset_db.py              Show database status
  python reset_db.py clean        Clean corrupted database
  python reset_db.py reset        Full database reset
        """
    )
    
    parser.add_argument(
        "action",
        nargs="?",
        choices=["clean", "reset"],
        help="Action to perform"
    )
    
    args = parser.parse_args()
    
    if args.action == "clean":
        success = cleanup_database()
    elif args.action == "reset":
        success = reset_database()
    else:
        # Show status
        print("\n" + "="*60)
        print("DATABASE STATUS")
        print("="*60)
        
        base_dir = Path(__file__).parent
        db_path = base_dir / "data" / "scraper.db"
        
        if db_path.exists():
            print(f"\n📁 Database file: {db_path}")
            print(f"📊 File size: {db_path.stat().st_size} bytes")
            print(f"✅ Database file exists")
            print(f"\nTo clean it, run: python reset_db.py clean")
        else:
            print(f"\n⚠️  Database file not found: {db_path}")
            print(f"ℹ️  It will be created when you run the application")
        
        print("\n" + "="*60 + "\n")
        return True
    
    print("\n" + "="*60 + "\n")
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
