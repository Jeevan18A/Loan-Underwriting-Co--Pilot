#!/usr/bin/env python3
"""
Blockchain Audit Trail for Credit Decisions
"""

import hashlib
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import logging
from web3 import Web3
import cryptography
from cryptography.fernal import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization
import base64

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class CreditDecision:
    """Credit decision data structure"""
    decision_id: str
    application_id: str
    applicant_id: str
    decision_type: str  # APPROVE, REJECT, REVIEW
    risk_score: float
    risk_level: str
    recommendation: str
    decision_timestamp: str
    decision_maker: str  # AI_SYSTEM, HUMAN_UNDERWRITER, COMMITTEE
    model_version: str
    input_features: Dict[str, Any]
    explanation: Dict[str, Any]
    documents_processed: List[str]
    compliance_checks: Dict[str, bool]
    audit_trail_hash: str
    previous_decision_hash: str
    digital_signature: str
    encrypted_data: str

class BlockchainAuditTrail:
    """Blockchain-based audit trail system"""
    
    def __init__(self, blockchain_provider: str = "ganache"):
        self.blockchain_provider = blockchain_provider
        self.chain = []
        self.difficulty = 4
        self.pending_decisions = []
        
        # Cryptography setup
        self.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.public_key = self.private_key.public_key()
        self.encryption_key = Fernet.generate_key()
        self.cipher_suite = Fernet(self.encryption_key)
        
        # Initialize genesis block
        if not self.chain:
            self.create_genesis_block()
        
        # Web3 connection (for real blockchain integration)
        self.w3 = None
        if blockchain_provider != "local":
            self._connect_to_blockchain()
    
    def _connect_to_blockchain(self):
        """Connect to Ethereum blockchain"""
        try:
            # For demo purposes, using local Ganache
            self.w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))
            
            if self.w3.is_connected():
                logger.info("Connected to Ethereum blockchain")
                # Deploy smart contract (in real implementation)
                # self.contract_address = self.deploy_audit_contract()
            else:
                logger.warning("Failed to connect to blockchain, using local chain")
                
        except Exception as e:
            logger.error(f"Blockchain connection error: {e}")
            self.w3 = None
    
    def create_genesis_block(self):
        """Create the first block in the chain"""
        genesis_block = {
            'index': 0,
            'timestamp': time.time(),
            'decisions': [],
            'previous_hash': '0',
            'nonce': 0,
            'merkle_root': '0'
        }
        
        genesis_block['hash'] = self.calculate_block_hash(genesis_block)
        self.chain.append(genesis_block)
        logger.info("Genesis block created")
    
    def calculate_block_hash(self, block: Dict[str, Any]) -> str:
        """Calculate hash of a block"""
        block_string = json.dumps({
            'index': block['index'],
            'timestamp': block['timestamp'],
            'decisions': block['decisions'],
            'previous_hash': block['previous_hash'],
            'nonce': block['nonce'],
            'merkle_root': block['merkle_root']
        }, sort_keys=True)
        
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def calculate_merkle_root(self, decisions: List[Dict[str, Any]]) -> str:
        """Calculate Merkle root for decisions"""
        if not decisions:
            return '0'
        
        # Hash all decisions
        decision_hashes = []
        for decision in decisions:
            decision_string = json.dumps(decision, sort_keys=True)
            decision_hash = hashlib.sha256(decision_string.encode()).hexdigest()
            decision_hashes.append(decision_hash)
        
        # Build Merkle tree
        while len(decision_hashes) > 1:
            new_level = []
            
            for i in range(0, len(decision_hashes), 2):
                if i + 1 < len(decision_hashes):
                    combined = decision_hashes[i] + decision_hashes[i + 1]
                else:
                    combined = decision_hashes[i] + decision_hashes[i]
                
                new_hash = hashlib.sha256(combined.encode()).hexdigest()
                new_level.append(new_hash)
            
            decision_hashes = new_level
        
        return decision_hashes[0] if decision_hashes else '0'
    
    def proof_of_work(self, block: Dict[str, Any]) -> Dict[str, Any]:
        """Proof of Work mining"""
        block['nonce'] = 0
        target = '0' * self.difficulty
        
        while True:
            block_hash = self.calculate_block_hash(block)
            if block_hash[:self.difficulty] == target:
                break
            block['nonce'] += 1
        
        return block
    
    def create_credit_decision(self, decision_data: Dict[str, Any]) -> CreditDecision:
        """Create a credit decision record"""
        # Generate unique decision ID
        decision_id = f"DEC_{int(time.time())}_{len(self.chain)}"
        
        # Encrypt sensitive data
        sensitive_data = {
            'input_features': decision_data.get('input_features', {}),
            'explanation': decision_data.get('explanation', {}),
            'applicant_id': decision_data.get('applicant_id', '')
        }
        
        encrypted_data = self.encrypt_data(json.dumps(sensitive_data))
        
        # Create decision object
        decision = CreditDecision(
            decision_id=decision_id,
            application_id=decision_data.get('application_id', ''),
            applicant_id=decision_data.get('applicant_id', ''),
            decision_type=decision_data.get('decision_type', 'REVIEW'),
            risk_score=decision_data.get('risk_score', 0.0),
            risk_level=decision_data.get('risk_level', 'MEDIUM'),
            recommendation=decision_data.get('recommendation', 'REVIEW'),
            decision_timestamp=datetime.now().isoformat(),
            decision_maker=decision_data.get('decision_maker', 'AI_SYSTEM'),
            model_version=decision_data.get('model_version', 'v1.0'),
            input_features={},  # Encrypted
            explanation={},  # Encrypted
            documents_processed=decision_data.get('documents_processed', []),
            compliance_checks=decision_data.get('compliance_checks', {}),
            audit_trail_hash='',
            previous_decision_hash=self.get_last_decision_hash(),
            digital_signature='',
            encrypted_data=encrypted_data
        )
        
        # Calculate audit trail hash
        decision.audit_trail_hash = self.calculate_decision_hash(decision)
        
        # Sign the decision
        decision.digital_signature = self.sign_decision(decision)
        
        return decision
    
    def calculate_decision_hash(self, decision: CreditDecision) -> str:
        """Calculate hash for a decision"""
        decision_data = {
            'decision_id': decision.decision_id,
            'application_id': decision.application_id,
            'decision_type': decision.decision_type,
            'risk_score': decision.risk_score,
            'risk_level': decision.risk_level,
            'recommendation': decision.recommendation,
            'decision_timestamp': decision.decision_timestamp,
            'decision_maker': decision.decision_maker,
            'model_version': decision.model_version,
            'encrypted_data': decision.encrypted_data,
            'previous_decision_hash': decision.previous_decision_hash
        }
        
        decision_string = json.dumps(decision_data, sort_keys=True)
        return hashlib.sha256(decision_string.encode()).hexdigest()
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        encrypted_data = self.cipher_suite.encrypt(data.encode())
        return base64.b64encode(encrypted_data).decode()
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        encrypted_bytes = base64.b64decode(encrypted_data.encode())
        decrypted_data = self.cipher_suite.decrypt(encrypted_bytes)
        return decrypted_data.decode()
    
    def sign_decision(self, decision: CreditDecision) -> str:
        """Digitally sign a decision"""
        decision_data = self.calculate_decision_hash(decision).encode()
        
        signature = self.private_key.sign(
            decision_data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        return base64.b64encode(signature).decode()
    
    def verify_signature(self, decision: CreditDecision) -> bool:
        """Verify digital signature"""
        try:
            decision_data = self.calculate_decision_hash(decision).encode()
            signature = base64.b64decode(decision.digital_signature.encode())
            
            self.public_key.verify(
                signature,
                decision_data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Signature verification failed: {e}")
            return False
    
    def get_last_decision_hash(self) -> str:
        """Get hash of the last decision"""
        if not self.chain:
            return '0'
        
        last_block = self.chain[-1]
        if last_block['decisions']:
            last_decision = last_block['decisions'][-1]
            return last_decision.get('audit_trail_hash', '0')
        
        return '0'
    
    def add_decision_to_block(self, decision_data: Dict[str, Any]) -> str:
        """Add a credit decision to the blockchain"""
        try:
            # Create credit decision
            decision = self.create_credit_decision(decision_data)
            
            # Verify signature
            if not self.verify_signature(decision):
                raise ValueError("Invalid digital signature")
            
            # Add to pending decisions
            self.pending_decisions.append(asdict(decision))
            
            # Mine new block if we have enough decisions or time has passed
            if len(self.pending_decisions) >= 10 or time.time() - self.chain[-1]['timestamp'] > 300:
                self.mine_new_block()
            
            logger.info(f"Decision {decision.decision_id} added to blockchain")
            return decision.decision_id
            
        except Exception as e:
            logger.error(f"Error adding decision to blockchain: {e}")
            raise
    
    def mine_new_block(self) -> Dict[str, Any]:
        """Mine a new block with pending decisions"""
        if not self.pending_decisions:
            return None
        
        # Create new block
        new_block = {
            'index': len(self.chain),
            'timestamp': time.time(),
            'decisions': self.pending_decisions.copy(),
            'previous_hash': self.chain[-1]['hash'],
            'nonce': 0,
            'merkle_root': self.calculate_merkle_root(self.pending_decisions)
        }
        
        # Mine the block
        mined_block = self.proof_of_work(new_block)
        
        # Add to chain
        self.chain.append(mined_block)
        
        # Clear pending decisions
        self.pending_decisions.clear()
        
        # Sync with blockchain if connected
        if self.w3:
            self.sync_with_blockchain(mined_block)
        
        logger.info(f"New block {mined_block['index']} mined")
        return mined_block
    
    def sync_with_blockchain(self, block: Dict[str, Any]):
        """Sync with Ethereum blockchain"""
        try:
            # In real implementation, this would interact with smart contract
            # For demo, just log the sync
            logger.info(f"Block {block['index']} synced with blockchain")
            
        except Exception as e:
            logger.error(f"Blockchain sync error: {e}")
    
    def verify_chain_integrity(self) -> bool:
        """Verify the integrity of the entire blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            # Check previous hash
            if current_block['previous_hash'] != previous_block['hash']:
                logger.error(f"Chain integrity broken at block {i}")
                return False
            
            # Check current hash
            calculated_hash = self.calculate_block_hash(current_block)
            if current_block['hash'] != calculated_hash:
                logger.error(f"Block hash mismatch at block {i}")
                return False
            
            # Verify Merkle root
            calculated_merkle = self.calculate_merkle_root(current_block['decisions'])
            if current_block['merkle_root'] != calculated_merkle:
                logger.error(f"Merkle root mismatch at block {i}")
                return False
        
        logger.info("Blockchain integrity verified")
        return True
    
    def get_decision_by_id(self, decision_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific decision by ID"""
        for block in self.chain:
            for decision in block['decisions']:
                if decision['decision_id'] == decision_id:
                    return decision
        
        return None
    
    def get_decisions_by_applicant(self, applicant_id: str) -> List[Dict[str, Any]]:
        """Get all decisions for an applicant"""
        applicant_decisions = []
        
        for block in self.chain:
            for decision in block['decisions']:
                # Decrypt applicant ID for comparison
                try:
                    decrypted_data = json.loads(self.decrypt_data(decision['encrypted_data']))
                    if decrypted_data.get('applicant_id') == applicant_id:
                        applicant_decisions.append(decision)
                except:
                    # If decryption fails, skip
                    continue
        
        return applicant_decisions
    
    def get_audit_trail_summary(self) -> Dict[str, Any]:
        """Get summary of the audit trail"""
        total_decisions = sum(len(block['decisions']) for block in self.chain)
        
        # Count decision types
        decision_counts = {'APPROVE': 0, 'REJECT': 0, 'REVIEW': 0}
        risk_levels = {'VERY LOW': 0, 'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'VERY HIGH': 0}
        
        for block in self.chain:
            for decision in block['decisions']:
                decision_type = decision.get('decision_type', 'REVIEW')
                risk_level = decision.get('risk_level', 'MEDIUM')
                
                decision_counts[decision_type] = decision_counts.get(decision_type, 0) + 1
                risk_levels[risk_level] = risk_levels.get(risk_level, 0) + 1
        
        return {
            'total_blocks': len(self.chain),
            'total_decisions': total_decisions,
            'decision_counts': decision_counts,
            'risk_level_distribution': risk_levels,
            'chain_integrity': self.verify_chain_integrity(),
            'last_block_timestamp': self.chain[-1]['timestamp'] if self.chain else None,
            'pending_decisions': len(self.pending_decisions)
        }
    
    def export_audit_trail(self) -> Dict[str, Any]:
        """Export the entire audit trail"""
        return {
            'blockchain': self.chain,
            'summary': self.get_audit_trail_summary(),
            'export_timestamp': datetime.now().isoformat(),
            'chain_integrity': self.verify_chain_integrity()
        }
    
    def create_compliance_report(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """Create compliance report for a date range"""
        start_timestamp = datetime.fromisoformat(start_date).timestamp()
        end_timestamp = datetime.fromisoformat(end_date).timestamp()
        
        compliance_decisions = []
        
        for block in self.chain:
            block_timestamp = block['timestamp']
            
            if start_timestamp <= block_timestamp <= end_timestamp:
                for decision in block['decisions']:
                    # Check compliance
                    compliance_checks = decision.get('compliance_checks', {})
                    is_compliant = all(compliance_checks.values())
                    
                    compliance_decisions.append({
                        'decision_id': decision['decision_id'],
                        'application_id': decision['application_id'],
                        'decision_type': decision['decision_type'],
                        'risk_score': decision['risk_score'],
                        'compliant': is_compliant,
                        'compliance_checks': compliance_checks,
                        'timestamp': decision['decision_timestamp']
                    })
        
        # Calculate compliance metrics
        total_decisions = len(compliance_decisions)
        compliant_decisions = sum(1 for d in compliance_decisions if d['compliant'])
        compliance_rate = (compliant_decisions / total_decisions * 100) if total_decisions > 0 else 0
        
        return {
            'period': {'start': start_date, 'end': end_date},
            'total_decisions': total_decisions,
            'compliant_decisions': compliant_decisions,
            'compliance_rate': compliance_rate,
            'decisions': compliance_decisions,
            'report_timestamp': datetime.now().isoformat()
        }

# Initialize blockchain audit trail
blockchain_audit = BlockchainAuditTrail()

def add_credit_decision(decision_data: Dict[str, Any]) -> str:
    """Public function to add credit decision to blockchain"""
    return blockchain_audit.add_decision_to_block(decision_data)

def get_audit_trail_summary() -> Dict[str, Any]:
    """Public function to get audit trail summary"""
    return blockchain_audit.get_audit_trail_summary()

def verify_blockchain_integrity() -> bool:
    """Public function to verify blockchain integrity"""
    return blockchain_audit.verify_chain_integrity()

def create_compliance_report(start_date: str, end_date: str) -> Dict[str, Any]:
    """Public function to create compliance report"""
    return blockchain_audit.create_compliance_report(start_date, end_date)

def get_decision_by_id(decision_id: str) -> Optional[Dict[str, Any]]:
    """Public function to get decision by ID"""
    return blockchain_audit.get_decision_by_id(decision_id)

# Demo function to create sample decisions
def create_sample_decision():
    """Create a sample credit decision for demo"""
    sample_decision = {
        'application_id': f"APP_{int(time.time())}",
        'applicant_id': f"APP_{int(time.time())}_123",
        'decision_type': 'APPROVE',
        'risk_score': 0.25,
        'risk_level': 'LOW',
        'recommendation': 'APPROVE WITH STANDARD TERMS',
        'decision_maker': 'AI_SYSTEM',
        'model_version': 'v2.1',
        'input_features': {
            'INVESTMENT_TOTAL': 10000000,
            'ACCCURRENTBALANCE': 500000,
            'DUE_PAYMENT': 0,
            'CLIENT_TYPE': 'Urban'
        },
        'explanation': {
            'top_factors': [
                {'feature': 'INVESTMENT_TOTAL', 'importance': 0.35},
                {'feature': 'ACCCURRENTBALANCE', 'importance': 0.25}
            ]
        },
        'documents_processed': ['bank_statement.pdf', 'itr_filing.pdf'],
        'compliance_checks': {
            'kyc_verified': True,
            'aml_check_passed': True,
            'credit_limit_check': True,
            'regulatory_compliance': True
        }
    }
    
    return add_credit_decision(sample_decision)
