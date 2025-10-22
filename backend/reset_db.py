#!/usr/bin/env python3
"""
Reset Database for v2.0
This script backs up the old database and creates a new one with the v2.0 schema.
"""

import os
import shutil
from datetime import datetime
import asyncio
from database.db import engine, Base, init_db

async def reset_database():
    """Reset the database with v2.0 schema."""
    db_path = "cogniverse.db"
    
    # Backup old database if it exists
    if os.path.exists(db_path):
        backup_name = f"cogniverse_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        shutil.copy2(db_path, backup_name)
        print(f"✅ Backed up old database to: {backup_name}")
        
        # Remove old database
        os.remove(db_path)
        print(f"✅ Removed old database: {db_path}")
    
    # Create new database with v2.0 schema
    await init_db()
    print("✅ Created new database with v2.0 schema!")
    print("\n📊 New tables created:")
    print("   - chat_sessions (new in v2.0)")
    print("   - conversation_history (updated with chat_session_id)")
    print("   - user_profiles")
    print("   - document_metadata")
    
    # Also clean up ChromaDB if it exists
    chroma_path = "chroma_db"
    if os.path.exists(chroma_path):
        backup_chroma = f"chroma_db_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.move(chroma_path, backup_chroma)
        print(f"\n✅ Backed up ChromaDB to: {backup_chroma}")
    
    print("\n🚀 Database reset complete! You can now start the backend.")

if __name__ == "__main__":
    asyncio.run(reset_database())

