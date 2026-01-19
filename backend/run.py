#!/usr/bin/env python
"""
Entry point per l'applicazione Flask
"""
import os
from dotenv import load_dotenv
from app import create_app

# Carica le variabili di ambiente dal file .env
load_dotenv()

if __name__ == '__main__':
    # Determinare la modalità di esecuzione
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))

    # Creare l'app
    app = create_app()

    # Avviare il server
    app.run(
        host=host,
        port=port,
        debug=debug_mode
    )
