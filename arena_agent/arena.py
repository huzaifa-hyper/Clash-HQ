import logging
from .config import *
from .crypto import CryptoManager
from .database import DatabaseBackend
from .monad import MonadBlockchainClient
from .monitoring import MetricsCollector, AlertManager, ArenaDashboard

class ProductionArenaAgent:
    """
    The main Arena Agent that integrates all production features.
    Handles security, persistence, blockchain interaction, and monitoring.
    """
    def __init__(self, config_dict: dict = None):
        self.config = config_dict or {}

        # Extract configurations
        db_path = self.config.get('database', {}).get('path', DATABASE_PATH)
        bc_config = self.config.get('blockchain', {})
        rpc_url = bc_config.get('rpc_url', RPC_URL)
        chain_id = bc_config.get('chain_id', CHAIN_ID)
        contract_addr = bc_config.get('contract_address')
        priv_key = bc_config.get('private_key')

        # Initialize core components
        self.crypto = CryptoManager()
        self.db = DatabaseBackend(db_path=db_path)
        self.blockchain = MonadBlockchainClient(
            rpc_url=rpc_url,
            chain_id=chain_id,
            contract_address=contract_addr,
            private_key=priv_key
        )
        self.metrics = MetricsCollector()
        self.alerts = AlertManager()
        self.dashboard = ArenaDashboard(self.metrics)

        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger("ArenaAgent")
        self.logger.info("Production Arena Agent initialized")

    def start(self):
        """Start the Arena Agent services."""
        self.logger.info("Starting Arena services...")
        self.metrics.start_server()

        # Start event listeners
        if self.blockchain.contract:
            self.blockchain.subscribe_to_events("AgentEntered", self._on_agent_entered)
            self.blockchain.subscribe_to_events("WagerLocked", self._on_wager_locked)
        else:
            self.logger.warning("Blockchain contract not configured, event listeners not started")

    def get_status(self) -> dict:
        """Get the current status of the Arena."""
        return {
            "status": "operational",
            "version": "1.0.0",
            "chain_id": self.blockchain.chain_id,
            "metrics": self.dashboard.get_realtime_stats(),
            "security": self.crypto.get_stats()
        }

    def _on_agent_entered(self, event):
        self.logger.info(f"Agent entered event: {event}")
        self.metrics.agent_registrations.inc()

    def _on_wager_locked(self, event):
        self.logger.info(f"Wager locked event: {event}")
        self.metrics.active_matches.inc()
        self.metrics.matches_started.inc()

    def handle_payout(self, match_id: str, winner_address: str):
        """Handle payout for a completed match."""
        try:
            self.logger.info(f"Processing payout for match {match_id} to {winner_address}")
            tx_hash = self.blockchain.payout_winner(match_id, winner_address)
            self.db.add_transaction(tx_hash, match_id, None, WINNER_PAYOUT, 'PAYOUT')
            self.metrics.tx_sent.inc()

            # Wait for confirmation
            receipt = self.blockchain.wait_for_transaction(tx_hash)
            if receipt.status == 1:
                self.metrics.tx_confirmed.inc()
                self.metrics.payouts_distributed.inc(WINNER_PAYOUT)
                self.metrics.arena_fees_collected.inc(ARENA_FEE)
                self.metrics.total_volume.inc(TOTAL_POT)
                self.logger.info(f"Payout confirmed: {tx_hash}")
            else:
                self.metrics.tx_failed.inc()
                self.logger.error(f"Payout failed: {tx_hash}")

        except Exception as e:
            self.logger.error(f"Error handling payout: {e}")
            self.metrics.db_errors.inc()
