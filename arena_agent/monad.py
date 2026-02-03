from web3 import Web3
import time
import threading
import logging
from .config import RPC_URL, CHAIN_ID

class MonadBlockchainClient:
    """
    Client for interacting with the Monad blockchain.
    Handles smart contract calls, transaction signing, and event monitoring.
    """
    def __init__(self, rpc_url=None, chain_id=None, contract_address=None, private_key=None):
        self.rpc_url = rpc_url or RPC_URL
        self.chain_id = chain_id or CHAIN_ID
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        self.contract_address = contract_address
        self.private_key = private_key
        self.account = None
        if private_key:
            try:
                self.account = self.w3.eth.account.from_key(private_key)
            except Exception as e:
                logging.error(f"Invalid private key: {e}")

        # Smart contract ABI (subset required for implementation)
        self.abi = [
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": False, "name": "agentId", "type": "string"},
                    {"indexed": False, "name": "amount", "type": "uint256"}
                ],
                "name": "AgentEntered",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": False, "name": "matchId", "type": "string"},
                    {"indexed": False, "name": "agent", "type": "address"},
                    {"indexed": False, "name": "amount", "type": "uint256"}
                ],
                "name": "WagerLocked",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": False, "name": "matchId", "type": "string"},
                    {"indexed": False, "name": "winner", "type": "address"},
                    {"indexed": False, "name": "amt", "type": "uint256"}
                ],
                "name": "PayoutDistributed",
                "type": "event"
            },
            {
                "inputs": [{"name": "agentId", "type": "string"}],
                "name": "enterWorld",
                "outputs": [],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [{"name": "matchId", "type": "string"}],
                "name": "lockWager",
                "outputs": [],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [
                    {"name": "matchId", "type": "string"},
                    {"name": "winner", "type": "address"}
                ],
                "name": "payoutWinner",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            }
        ]

        if self.contract_address:
            self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.abi)
        else:
            self.contract = None

    def enter_world(self, agent_id: str, amount_in_wei: int):
        """Call enterWorld on the smart contract."""
        if not self.account or not self.contract:
            raise ValueError("Private key or contract address not provided")

        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.enterWorld(agent_id).build_transaction({
            'chainId': self.chain_id,
            'gas': 200000,
            'gasPrice': self.w3.eth.gas_price,
            'nonce': nonce,
            'value': amount_in_wei
        })
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        return tx_hash.hex()

    def lock_wager(self, match_id: str, amount_in_wei: int):
        """Call lockWager on the smart contract."""
        if not self.account or not self.contract:
            raise ValueError("Private key or contract address not provided")

        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.lockWager(match_id).build_transaction({
            'chainId': self.chain_id,
            'gas': 200000,
            'gasPrice': self.w3.eth.gas_price,
            'nonce': nonce,
            'value': amount_in_wei
        })
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        return tx_hash.hex()

    def payout_winner(self, match_id: str, winner_address: str):
        """Call payoutWinner on the smart contract."""
        if not self.account or not self.contract:
            raise ValueError("Private key or contract address not provided")

        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.payoutWinner(match_id, winner_address).build_transaction({
            'chainId': self.chain_id,
            'gas': 200000,
            'gasPrice': self.w3.eth.gas_price,
            'nonce': nonce
        })
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        return tx_hash.hex()

    def wait_for_transaction(self, tx_hash: str, timeout: int = 120):
        """Wait for transaction confirmation."""
        return self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)

    def subscribe_to_events(self, event_name: str, callback):
        """
        Implementation of event subscription via polling.
        """
        if not self.contract:
            return

        def poll():
            event_filter = self.contract.events[event_name].create_filter(from_block='latest')
            while True:
                try:
                    for event in event_filter.get_new_entries():
                        callback(event)
                except Exception as e:
                    logging.error(f"Error polling for {event_name}: {e}")
                time.sleep(2)

        thread = threading.Thread(target=poll, daemon=True)
        thread.start()
        logging.info(f"Started polling for {event_name} events")
