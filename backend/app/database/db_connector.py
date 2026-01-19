"""
Database connector per MySQL usando pymysql
"""
import pymysql
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class MySQLConnector:
    """Classe per gestire la connessione e le operazioni con il database MySQL"""

    def __init__(self, host: str, user: str, password: str, database: str, port: int = 3306):
        """
        Inizializza il connettore al database MySQL

        Args:
            host: Indirizzo del server MySQL
            user: Nome utente per l'autenticazione
            password: Password per l'autenticazione
            database: Nome del database
            port: Porta del server MySQL (default: 3306)
        """
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.port = port
        self.connection = None

    def connect(self) -> bool:
        """
        Stabilisce la connessione al database MySQL

        Returns:
            True se la connessione è riuscita, False altrimenti
        """
        try:
            # Per Aiven, disabilitiamo la verifica SSL (o usare certificati appropriati)
            self.connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                port=self.port,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor,
                ssl_verify_cert=False,
                ssl_verify_identity=False
            )
            logger.info(f"Connessione al database {self.database} stabilita")
            return True
        except pymysql.MySQLError as e:
            logger.error(f"Errore di connessione al database: {e}")
            return False

    def disconnect(self) -> None:
        """Chiude la connessione al database"""
        if self.connection:
            self.connection.close()
            logger.info("Connessione al database chiusa")

    def create_tasks_table(self) -> bool:
        """
        Crea la tabella tasks se non esiste

        Returns:
            True se la tabella è stata creata o esiste già, False in caso di errore
        """
        try:
            with self.connection.cursor() as cursor:
                sql = """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    completed BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
                cursor.execute(sql)
                self.connection.commit()
                logger.info("Tabella tasks verificata/creata")
                return True
        except pymysql.MySQLError as e:
            logger.error(f"Errore nella creazione della tabella: {e}")
            return False

    def get_all_tasks(self) -> Optional[List[Dict[str, Any]]]:
        """
        Recupera tutti i task dal database

        Returns:
            Lista di task o None in caso di errore
        """
        try:
            with self.connection.cursor() as cursor:
                sql = "SELECT id, title, completed FROM tasks ORDER BY created_at DESC"
                cursor.execute(sql)
                tasks = cursor.fetchall()
                return tasks
        except pymysql.MySQLError as e:
            logger.error(f"Errore nel recupero dei task: {e}")
            return None

    def add_task(self, title: str) -> Optional[int]:
        """
        Aggiunge un nuovo task al database

        Args:
            title: Titolo del task

        Returns:
            ID del task creato o None in caso di errore
        """
        try:
            with self.connection.cursor() as cursor:
                sql = "INSERT INTO tasks (title, completed) VALUES (%s, %s)"
                cursor.execute(sql, (title, False))
                self.connection.commit()
                task_id = cursor.lastrowid
                logger.info(f"Task creato con ID: {task_id}")
                return task_id
        except pymysql.MySQLError as e:
            logger.error(f"Errore nell'aggiunta del task: {e}")
            return None

    def delete_task(self, task_id: int) -> bool:
        """
        Elimina un task dal database

        Args:
            task_id: ID del task da eliminare

        Returns:
            True se il task è stato eliminato, False in caso di errore
        """
        try:
            with self.connection.cursor() as cursor:
                sql = "DELETE FROM tasks WHERE id = %s"
                cursor.execute(sql, (task_id,))
                self.connection.commit()
                logger.info(f"Task con ID {task_id} eliminato")
                return True
        except pymysql.MySQLError as e:
            logger.error(f"Errore nell'eliminazione del task: {e}")
            return False

    def update_task_status(self, task_id: int, completed: bool) -> bool:
        """
        Aggiorna lo stato di completamento di un task

        Args:
            task_id: ID del task
            completed: Nuovo stato di completamento

        Returns:
            True se l'aggiornamento è riuscito, False in caso di errore
        """
        try:
            with self.connection.cursor() as cursor:
                sql = "UPDATE tasks SET completed = %s WHERE id = %s"
                cursor.execute(sql, (completed, task_id))
                self.connection.commit()
                logger.info(f"Task con ID {task_id} aggiornato")
                return True
        except pymysql.MySQLError as e:
            logger.error(f"Errore nell'aggiornamento del task: {e}")
            return False
