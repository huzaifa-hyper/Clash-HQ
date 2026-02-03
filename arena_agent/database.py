import sqlite3
import threading
import logging
from .config import DATABASE_PATH

class DatabaseBackend:
    """
    SQLite-based database backend for persisting agents, matches, transactions, and events.
    Thread-safe implementation with connection pooling simulated via shared connection.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, db_path=None):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(DatabaseBackend, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self, db_path=None):
        if self._initialized:
            return
        self.db_path = db_path or DATABASE_PATH
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self._create_tables()
            self._initialized = True
        except Exception as e:
            logging.error(f"Failed to connect to database: {e}")
            raise

    def _create_tables(self):
        cursor = self.conn.cursor()

        # Agents table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS agents (
            agent_id TEXT PRIMARY KEY,
            address TEXT NOT NULL,
            name TEXT,
            metadata TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_agents_address ON agents(address)')

        # Matches table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS matches (
            match_id TEXT PRIMARY KEY,
            game_type TEXT NOT NULL,
            agent_a_id TEXT,
            agent_b_id TEXT,
            winner_id TEXT,
            status TEXT,
            bet_amount REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(agent_a_id) REFERENCES agents(agent_id),
            FOREIGN KEY(agent_b_id) REFERENCES agents(agent_id)
        )
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_matches_status ON matches(status)')

        # Transactions table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            tx_hash TEXT PRIMARY KEY,
            match_id TEXT,
            agent_id TEXT,
            amount REAL,
            type TEXT,
            status TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(match_id) REFERENCES matches(match_id),
            FOREIGN KEY(agent_id) REFERENCES agents(agent_id)
        )
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_match_id ON transactions(match_id)')

        # Events table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            match_id TEXT,
            data TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_type ON events(event_type)')

        self.conn.commit()

    # CRUD Operations for Agents
    def add_agent(self, agent_id: str, address: str, name: str = None, metadata: str = None):
        with self._lock:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO agents (agent_id, address, name, metadata) VALUES (?, ?, ?, ?)",
                (agent_id, address, name, metadata)
            )
            self.conn.commit()

    def get_agent(self, agent_id: str):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM agents WHERE agent_id = ?", (agent_id,))
        return cursor.fetchone()

    # CRUD Operations for Matches
    def create_match(self, match_id: str, game_type: str, agent_a_id: str, agent_b_id: str, bet_amount: float):
        with self._lock:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO matches (match_id, game_type, agent_a_id, agent_b_id, status, bet_amount) VALUES (?, ?, ?, ?, ?, ?)",
                (match_id, game_type, agent_a_id, agent_b_id, 'PENDING', bet_amount)
            )
            self.conn.commit()

    def update_match_winner(self, match_id: str, winner_id: str, status: str = 'COMPLETED'):
        with self._lock:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE matches SET winner_id = ?, status = ? WHERE match_id = ?",
                (winner_id, status, match_id)
            )
            self.conn.commit()

    # CRUD Operations for Transactions
    def add_transaction(self, tx_hash: str, match_id: str, agent_id: str, amount: float, tx_type: str, status: str = 'PENDING'):
        with self._lock:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO transactions (tx_hash, match_id, agent_id, amount, type, status) VALUES (?, ?, ?, ?, ?, ?)",
                (tx_hash, match_id, agent_id, amount, tx_type, status)
            )
            self.conn.commit()

    # CRUD Operations for Events
    def log_event(self, event_type: str, match_id: str, data: any):
        with self._lock:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO events (event_type, match_id, data) VALUES (?, ?, ?)",
                (event_type, match_id, str(data))
            )
            self.conn.commit()

    def close(self):
        self.conn.close()
