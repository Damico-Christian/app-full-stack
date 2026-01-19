"""
Rotte API Flask per la gestione dei task
"""
from flask import Blueprint, request, jsonify
from app.database import MySQLConnector
import logging

logger = logging.getLogger(__name__)

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api')


def init_tasks_routes(db_connector: MySQLConnector):
    """
    Inizializza le rotte dei task con il connettore al database

    Args:
        db_connector: Istanza di MySQLConnector
    """

    @tasks_bp.route('/tasks', methods=['GET'])
    def get_tasks():
        """Recupera tutti i task"""
        try:
            tasks = db_connector.get_all_tasks()
            if tasks is None:
                return jsonify({'error': 'Errore nel recupero dei task'}), 500
            return jsonify(tasks), 200
        except Exception as e:
            logger.error(f"Errore in get_tasks: {e}")
            return jsonify({'error': str(e)}), 500

    @tasks_bp.route('/tasks', methods=['POST'])
    def create_task():
        """Crea un nuovo task"""
        try:
            data = request.get_json()

            if not data or 'title' not in data:
                return jsonify({'error': 'Title è obbligatorio'}), 400

            title = data['title'].strip()
            if not title:
                return jsonify({'error': 'Title non può essere vuoto'}), 400

            task_id = db_connector.add_task(title)
            if task_id is None:
                return jsonify({'error': 'Errore nella creazione del task'}), 500

            return jsonify({
                'id': task_id,
                'title': title,
                'completed': False
            }), 201

        except Exception as e:
            logger.error(f"Errore in create_task: {e}")
            return jsonify({'error': str(e)}), 500

    @tasks_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
    def delete_task(task_id):
        """Elimina un task"""
        try:
            success = db_connector.delete_task(task_id)
            if not success:
                return jsonify({'error': 'Errore nell\'eliminazione del task'}), 500

            return jsonify({'message': 'Task eliminato con successo'}), 200

        except Exception as e:
            logger.error(f"Errore in delete_task: {e}")
            return jsonify({'error': str(e)}), 500

    @tasks_bp.route('/tasks/<int:task_id>/toggle', methods=['PUT'])
    def toggle_task_status(task_id):
        """Cambia lo stato di completamento di un task"""
        try:
            data = request.get_json()

            if not data or 'completed' not in data:
                return jsonify({'error': 'Completed è obbligatorio'}), 400

            completed = data['completed']
            success = db_connector.update_task_status(task_id, completed)

            if not success:
                return jsonify({'error': 'Errore nell\'aggiornamento del task'}), 500

            return jsonify({'message': 'Task aggiornato con successo'}), 200

        except Exception as e:
            logger.error(f"Errore in toggle_task_status: {e}")
            return jsonify({'error': str(e)}), 500

    return tasks_bp
