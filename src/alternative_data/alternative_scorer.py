#!/usr/bin/env python3
"""
Alternative Data Scoring Model for Enhanced Credit Assessment
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, accuracy_score, classification_report
import joblib
import json
from datetime import datetime, timedelta
import requests
import hashlib
from typing import Dict, List, Any, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AlternativeDataScorer:
    """Advanced alternative data scoring system"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.encoders = {}
        self.feature_weights = {}
        
        # Alternative data sources
        self.data_sources = {
            'digital_footprint': {
                'features': ['social_media_activity', 'app_usage_patterns', 'device_type', 
                           'online_purchases', 'subscription_services'],
                'weight': 0.15
            },
            'behavioral_patterns': {
                'features': ['transaction_frequency', 'spending_categories', 'saving_habits', 
                           'bill_payment_consistency', 'cash_withdrawal_patterns'],
                'weight': 0.20
            },
            'psychometric': {
                'features': ['risk_tolerance', 'financial_discipline', 'impulse_buying', 
                           'planning_horizon', 'stress_resilience'],
                'weight': 0.10
            },
            'utility_payments': {
                'features': ['electricity_bill_consistency', 'phone_bill_payment', 
                           'internet_payment_history', 'water_bill_payment'],
                'weight': 0.15
            },
            'social_sentiment': {
                'features': ['community_reputation', 'professional_network', 
                           'online_reviews', 'social_influence_score'],
                'weight': 0.10
            },
            'economic_context': {
                'features': ['local_economic_index', 'industry_growth', 
                           'employment_stability', 'regional_development'],
                'weight': 0.15
            },
            'alternative_credit': {
                'features': ['micro_loan_history', 'peer_to_peer_repayments', 
                           'buy_now_pay_later', 'digital_wallet_usage'],
                'weight': 0.15
            }
        }
        
        # Initialize models for each data source
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize ML models for each data source"""
        for source in self.data_sources:
            self.models[source] = {
                'primary': RandomForestClassifier(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42,
                    class_weight='balanced'
                ),
                'ensemble': GradientBoostingClassifier(
                    n_estimators=100,
                    learning_rate=0.1,
                    max_depth=6,
                    random_state=42
                )
            }
            
            self.scalers[source] = StandardScaler()
            self.encoders[source] = {}
    
    def extract_digital_footprint(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract digital footprint features"""
        features = {}
        
        # Social media activity (simulated)
        social_data = user_data.get('social_media', {})
        features['social_media_activity'] = self._calculate_social_score(social_data)
        
        # App usage patterns
        app_data = user_data.get('app_usage', {})
        features['app_usage_patterns'] = self._analyze_app_usage(app_data)
        
        # Device type
        features['device_type'] = self._encode_device_type(user_data.get('device_type', 'unknown'))
        
        # Online purchases
        purchase_data = user_data.get('online_purchases', {})
        features['online_purchases'] = self._analyze_purchase_behavior(purchase_data)
        
        # Subscription services
        subscriptions = user_data.get('subscriptions', [])
        features['subscription_services'] = len(subscriptions)
        
        return features
    
    def extract_behavioral_patterns(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract behavioral pattern features"""
        features = {}
        
        # Transaction frequency
        transactions = user_data.get('transactions', [])
        features['transaction_frequency'] = len(transactions) / 30  # Daily average
        
        # Spending categories
        features['spending_categories'] = self._analyze_spending_categories(transactions)
        
        # Saving habits
        savings_data = user_data.get('savings', {})
        features['saving_habits'] = self._calculate_saving_score(savings_data)
        
        # Bill payment consistency
        bills = user_data.get('bills', [])
        features['bill_payment_consistency'] = self._calculate_payment_consistency(bills)
        
        # Cash withdrawal patterns
        withdrawals = user_data.get('cash_withdrawals', [])
        features['cash_withdrawal_patterns'] = self._analyze_withdrawal_patterns(withdrawals)
        
        return features
    
    def extract_psychometric_features(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract psychometric assessment features"""
        psychometric = user_data.get('psychometric', {})
        
        features = {
            'risk_tolerance': psychometric.get('risk_tolerance', 0.5),
            'financial_discipline': psychometric.get('financial_discipline', 0.5),
            'impulse_buying': psychometric.get('impulse_buying', 0.5),
            'planning_horizon': psychometric.get('planning_horizon', 0.5),
            'stress_resilience': psychometric.get('stress_resilience', 0.5)
        }
        
        return features
    
    def extract_utility_payment_features(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract utility payment history features"""
        utilities = user_data.get('utilities', {})
        
        features = {
            'electricity_bill_consistency': self._calculate_utility_consistency(
                utilities.get('electricity', [])
            ),
            'phone_bill_payment': self._calculate_utility_consistency(
                utilities.get('phone', [])
            ),
            'internet_payment_history': self._calculate_utility_consistency(
                utilities.get('internet', [])
            ),
            'water_bill_payment': self._calculate_utility_consistency(
                utilities.get('water', [])
            )
        }
        
        return features
    
    def extract_social_sentiment_features(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract social sentiment and reputation features"""
        social = user_data.get('social_reputation', {})
        
        features = {
            'community_reputation': social.get('community_score', 0.5),
            'professional_network': social.get('professional_connections', 0),
            'online_reviews': social.get('review_score', 0.5),
            'social_influence_score': social.get('influence_score', 0.5)
        }
        
        return features
    
    def extract_economic_context_features(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract economic context features"""
        economic = user_data.get('economic_context', {})
        
        features = {
            'local_economic_index': economic.get('local_index', 0.5),
            'industry_growth': economic.get('industry_growth', 0.5),
            'employment_stability': economic.get('employment_stability', 0.5),
            'regional_development': economic.get('regional_development', 0.5)
        }
        
        return features
    
    def extract_alternative_credit_features(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract alternative credit history features"""
        alt_credit = user_data.get('alternative_credit', {})
        
        features = {
            'micro_loan_history': self._calculate_micro_loan_score(alt_credit.get('micro_loans', [])),
            'peer_to_peer_repayments': self._calculate_p2p_score(alt_credit.get('p2p_loans', [])),
            'buy_now_pay_later': self._calculate_bnpl_score(alt_credit.get('bnpl', [])),
            'digital_wallet_usage': self._calculate_wallet_score(alt_credit.get('digital_wallets', []))
        }
        
        return features
    
    # Helper methods for feature extraction
    def _calculate_social_score(self, social_data: Dict[str, Any]) -> float:
        """Calculate social media activity score"""
        if not social_data:
            return 0.5
        
        activity_score = 0.0
        
        # Post frequency (normalized)
        posts = social_data.get('posts_per_month', 0)
        activity_score += min(posts / 30, 1.0) * 0.3
        
        # Engagement rate
        engagement = social_data.get('engagement_rate', 0)
        activity_score += engagement * 0.4
        
        # Account age (older is more stable)
        account_age = social_data.get('account_age_months', 0)
        activity_score += min(account_age / 60, 1.0) * 0.3
        
        return min(activity_score, 1.0)
    
    def _analyze_app_usage(self, app_data: Dict[str, Any]) -> float:
        """Analyze app usage patterns"""
        if not app_data:
            return 0.5
        
        # Financial app usage is positive
        financial_apps = app_data.get('financial_apps', 0)
        total_apps = app_data.get('total_apps', 1)
        
        financial_ratio = financial_apps / max(total_apps, 1)
        
        # Daily active usage
        daily_usage = app_data.get('daily_usage_hours', 0)
        usage_score = min(daily_usage / 8, 1.0)  # 8 hours as max
        
        return (financial_ratio * 0.6 + usage_score * 0.4)
    
    def _encode_device_type(self, device_type: str) -> float:
        """Encode device type as numeric score"""
        device_scores = {
            'ios': 0.8,      # Higher creditworthiness
            'android': 0.6,
            'windows': 0.5,
            'feature_phone': 0.3,
            'unknown': 0.5
        }
        return device_scores.get(device_type.lower(), 0.5)
    
    def _analyze_purchase_behavior(self, purchase_data: Dict[str, Any]) -> float:
        """Analyze online purchase behavior"""
        if not purchase_data:
            return 0.5
        
        # Purchase frequency
        frequency = purchase_data.get('purchases_per_month', 0)
        frequency_score = min(frequency / 20, 1.0)
        
        # Average purchase amount (moderate amounts are better)
        avg_amount = purchase_data.get('avg_purchase_amount', 0)
        amount_score = 1.0 - abs(avg_amount - 5000) / 10000  # Optimal around ₹5000
        amount_score = max(0, min(1, amount_score))
        
        # Return rate (lower is better)
        return_rate = purchase_data.get('return_rate', 0)
        return_score = max(0, 1 - return_rate)
        
        return (frequency_score * 0.3 + amount_score * 0.4 + return_score * 0.3)
    
    def _analyze_spending_categories(self, transactions: List[Dict[str, Any]]) -> float:
        """Analyze spending category patterns"""
        if not transactions:
            return 0.5
        
        # Categorize spending
        categories = {}
        for tx in transactions:
            category = tx.get('category', 'other')
            amount = tx.get('amount', 0)
            categories[category] = categories.get(category, 0) + amount
        
        total_spending = sum(categories.values())
        if total_spending == 0:
            return 0.5
        
        # Calculate diversity score (more diverse spending is better)
        diversity = len(categories) / max(len(transactions), 1)
        
        # Essential vs discretionary spending
        essential_spending = categories.get('essential', 0) + categories.get('utilities', 0)
        essential_ratio = essential_spending / total_spending
        
        # Balance between essential and discretionary (0.4-0.6 is optimal)
        balance_score = 1.0 - abs(essential_ratio - 0.5) * 2
        
        return (diversity * 0.4 + balance_score * 0.6)
    
    def _calculate_saving_score(self, savings_data: Dict[str, Any]) -> float:
        """Calculate saving habits score"""
        if not savings_data:
            return 0.5
        
        # Savings rate
        income = savings_data.get('monthly_income', 0)
        savings = savings_data.get('monthly_savings', 0)
        
        if income == 0:
            return 0.5
        
        savings_rate = savings / income
        savings_score = min(savings_rate / 0.3, 1.0)  # 30% savings rate is optimal
        
        # Consistency of savings
        consistency = savings_data.get('savings_consistency', 0.5)
        
        return (savings_score * 0.7 + consistency * 0.3)
    
    def _calculate_payment_consistency(self, bills: List[Dict[str, Any]]) -> float:
        """Calculate bill payment consistency"""
        if not bills:
            return 0.5
        
        on_time_payments = 0
        for bill in bills:
            if bill.get('paid_on_time', False):
                on_time_payments += 1
        
        consistency = on_time_payments / len(bills)
        return consistency
    
    def _analyze_withdrawal_patterns(self, withdrawals: List[Dict[str, Any]]) -> float:
        """Analyze cash withdrawal patterns"""
        if not withdrawals:
            return 0.5
        
        # Frequency (moderate is better)
        frequency = len(withdrawals) / 30  # Daily average
        frequency_score = 1.0 - abs(frequency - 2) / 10  # Optimal around 2 per day
        
        # Average amount (moderate amounts are better)
        amounts = [w.get('amount', 0) for w in withdrawals]
        avg_amount = np.mean(amounts) if amounts else 0
        amount_score = 1.0 - abs(avg_amount - 2000) / 10000  # Optimal around ₹2000
        
        return max(0, min(1, (frequency_score * 0.6 + amount_score * 0.4)))
    
    def _calculate_utility_consistency(self, utility_payments: List[Dict[str, Any]]) -> float:
        """Calculate utility payment consistency"""
        if not utility_payments:
            return 0.5
        
        on_time = sum(1 for payment in utility_payments if payment.get('paid_on_time', False))
        return on_time / len(utility_payments)
    
    def _calculate_micro_loan_score(self, micro_loans: List[Dict[str, Any]]) -> float:
        """Calculate micro loan repayment score"""
        if not micro_loans:
            return 0.5
        
        repaid_on_time = sum(1 for loan in micro_loans if loan.get('repaid_on_time', False))
        return repaid_on_time / len(micro_loans)
    
    def _calculate_p2p_score(self, p2p_loans: List[Dict[str, Any]]) -> float:
        """Calculate P2P loan repayment score"""
        if not p2p_loans:
            return 0.5
        
        repaid_on_time = sum(1 for loan in p2p_loans if loan.get('repaid_on_time', False))
        return repaid_on_time / len(p2p_loans)
    
    def _calculate_bnpl_score(self, bnpl_data: List[Dict[str, Any]]) -> float:
        """Calculate Buy Now Pay Later score"""
        if not bnpl_data:
            return 0.5
        
        repaid_on_time = sum(1 for transaction in bnpl_data if transaction.get('repaid_on_time', False))
        return repaid_on_time / len(bnpl_data)
    
    def _calculate_wallet_score(self, wallet_data: List[Dict[str, Any]]) -> float:
        """Calculate digital wallet usage score"""
        if not wallet_data:
            return 0.5
        
        # Regular usage is positive
        usage_frequency = len(wallet_data) / 30  # Daily average
        return min(usage_frequency / 5, 1.0)  # 5 transactions per day is optimal
    
    def extract_all_features(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract all alternative data features"""
        all_features = {}
        
        # Extract features from each data source
        feature_extractors = {
            'digital_footprint': self.extract_digital_footprint,
            'behavioral_patterns': self.extract_behavioral_patterns,
            'psychometric': self.extract_psychometric_features,
            'utility_payments': self.extract_utility_payment_features,
            'social_sentiment': self.extract_social_sentiment_features,
            'economic_context': self.extract_economic_context_features,
            'alternative_credit': self.extract_alternative_credit_features
        }
        
        for source, extractor in feature_extractors.items():
            try:
                features = extractor(user_data)
                all_features.update(features)
            except Exception as e:
                logger.error(f"Error extracting {source} features: {e}")
                # Add default values
                for feature in self.data_sources[source]['features']:
                    all_features[feature] = 0.5
        
        return all_features
    
    def calculate_alternative_score(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive alternative data score"""
        # Extract all features
        features = self.extract_all_features(user_data)
        
        # Calculate individual source scores
        source_scores = {}
        total_weighted_score = 0.0
        total_weight = 0.0
        
        for source, config in self.data_sources.items():
            source_features = config['features']
            weight = config['weight']
            
            # Calculate source score (average of its features)
            feature_values = [features.get(feat, 0.5) for feat in source_features]
            source_score = np.mean(feature_values)
            
            source_scores[source] = {
                'score': source_score,
                'weight': weight,
                'weighted_score': source_score * weight,
                'features': dict(zip(source_features, feature_values))
            }
            
            total_weighted_score += source_score * weight
            total_weight += weight
        
        # Normalize total score
        final_score = total_weighted_score / total_weight if total_weight > 0 else 0.5
        
        # Risk classification
        if final_score > 0.7:
            risk_level = "VERY LOW"
            recommendation = "EXCELLENT"
        elif final_score > 0.6:
            risk_level = "LOW"
            recommendation = "GOOD"
        elif final_score > 0.4:
            risk_level = "MEDIUM"
            recommendation = "MODERATE"
        elif final_score > 0.2:
            risk_level = "HIGH"
            recommendation = "CAUTION"
        else:
            risk_level = "VERY HIGH"
            recommendation = "HIGH RISK"
        
        return {
            'alternative_score': final_score,
            'risk_level': risk_level,
            'recommendation': recommendation,
            'source_scores': source_scores,
            'features': features,
            'calculated_at': datetime.now().isoformat(),
            'data_completeness': self._calculate_data_completeness(user_data)
        }
    
    def _calculate_data_completeness(self, user_data: Dict[str, Any]) -> float:
        """Calculate how complete the alternative data is"""
        required_sources = list(self.data_sources.keys())
        available_sources = 0
        
        for source in required_sources:
            if source in user_data and user_data[source]:
                available_sources += 1
        
        return available_sources / len(required_sources)
    
    def generate_insights(self, score_result: Dict[str, Any]) -> List[str]:
        """Generate insights from alternative data scoring"""
        insights = []
        
        score = score_result['alternative_score']
        source_scores = score_result['source_scores']
        
        # Overall insights
        if score > 0.7:
            insights.append("🌟 Excellent alternative data profile - strong digital footprint and payment history")
        elif score > 0.5:
            insights.append("✅ Good alternative data profile with consistent payment patterns")
        elif score > 0.3:
            insights.append("⚠️ Moderate alternative data profile - some inconsistencies detected")
        else:
            insights.append("🚨 Limited alternative data - high risk based on available information")
        
        # Source-specific insights
        for source, data in source_scores.items():
            source_score = data['score']
            
            if source_score > 0.7:
                insights.append(f"✅ Strong {source.replace('_', ' ').title()} performance")
            elif source_score < 0.3:
                insights.append(f"⚠️ Concerning {source.replace('_', ' ').title()} patterns")
        
        # Data completeness insight
        completeness = score_result['data_completeness']
        if completeness < 0.5:
            insights.append("📊 Limited alternative data available - consider collecting more data points")
        
        return insights
    
    def save_models(self, path: str = "models/alternative_scorer"):
        """Save trained models"""
        import os
        os.makedirs(path, exist_ok=True)
        
        # Save models
        for source, models in self.models.items():
            joblib.dump(models['primary'], f"{path}/{source}_primary.pkl")
            joblib.dump(models['ensemble'], f"{path}/{source}_ensemble.pkl")
        
        # Save scalers and encoders
        joblib.dump(self.scalers, f"{path}/scalers.pkl")
        joblib.dump(self.encoders, f"{path}/encoders.pkl")
        
        # Save configuration
        config = {
            'data_sources': self.data_sources,
            'feature_weights': self.feature_weights
        }
        
        with open(f"{path}/config.json", 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Models saved to {path}")
    
    def load_models(self, path: str = "models/alternative_scorer"):
        """Load trained models"""
        try:
            # Load models
            for source in self.data_sources:
                self.models[source]['primary'] = joblib.load(f"{path}/{source}_primary.pkl")
                self.models[source]['ensemble'] = joblib.load(f"{path}/{source}_ensemble.pkl")
            
            # Load scalers and encoders
            self.scalers = joblib.load(f"{path}/scalers.pkl")
            self.encoders = joblib.load(f"{path}/encoders.pkl")
            
            # Load configuration
            with open(f"{path}/config.json", 'r') as f:
                config = json.load(f)
                self.data_sources = config['data_sources']
                self.feature_weights = config['feature_weights']
            
            logger.info(f"Models loaded from {path}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            return False

# Initialize the alternative data scorer
alternative_scorer = AlternativeDataScorer()

def score_user_alternative_data(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """Public function to score user using alternative data"""
    return alternative_scorer.calculate_alternative_score(user_data)

def generate_sample_user_data() -> Dict[str, Any]:
    """Generate sample user data for testing"""
    return {
        'social_media': {
            'posts_per_month': 15,
            'engagement_rate': 0.65,
            'account_age_months': 24
        },
        'app_usage': {
            'financial_apps': 5,
            'total_apps': 25,
            'daily_usage_hours': 4
        },
        'device_type': 'android',
        'online_purchases': {
            'purchases_per_month': 8,
            'avg_purchase_amount': 3500,
            'return_rate': 0.1
        },
        'subscriptions': ['netflix', 'prime', 'spotify'],
        'transactions': [
            {'category': 'essential', 'amount': 5000},
            {'category': 'entertainment', 'amount': 1500},
            {'category': 'utilities', 'amount': 2000}
        ],
        'savings': {
            'monthly_income': 50000,
            'monthly_savings': 8000,
            'savings_consistency': 0.8
        },
        'bills': [
            {'paid_on_time': True},
            {'paid_on_time': True},
            {'paid_on_time': False}
        ],
        'cash_withdrawals': [
            {'amount': 2000},
            {'amount': 1500}
        ],
        'utilities': {
            'electricity': [{'paid_on_time': True}, {'paid_on_time': True}],
            'phone': [{'paid_on_time': True}],
            'internet': [{'paid_on_time': True}, {'paid_on_time': True}]
        },
        'social_reputation': {
            'community_score': 0.7,
            'professional_connections': 150,
            'review_score': 0.8,
            'influence_score': 0.6
        },
        'economic_context': {
            'local_index': 0.6,
            'industry_growth': 0.7,
            'employment_stability': 0.8,
            'regional_development': 0.5
        },
        'alternative_credit': {
            'micro_loans': [{'repaid_on_time': True}, {'repaid_on_time': True}],
            'p2p_loans': [{'repaid_on_time': True}],
            'bnpl': [{'repaid_on_time': True}, {'repaid_on_time': False}],
            'digital_wallets': [{'amount': 500}, {'amount': 300}]
        },
        'psychometric': {
            'risk_tolerance': 0.4,
            'financial_discipline': 0.7,
            'impulse_buying': 0.3,
            'planning_horizon': 0.8,
            'stress_resilience': 0.6
        }
    }
