#!/usr/bin/env python3
"""
SMM Manager Admin Panel Runner
Web interface for database management
"""

import os
import sys
import logging
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Main admin panel startup function"""
    try:
        from services.admin.admin_app import run_admin
        
        print("=" * 60)
        print("SMM MANAGER ADMIN PANEL")
        print("=" * 60)
        print()
        print("Admin panel features:")
        print("   • View all database tables")
        print("   • Create new records")
        print("   • Edit existing records")
        print("   • Delete records")
        print("   • Navigate between tables")
        print()
        print("Admin panel will be available at: http://127.0.0.1:5000")
        print()
        print("Press Ctrl+C to stop")
        print("=" * 60)
        print()
        
        run_admin(host='127.0.0.1', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\n\nAdmin panel stopped by user")
    except Exception as e:
        logger.error(f"Admin panel startup error: {e}")
        print(f"\nAdmin panel startup error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
