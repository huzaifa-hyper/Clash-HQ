from eth_account import Account
from eth_account.messages import encode_defunct
import time

class CryptoManager:
    """
    Handles cryptographic operations including EIP-191 signature verification
    and address recovery from ECDSA signatures.
    """
    def __init__(self):
        self.stats = {
            "verifications": 0,
            "successes": 0,
            "failures": 0,
            "last_verification_time": 0
        }

    def verify_signature(self, message: str, signature: str, expected_address: str) -> bool:
        """
        Verify an EIP-191 signature against an expected address.
        """
        self.stats["verifications"] += 1
        self.stats["last_verification_time"] = time.time()

        try:
            message_hash = encode_defunct(text=message)
            recovered_address = Account.recover_message(message_hash, signature=signature)

            is_valid = recovered_address.lower() == expected_address.lower()
            if is_valid:
                self.stats["successes"] += 1
            else:
                self.stats["failures"] += 1
            return is_valid
        except Exception:
            self.stats["failures"] += 1
            return False

    def recover_address(self, message: str, signature: str) -> str:
        """
        Recover the Ethereum address from a message and its signature.
        """
        try:
            message_hash = encode_defunct(text=message)
            return Account.recover_message(message_hash, signature=signature)
        except Exception:
            return None

    def get_stats(self) -> dict:
        """
        Return signature verification statistics.
        """
        return self.stats
