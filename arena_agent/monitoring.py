from prometheus_client import start_http_server, Counter, Gauge, Histogram
import time
import logging
from .config import METRICS_PORT

class MetricsCollector:
    """
    Prometheus-compatible metrics collector for the Arena.
    Tracks 15+ metrics across agents, matches, economics, blockchain, and security.
    """
    def __init__(self):
        # Agent Metrics
        self.active_agents = Gauge('arena_active_agents', 'Number of currently active agents')
        self.agent_registrations = Counter('arena_agent_registrations_total', 'Total number of agent registrations')

        # Match Metrics
        self.active_matches = Gauge('arena_active_matches', 'Number of currently ongoing matches')
        self.matches_started = Counter('arena_matches_started_total', 'Total matches started')
        self.matches_completed = Counter('arena_matches_completed_total', 'Total matches completed')
        self.matches_failed = Counter('arena_matches_failed_total', 'Total matches failed')
        self.match_duration = Histogram('arena_match_duration_seconds', 'Duration of matches in seconds')

        # Economic Metrics
        self.total_volume = Counter('arena_volume_mon_total', 'Total volume processed in MON')
        self.arena_fees_collected = Counter('arena_fees_mon_total', 'Total fees collected by the arena in MON')
        self.payouts_distributed = Counter('arena_payouts_mon_total', 'Total payouts distributed to winners in MON')

        # Blockchain Metrics
        self.tx_sent = Counter('arena_blockchain_tx_sent_total', 'Total blockchain transactions sent')
        self.tx_confirmed = Counter('arena_blockchain_tx_confirmed_total', 'Total blockchain transactions confirmed')
        self.tx_failed = Counter('arena_blockchain_tx_failed_total', 'Total blockchain transactions failed')
        self.gas_used = Counter('arena_blockchain_gas_used_total', 'Total gas consumed')

        # Security Metrics
        self.sig_verifications = Counter('arena_sig_verifications_total', 'Total cryptographic signature verifications')
        self.sig_failures = Counter('arena_sig_failures_total', 'Total cryptographic signature failures')

        # System Metrics
        self.db_errors = Counter('arena_db_errors_total', 'Total database operation errors')

    def start_server(self):
        """Start the Prometheus metrics HTTP server."""
        try:
            start_http_server(METRICS_PORT)
            logging.info(f"Metrics server started on port {METRICS_PORT}")
        except Exception as e:
            logging.error(f"Failed to start metrics server: {e}")

class AlertManager:
    """
    Monitors metrics and triggers alerts when thresholds are exceeded.
    """
    def __init__(self, thresholds=None):
        self.thresholds = thresholds or {
            'sig_failure_rate': 0.1,  # 10%
            'tx_failure_rate': 0.05   # 5%
        }
        self.active_alerts = []

    def check_security(self, verifications, failures):
        if verifications > 0 and (failures / verifications) > self.thresholds['sig_failure_rate']:
            alert = f"High signature failure rate detected: {failures/verifications:.2%}"
            self._trigger_alert(alert)

    def _trigger_alert(self, message):
        logging.warning(f"ALERT: {message}")
        self.active_alerts.append({"time": time.time(), "message": message})

class ArenaDashboard:
    """
    Provides a real-time overview of the Arena's status.
    """
    def __init__(self, metrics_collector):
        self.metrics = metrics_collector

    def get_realtime_stats(self):
        return {
            "agents": {
                "active": self.metrics.active_agents._value.get(),
                "total": self.metrics.agent_registrations._value.get()
            },
            "matches": {
                "ongoing": self.metrics.active_matches._value.get(),
                "completed": self.metrics.matches_completed._value.get()
            },
            "economics": {
                "total_volume": self.metrics.total_volume._value.get(),
                "fees": self.metrics.arena_fees_collected._value.get()
            }
        }
