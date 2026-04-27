import os
import json
import re
from typing import Dict, Any, List, Optional
from pathlib import Path
import pandas as pd

class DocumentProcessor:
    """Document intelligence for loan underwriting"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.jpg', '.jpeg', '.png', '.tiff', '.xlsx', '.csv']
        
    def process_document(self, file_path: str, document_type: str) -> Dict[str, Any]:
        """
        Process uploaded document and extract relevant financial information
        
        Args:
            file_path: Path to the uploaded document
            document_type: Type of document (bank_statement, gst_return, itr_filing, ca_financials)
        
        Returns:
            Dictionary with extracted data and metadata
        """
        file_extension = Path(file_path).suffix.lower()
        
        if file_extension not in self.supported_formats:
            return {
                "status": "error",
                "message": f"Unsupported file format: {file_extension}"
            }
        
        try:
            if document_type == "bank_statement":
                return self._process_bank_statement(file_path)
            elif document_type == "gst_return":
                return self._process_gst_return(file_path)
            elif document_type == "itr_filing":
                return self._process_itr_filing(file_path)
            elif document_type == "ca_financials":
                return self._process_ca_financials(file_path)
            else:
                return {
                    "status": "error",
                    "message": f"Unknown document type: {document_type}"
                }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error processing document: {str(e)}"
            }
    
    def _process_bank_statement(self, file_path: str) -> Dict[str, Any]:
        """Extract information from bank statements"""
        # This is a simplified implementation
        # In production, you would use OCR for PDFs/images and proper parsing for Excel files
        
        extracted_data = {
            "document_type": "bank_statement",
            "account_balance": 0,
            "average_monthly_balance": 0,
            "monthly_deposits": 0,
            "monthly_withdrawals": 0,
            "overdraft_facility": 0,
            "nsf_incidents": 0,
            "regular_deposit_pattern": False,
            "account_age_months": 0,
            "status": "processed"
        }
        
        # Simulate extraction based on file type
        if file_path.endswith('.xlsx') or file_path.endswith('.csv'):
            try:
                df = pd.read_excel(file_path) if file_path.endswith('.xlsx') else pd.read_csv(file_path)
                
                # Extract basic financial metrics
                if 'Balance' in df.columns:
                    extracted_data["account_balance"] = df['Balance'].iloc[-1] if len(df) > 0 else 0
                    extracted_data["average_monthly_balance"] = df['Balance'].mean()
                
                if 'Debit' in df.columns and 'Credit' in df.columns:
                    extracted_data["monthly_deposits"] = df['Credit'].sum()
                    extracted_data["monthly_withdrawals"] = abs(df['Debit'].sum())
                
                # Simple pattern detection
                if len(df) > 10:
                    extracted_data["regular_deposit_pattern"] = True
                    extracted_data["account_age_months"] = len(df) // 30  # Rough estimate
                
            except Exception as e:
                extracted_data["status"] = "partial"
                extracted_data["error"] = str(e)
        
        return extracted_data
    
    def _process_gst_return(self, file_path: str) -> Dict[str, Any]:
        """Extract information from GST returns"""
        extracted_data = {
            "document_type": "gst_return",
            "turnover": 0,
            "tax_liability": 0,
            "tax_paid": 0,
            "filing_frequency": "",
            "compliance_score": 0,
            "late_filing_penalties": 0,
            "status": "processed"
        }
        
        # Simulate GST return processing
        if file_path.endswith('.xlsx') or file_path.endswith('.csv'):
            try:
                df = pd.read_excel(file_path) if file_path.endswith('.xlsx') else pd.read_csv(file_path)
                
                # Extract GST-related information
                if 'Turnover' in df.columns:
                    extracted_data["turnover"] = df['Turnover'].sum()
                
                if 'Tax Liability' in df.columns:
                    extracted_data["tax_liability"] = df['Tax Liability'].sum()
                
                if 'Tax Paid' in df.columns:
                    extracted_data["tax_paid"] = df['Tax Paid'].sum()
                
                # Calculate compliance score
                if extracted_data["tax_paid"] > 0:
                    extracted_data["compliance_score"] = min(100, (extracted_data["tax_paid"] / max(1, extracted_data["tax_liability"])) * 100)
                
            except Exception as e:
                extracted_data["status"] = "partial"
                extracted_data["error"] = str(e)
        
        return extracted_data
    
    def _process_itr_filing(self, file_path: str) -> Dict[str, Any]:
        """Extract information from ITR filings"""
        extracted_data = {
            "document_type": "itr_filing",
            "assessment_year": "",
            "total_income": 0,
            "business_income": 0,
            "other_income": 0,
            "tax_paid": 0,
            "refund": 0,
            "filing_date": "",
            "verification_status": "verified",
            "status": "processed"
        }
        
        # Simulate ITR processing
        if file_path.endswith('.xlsx') or file_path.endswith('.csv'):
            try:
                df = pd.read_excel(file_path) if file_path.endswith('.xlsx') else pd.read_csv(file_path)
                
                # Extract income-related information
                if 'Total Income' in df.columns:
                    extracted_data["total_income"] = df['Total Income'].sum()
                
                if 'Business Income' in df.columns:
                    extracted_data["business_income"] = df['Business Income'].sum()
                
                if 'Tax Paid' in df.columns:
                    extracted_data["tax_paid"] = df['Tax Paid'].sum()
                
                # Determine assessment year (simplified)
                extracted_data["assessment_year"] = "2023-24"
                
            except Exception as e:
                extracted_data["status"] = "partial"
                extracted_data["error"] = str(e)
        
        return extracted_data
    
    def _process_ca_financials(self, file_path: str) -> Dict[str, Any]:
        """Extract information from CA-certified financials"""
        extracted_data = {
            "document_type": "ca_financials",
            "total_assets": 0,
            "total_liabilities": 0,
            "net_worth": 0,
            "revenue": 0,
            "profit_before_tax": 0,
            "profit_after_tax": 0,
            "current_ratio": 0,
            "debt_equity_ratio": 0,
            "ca_certified": True,
            "certification_date": "",
            "status": "processed"
        }
        
        # Simulate CA financials processing
        if file_path.endswith('.xlsx') or file_path.endswith('.csv'):
            try:
                df = pd.read_excel(file_path) if file_path.endswith('.xlsx') else pd.read_csv(file_path)
                
                # Extract financial ratios and metrics
                if 'Total Assets' in df.columns:
                    extracted_data["total_assets"] = df['Total Assets'].iloc[0] if len(df) > 0 else 0
                
                if 'Total Liabilities' in df.columns:
                    extracted_data["total_liabilities"] = df['Total Liabilities'].iloc[0] if len(df) > 0 else 0
                
                if 'Revenue' in df.columns:
                    extracted_data["revenue"] = df['Revenue'].iloc[0] if len(df) > 0 else 0
                
                if 'Profit Before Tax' in df.columns:
                    extracted_data["profit_before_tax"] = df['Profit Before Tax'].iloc[0] if len(df) > 0 else 0
                
                # Calculate derived metrics
                extracted_data["net_worth"] = extracted_data["total_assets"] - extracted_data["total_liabilities"]
                
                if extracted_data["total_liabilities"] > 0:
                    extracted_data["debt_equity_ratio"] = extracted_data["total_liabilities"] / max(1, extracted_data["net_worth"])
                
                if extracted_data["total_liabilities"] > 0:
                    current_assets = extracted_data["total_assets"] * 0.6  # Estimate
                    current_liabilities = extracted_data["total_liabilities"] * 0.7  # Estimate
                    extracted_data["current_ratio"] = current_assets / max(1, current_liabilities)
                
            except Exception as e:
                extracted_data["status"] = "partial"
                extracted_data["error"] = str(e)
        
        return extracted_data
    
    def detect_inconsistencies(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect inconsistencies across multiple documents
        
        Args:
            documents: List of processed document data
        
        Returns:
            List of detected inconsistencies
        """
        inconsistencies = []
        
        # Extract key metrics from documents
        bank_stmt = next((doc for doc in documents if doc.get("document_type") == "bank_statement"), {})
        gst_ret = next((doc for doc in documents if doc.get("document_type") == "gst_return"), {})
        itr_filing = next((doc for doc in documents if doc.get("document_type") == "itr_filing"), {})
        ca_fin = next((doc for doc in documents if doc.get("document_type") == "ca_financials"), {})
        
        # Check income consistency
        if (bank_stmt.get("monthly_deposits", 0) > 0 and 
            itr_filing.get("total_income", 0) > 0):
            
            annual_bank_deposits = bank_stmt["monthly_deposits"] * 12
            itr_income = itr_filing["total_income"]
            
            if abs(annual_bank_deposits - itr_income) / max(1, itr_income) > 0.3:
                inconsistencies.append({
                    "type": "income_mismatch",
                    "severity": "high",
                    "description": f"Significant difference between bank deposits (₹{annual_bank_deposits:,.2f}) and declared income (₹{itr_income:,.2f})",
                    "documents_involved": ["bank_statement", "itr_filing"]
                })
        
        # Check turnover consistency
        if (gst_ret.get("turnover", 0) > 0 and 
            ca_fin.get("revenue", 0) > 0):
            
            gst_turnover = gst_ret["turnover"]
            ca_revenue = ca_fin["revenue"]
            
            if abs(gst_turnover - ca_revenue) / max(1, ca_revenue) > 0.2:
                inconsistencies.append({
                    "type": "turnover_mismatch",
                    "severity": "medium",
                    "description": f"GST turnover (₹{gst_turnover:,.2f}) differs from CA-certified revenue (₹{ca_revenue:,.2f})",
                    "documents_involved": ["gst_return", "ca_financials"]
                })
        
        # Check tax compliance
        if (gst_ret.get("compliance_score", 0) < 80 and 
            itr_filing.get("tax_paid", 0) > 0):
            inconsistencies.append({
                "type": "tax_compliance_issue",
                "severity": "medium",
                "description": f"Low GST compliance score ({gst_ret['compliance_score']:.1f}%) despite ITR filing",
                "documents_involved": ["gst_return", "itr_filing"]
            })
        
        # Check financial health indicators
        if ca_fin.get("debt_equity_ratio", 0) > 3:
            inconsistencies.append({
                "type": "high_leverage",
                "severity": "high",
                "description": f"High debt-equity ratio ({ca_fin['debt_equity_ratio']:.2f}) indicates financial stress",
                "documents_involved": ["ca_financials"]
            })
        
        if ca_fin.get("current_ratio", 0) < 1:
            inconsistencies.append({
                "type": "liquidity_issue",
                "severity": "medium",
                "description": f"Low current ratio ({ca_fin['current_ratio']:.2f}) indicates potential liquidity problems",
                "documents_involved": ["ca_financials"]
            })
        
        return inconsistencies
    
    def generate_document_summary(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate a comprehensive summary of all processed documents
        
        Args:
            documents: List of processed document data
        
        Returns:
            Summary document with key insights
        """
        summary = {
            "total_documents": len(documents),
            "document_types": [doc.get("document_type") for doc in documents],
            "processing_status": "completed",
            "key_metrics": {},
            "inconsistencies": [],
            "risk_flags": [],
            "recommendations": []
        }
        
        # Aggregate key metrics
        total_income = 0
        total_tax_paid = 0
        compliance_scores = []
        
        for doc in documents:
            if doc.get("document_type") == "itr_filing":
                total_income = doc.get("total_income", 0)
                total_tax_paid = doc.get("tax_paid", 0)
            
            if doc.get("document_type") == "gst_return":
                compliance_scores.append(doc.get("compliance_score", 0))
            
            if doc.get("document_type") == "ca_financials":
                summary["key_metrics"]["net_worth"] = doc.get("net_worth", 0)
                summary["key_metrics"]["debt_equity_ratio"] = doc.get("debt_equity_ratio", 0)
        
        summary["key_metrics"]["total_income"] = total_income
        summary["key_metrics"]["total_tax_paid"] = total_tax_paid
        
        if compliance_scores:
            summary["key_metrics"]["avg_compliance_score"] = sum(compliance_scores) / len(compliance_scores)
        
        # Detect inconsistencies
        summary["inconsistencies"] = self.detect_inconsistencies(documents)
        
        # Generate risk flags
        high_severity_issues = [inc for inc in summary["inconsistencies"] if inc.get("severity") == "high"]
        if high_severity_issues:
            summary["risk_flags"].append("High-severity inconsistencies detected")
        
        if summary["key_metrics"].get("avg_compliance_score", 100) < 70:
            summary["risk_flags"].append("Low tax compliance score")
        
        # Generate recommendations
        if high_severity_issues:
            summary["recommendations"].append("Require additional documentation for verification")
        
        if summary["key_metrics"].get("debt_equity_ratio", 0) > 2:
            summary["recommendations"].append("Consider reducing loan amount due to high leverage")
        
        return summary
