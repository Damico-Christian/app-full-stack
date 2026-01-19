"""
Applicazione Flask principale per la gestione dei task
"""
from flask import Flask, jsonify
from flask_cors import CORS
from app.database import MySQLConnector
from app.routes import init_tasks_routes
import logging
import os

# Configurazione logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app(config=None):
    """
    Factory function per creare l'app Flask

    Args:
        config: Configurazione personalizzata (dict)

    Returns:
        Istanza di Flask app
    """
    app = Flask(__name__)

    # Configurazione CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Configurazione database
    db_host = os.getenv('DB_HOST', 'localhost')
    db_user = os.getenv('DB_USER', 'root')
    db_password = os.getenv('DB_PASSWORD', '')
    db_name = os.getenv('DB_NAME', 'task_manager')
    db_port = int(os.getenv('DB_PORT', 3306))

    # Inizializzazione connettore database
    db_connector = MySQLConnector(
        host=db_host,
        user=db_user,
        password=db_password,
        database=db_name,
        port=db_port
    )

    # Connessione al database
    if not db_connector.connect():
        logger.error("Errore di connessione al database")
        raise RuntimeError("Impossibile connettersi al database")

    # Creazione tabella tasks
    if not db_connector.create_tasks_table():
        logger.error("Errore nella creazione della tabella tasks")
        raise RuntimeError("Impossibile creare la tabella tasks")

    # Registrazione rotte
    tasks_bp = init_tasks_routes(db_connector)
    app.register_blueprint(tasks_bp)

    # Rotta di health check
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({'status': 'OK', 'message': 'Server is running'}), 200

    # Rotta di errore 404
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint non trovato'}), 404

    # Rotta di errore 500
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Errore interno del server'}), 500

    # Context per chiudere la connessione al database
    @app.teardown_appcontext
    def close_connection(exception):
        pass  # La connessione verrà chiusa quando l'app viene arrestata

    logger.info("Applicazione Flask inizializzata con successo")
    return app
