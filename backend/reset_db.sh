#!/bin/bash
# Reset Database for v2.0

echo "🔄 Resetting database for v2.0..."

# Backup old database
if [ -f "cogniverse.db" ]; then
    backup_name="cogniverse_backup_$(date +%Y%m%d_%H%M%S).db"
    cp cogniverse.db "$backup_name"
    echo "✅ Backed up old database to: $backup_name"
    rm cogniverse.db
    echo "✅ Removed old database"
fi

# Backup ChromaDB
if [ -d "chroma_db" ]; then
    backup_chroma="chroma_db_backup_$(date +%Y%m%d_%H%M%S)"
    mv chroma_db "$backup_chroma"
    echo "✅ Backed up ChromaDB to: $backup_chroma"
fi

echo ""
echo "✅ Database reset complete!"
echo "📊 When you restart the backend, it will create:"
echo "   - chat_sessions (new in v2.0)"
echo "   - conversation_history (updated with chat_session_id)"
echo "   - user_profiles"
echo "   - document_metadata"
echo ""
echo "🚀 Now restart the backend: python main.py"

