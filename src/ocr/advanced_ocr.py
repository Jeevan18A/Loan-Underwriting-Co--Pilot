#!/usr/bin/env python3
"""
Advanced OCR document processing with forgery detection
"""

import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import pandas as pd
import re
import json
from typing import Dict, List, Tuple, Any
import logging
from datetime import datetime
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvancedOCRProcessor:
    """Advanced OCR with forgery detection and multi-language support"""
    
    def __init__(self):
        # Language configurations
        self.languages = {
            'english': 'eng',
            'hindi': 'hin',
            'tamil': 'tam',
            'bengali': 'ben'
        }
        
        # Document type patterns
        self.document_patterns = {
            'bank_statement': {
                'keywords': ['bank', 'statement', 'account', 'balance', 'transaction', 'deposit', 'withdrawal'],
                'patterns': [r'\d{2}-\d{2}-\d{4}', r'Rs?\s*\d+', r'INR\s*\d+', r'Balance.*?\d+']
            },
            'gst_return': {
                'keywords': ['GST', 'return', 'turnover', 'tax', 'invoice', 'supply'],
                'patterns': [r'GSTIN\s*\d{2}[A-Z]{5}\d{4}[A-Z]\d[Z][A-Z\d]', r'Turnover.*?\d+', r'Tax.*?\d+']
            },
            'itr_filing': {
                'keywords': ['ITR', 'income', 'tax', 'return', 'assessment', 'financial year'],
                'patterns': [r'PAN\s*[A-Z]{5}\d{4}[A-Z]', r'Income.*?\d+', r'Tax.*?\d+']
            },
            'ca_financials': {
                'keywords': ['balance sheet', 'profit', 'loss', 'assets', 'liabilities', 'certified'],
                'patterns': [r'Assets.*?\d+', r'Liabilities.*?\d+', r'Profit.*?\d+', r'Loss.*?\d+']
            }
        }
        
        # Forgery detection parameters
        self.forgery_thresholds = {
            'noise_level': 0.1,
            'edge_density': 0.3,
            'text_consistency': 0.8,
            'metadata_consistency': 0.9
        }
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """Preprocess image for better OCR accuracy"""
        try:
            # Load image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not load image: {image_path}")
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Noise reduction
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # Contrast enhancement
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(denoised)
            
            # Thresholding
            _, thresh = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Morphological operations
            kernel = np.ones((2,2), np.uint8)
            processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            
            return processed
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            return None
    
    def detect_document_type(self, text: str) -> str:
        """Detect document type based on content"""
        text_lower = text.lower()
        scores = {}
        
        for doc_type, config in self.document_patterns.items():
            score = 0
            
            # Check keywords
            for keyword in config['keywords']:
                if keyword in text_lower:
                    score += 1
            
            # Check patterns
            for pattern in config['patterns']:
                if re.search(pattern, text, re.IGNORECASE):
                    score += 2
            
            scores[doc_type] = score
        
        # Return document type with highest score
        if scores:
            return max(scores, key=scores.get)
        return 'unknown'
    
    def extract_financial_data(self, text: str, doc_type: str) -> Dict[str, Any]:
        """Extract financial data based on document type"""
        extracted_data = {
            'document_type': doc_type,
            'extracted_at': datetime.now().isoformat(),
            'financial_metrics': {},
            'entities': {},
            'raw_text': text
        }
        
        try:
            if doc_type == 'bank_statement':
                extracted_data.update(self._extract_bank_statement_data(text))
            elif doc_type == 'gst_return':
                extracted_data.update(self._extract_gst_return_data(text))
            elif doc_type == 'itr_filing':
                extracted_data.update(self._extract_itr_filing_data(text))
            elif doc_type == 'ca_financials':
                extracted_data.update(self._extract_ca_financials_data(text))
            
            # Common extractions
            extracted_data['entities'] = self._extract_common_entities(text)
            
        except Exception as e:
            logger.error(f"Error extracting financial data: {e}")
            extracted_data['error'] = str(e)
        
        return extracted_data
    
    def _extract_bank_statement_data(self, text: str) -> Dict[str, Any]:
        """Extract bank statement specific data"""
        data = {}
        
        # Extract account number
        account_match = re.search(r'Account\s*(?:No|Number)?[:\s]*(\d+)', text, re.IGNORECASE)
        if account_match:
            data['account_number'] = account_match.group(1)
        
        # Extract balance
        balance_patterns = [
            r'Balance\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Available\s*Balance\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Total\s*Balance\s*[:\s]*Rs?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in balance_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['balance'] = float(match.group(1).replace(',', ''))
                break
        
        # Extract transactions
        transaction_pattern = r'(\d{2}-\d{2}-\d{4}).*?Rs?\s*([\d,]+\.?\d*)'
        transactions = re.findall(transaction_pattern, text)
        
        if transactions:
            data['transactions'] = [
                {
                    'date': trans[0],
                    'amount': float(trans[1].replace(',', ''))
                } for trans in transactions[:10]  # Limit to 10 transactions
            ]
            data['total_transactions'] = len(transactions)
        
        return data
    
    def _extract_gst_return_data(self, text: str) -> Dict[str, Any]:
        """Extract GST return specific data"""
        data = {}
        
        # Extract GSTIN
        gstin_match = re.search(r'GSTIN\s*[:\s]*(\d{2}[A-Z]{5}\d{4}[A-Z]\d[Z][A-Z\d])', text)
        if gstin_match:
            data['gstin'] = gstin_match.group(1)
        
        # Extract turnover
        turnover_patterns = [
            r'Total\s*Turnover\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Turnover\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Business\s*Turnover\s*[:\s]*Rs?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in turnover_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['turnover'] = float(match.group(1).replace(',', ''))
                break
        
        # Extract tax liability
        tax_patterns = [
            r'Tax\s*Liability\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Total\s*Tax\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'GST\s*Payable\s*[:\s]*Rs?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in tax_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['tax_liability'] = float(match.group(1).replace(',', ''))
                break
        
        return data
    
    def _extract_itr_filing_data(self, text: str) -> Dict[str, Any]:
        """Extract ITR filing specific data"""
        data = {}
        
        # Extract PAN
        pan_match = re.search(r'PAN\s*[:\s]*([A-Z]{5}\d{4}[A-Z])', text)
        if pan_match:
            data['pan'] = pan_match.group(1)
        
        # Extract income
        income_patterns = [
            r'Total\s*Income\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Gross\s*Income\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Net\s*Income\s*[:\s]*Rs?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in income_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['income'] = float(match.group(1).replace(',', ''))
                break
        
        # Extract tax paid
        tax_patterns = [
            r'Tax\s*Paid\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Total\s*Tax\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Income\s*Tax\s*[:\s]*Rs?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in tax_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['tax_paid'] = float(match.group(1).replace(',', ''))
                break
        
        return data
    
    def _extract_ca_financials_data(self, text: str) -> Dict[str, Any]:
        """Extract CA financials specific data"""
        data = {}
        
        # Extract assets
        asset_patterns = [
            r'Total\s*Assets\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Assets\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Current\s*Assets\s*[:\s]*Rs?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in asset_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['total_assets'] = float(match.group(1).replace(',', ''))
                break
        
        # Extract liabilities
        liability_patterns = [
            r'Total\s*Liabilities\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Liabilities\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Current\s*Liabilities\s*[:\s]*Rs?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in liability_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['total_liabilities'] = float(match.group(1).replace(',', ''))
                break
        
        # Extract profit/loss
        profit_patterns = [
            r'Net\s*Profit\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Profit\s*[:\s]*Rs?\s*([\d,]+\.?\d*)',
            r'Net\s*Loss\s*[:\s]*Rs?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in profit_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['profit_loss'] = float(match.group(1).replace(',', ''))
                break
        
        return data
    
    def _extract_common_entities(self, text: str) -> Dict[str, Any]:
        """Extract common entities across document types"""
        entities = {}
        
        # Extract dates
        date_patterns = [
            r'\d{2}-\d{2}-\d{4}',
            r'\d{2}/\d{2}/\d{4}',
            r'\d{4}-\d{2}-\d{2}'
        ]
        
        dates = []
        for pattern in date_patterns:
            dates.extend(re.findall(pattern, text))
        
        if dates:
            entities['dates'] = dates[:5]  # Limit to 5 dates
        
        # Extract monetary amounts
        amount_patterns = [
            r'Rs?\s*([\d,]+\.?\d*)',
            r'INR\s*([\d,]+\.?\d*)',
            r'₹\s*([\d,]+\.?\d*)'
        ]
        
        amounts = []
        for pattern in amount_patterns:
            amounts.extend(re.findall(pattern, text))
        
        if amounts:
            entities['amounts'] = [float(amount.replace(',', '')) for amount in amounts[:10]]
        
        # Extract names (simple pattern)
        name_pattern = r'[A-Z][a-z]+\s+[A-Z][a-z]+'
        names = re.findall(name_pattern, text)
        if names:
            entities['names'] = list(set(names))[:5]  # Remove duplicates and limit to 5
        
        return entities
    
    def detect_forgery(self, image_path: str, text: str) -> Dict[str, Any]:
        """Detect potential forgery in documents"""
        forgery_indicators = {
            'is_suspicious': False,
            'confidence_score': 0.0,
            'indicators': []
        }
        
        try:
            img = cv2.imread(image_path)
            if img is None:
                return forgery_indicators
            
            # 1. Noise level analysis
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            noise_level = np.std(gray)
            
            if noise_level > 50:  # High noise threshold
                forgery_indicators['indicators'].append('High noise level detected')
                forgery_indicators['confidence_score'] += 0.2
            
            # 2. Edge density analysis
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges > 0) / edges.size
            
            if edge_density < 0.05:  # Very low edge density
                forgery_indicators['indicators'].append('Unusual edge density')
                forgery_indicators['confidence_score'] += 0.3
            
            # 3. Text consistency check
            text_consistency = self._check_text_consistency(text)
            if text_consistency < 0.7:
                forgery_indicators['indicators'].append('Inconsistent text patterns')
                forgery_indicators['confidence_score'] += 0.4
            
            # 4. Metadata consistency
            metadata_consistency = self._check_metadata_consistency(image_path)
            if metadata_consistency < 0.8:
                forgery_indicators['indicators'].append('Metadata inconsistencies')
                forgery_indicators['confidence_score'] += 0.1
            
            # Determine if suspicious
            forgery_indicators['is_suspicious'] = forgery_indicators['confidence_score'] > 0.5
            
        except Exception as e:
            logger.error(f"Error in forgery detection: {e}")
            forgery_indicators['error'] = str(e)
        
        return forgery_indicators
    
    def _check_text_consistency(self, text: str) -> float:
        """Check text consistency for forgery detection"""
        if not text:
            return 0.0
        
        # Check for consistent font patterns (simplified)
        words = text.split()
        if len(words) < 10:
            return 0.5
        
        # Check word length distribution
        word_lengths = [len(word) for word in words]
        avg_length = np.mean(word_lengths)
        std_length = np.std(word_lengths)
        
        # Consistency score based on word length distribution
        consistency = 1.0 - (std_length / avg_length) if avg_length > 0 else 0.0
        return max(0.0, min(1.0, consistency))
    
    def _check_metadata_consistency(self, image_path: str) -> float:
        """Check metadata consistency for forgery detection"""
        try:
            # Simple hash-based consistency check
            with open(image_path, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
            
            # In a real implementation, this would check against known good hashes
            # For now, return a high score (indicating consistency)
            return 0.9
            
        except Exception as e:
            logger.error(f"Error checking metadata consistency: {e}")
            return 0.5
    
    def process_document(self, image_path: str, language: str = 'english') -> Dict[str, Any]:
        """Main method to process document with OCR and forgery detection"""
        result = {
            'success': False,
            'document_id': f"DOC_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'processed_at': datetime.now().isoformat(),
            'language': language,
            'ocr_data': {},
            'forgery_detection': {},
            'error': None
        }
        
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image_path)
            if processed_image is None:
                raise ValueError("Failed to preprocess image")
            
            # Perform OCR
            lang_code = self.languages.get(language, 'eng')
            text = pytesseract.image_to_string(processed_image, lang=lang_code)
            
            if not text.strip():
                raise ValueError("No text extracted from image")
            
            # Detect document type
            doc_type = self.detect_document_type(text)
            
            # Extract financial data
            ocr_data = self.extract_financial_data(text, doc_type)
            ocr_data['language'] = language
            ocr_data['confidence'] = self._calculate_ocr_confidence(text)
            
            # Detect forgery
            forgery_detection = self.detect_forgery(image_path, text)
            
            # Compile results
            result.update({
                'success': True,
                'ocr_data': ocr_data,
                'forgery_detection': forgery_detection
            })
            
        except Exception as e:
            logger.error(f"Error processing document: {e}")
            result['error'] = str(e)
        
        return result
    
    def _calculate_ocr_confidence(self, text: str) -> float:
        """Calculate OCR confidence score"""
        if not text:
            return 0.0
        
        # Simple confidence calculation based on text quality
        words = text.split()
        if len(words) == 0:
            return 0.0
        
        # Check for meaningful words (contains letters and numbers)
        meaningful_words = sum(1 for word in words if any(c.isalpha() for c in word))
        confidence = meaningful_words / len(words)
        
        return min(1.0, confidence)

# Initialize processor
ocr_processor = AdvancedOCRProcessor()

def process_document_file(image_path: str, language: str = 'english') -> Dict[str, Any]:
    """Public function to process document"""
    return ocr_processor.process_document(image_path, language)
