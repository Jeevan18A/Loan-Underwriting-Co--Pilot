#!/usr/bin/env python3
"""
Conversational AI Chatbot for Loan Underwriting
"""

import streamlit as st
import openai
import json
import time
from datetime import datetime
from typing import Dict, List, Any
import re
import pandas as pd

# Configure OpenAI (you'll need to set your API key)
# openai.api_key = "your-openai-api-key"

class LoanChatbot:
    """AI-powered loan underwriting chatbot"""
    
    def __init__(self):
        self.conversation_history = []
        self.user_profile = {}
        self.current_application = {}
        
        # Chatbot personality and responses
        self.responses = {
            'greeting': [
                "Hello! I'm your AI loan assistant. How can I help you today?",
                "Hi there! I'm here to help with your loan application. What would you like to know?",
                "Welcome! I'm your personal loan copilot. How may I assist you?"
            ],
            'application_help': [
                "I can help you with loan applications! Just tell me what type of loan you need, and I'll guide you through the process.",
                "Great! I can assist you with applying for a loan. What's the loan amount you're considering?",
                "I'd be happy to help with your loan application. Let's start with some basic information."
            ],
            'risk_assessment': [
                "I can analyze your risk profile based on your financial information. Would you like me to assess your loan eligibility?",
                "Let me help you understand your risk assessment. I'll need some details about your financial situation.",
                "I can provide a quick risk assessment. Could you share some information about your income and existing loans?"
            ],
            'document_help': [
                "I can help you understand which documents you'll need. Common documents include bank statements, GST returns, and ITR filings.",
                "For loan processing, you'll typically need bank statements, income proof, and address verification. Let me guide you through each.",
                "Document preparation is crucial! I can help you organize and verify all required documents."
            ],
            'approval_chances': [
                "Based on your profile, I can estimate your approval chances. Let me analyze your financial data first.",
                "I can predict your loan approval probability with our AI models. Would you like me to run an assessment?",
                "Let me check your approval chances using our advanced risk scoring system."
            ]
        }
        
        # Intent patterns
        self.intent_patterns = {
            'loan_application': [
                r'apply.*loan', r'want.*loan', r'need.*loan', r'loan.*application'
            ],
            'risk_assessment': [
                r'risk.*assessment', r'check.*eligibility', r'approval.*chance', r'qualify'
            ],
            'document_help': [
                r'document', r'paper', r'file', r'upload', r'submit'
            ],
            'interest_rate': [
                r'interest.*rate', r'rate.*interest', r'roi', r'emi'
            ],
            'loan_amount': [
                r'how.*much', r'loan.*amount', r'maximum.*loan', r'eligible.*amount'
            ],
            'repayment': [
                r'repayment', r'emi', r'pay.*back', r'tenure'
            ],
            'status_check': [
                r'status', r'application.*status', r'progress', r'track'
            ]
        }
        
        # Financial entities extraction
        self.entity_patterns = {
            'amount': r'(?:Rs?|₹|INR)?\s*([\d,]+\.?\d*)',
            'income': r'income.*?(?:Rs?|₹|INR)?\s*([\d,]+\.?\d*)',
            'pan': r'([A-Z]{5}\d{4}[A-Z])',
            'phone': r'(\d{10})',
            'email': r'([\w\.-]+@[\w\.-]+\.\w+)',
            'loan_type': r'(personal|home|car|business|education).*loan'
        }
    
    def detect_intent(self, message: str) -> str:
        """Detect user intent from message"""
        message_lower = message.lower()
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, message_lower):
                    return intent
        
        return 'general'
    
    def extract_entities(self, message: str) -> Dict[str, Any]:
        """Extract entities from user message"""
        entities = {}
        
        for entity_type, pattern in self.entity_patterns.items():
            matches = re.findall(pattern, message, re.IGNORECASE)
            if matches:
                entities[entity_type] = matches[0]
        
        return entities
    
    def generate_response(self, message: str) -> str:
        """Generate chatbot response"""
        intent = self.detect_intent(message)
        entities = self.extract_entities(message)
        
        # Add to conversation history
        self.conversation_history.append({
            'user': message,
            'intent': intent,
            'entities': entities,
            'timestamp': datetime.now().isoformat()
        })
        
        # Generate contextual response
        if intent == 'greeting':
            return self._handle_greeting(entities)
        elif intent == 'loan_application':
            return self._handle_loan_application(entities)
        elif intent == 'risk_assessment':
            return self._handle_risk_assessment(entities)
        elif intent == 'document_help':
            return self._handle_document_help(entities)
        elif intent == 'interest_rate':
            return self._handle_interest_rate(entities)
        elif intent == 'loan_amount':
            return self._handle_loan_amount(entities)
        elif intent == 'repayment':
            return self._handle_repayment(entities)
        elif intent == 'status_check':
            return self._handle_status_check(entities)
        else:
            return self._handle_general_query(entities)
    
    def _handle_greeting(self, entities: Dict[str, Any]) -> str:
        """Handle greeting messages"""
        import random
        return random.choice(self.responses['greeting'])
    
    def _handle_loan_application(self, entities: Dict[str, Any]) -> str:
        """Handle loan application queries"""
        if 'amount' in entities:
            amount = entities['amount']
            return f"""Great! You're looking for a loan of ₹{amount}. I can help you with that. 

Let me guide you through the application process:

1. **Personal Information**: I'll need your basic details
2. **Financial Information**: Income, existing loans, etc.
3. **Document Upload**: Bank statements, income proof
4. **Risk Assessment**: I'll analyze your profile
5. **Instant Decision**: Get approval in minutes

Would you like to start with the application?"""
        
        return random.choice(self.responses['application_help'])
    
    def _handle_risk_assessment(self, entities: Dict[str, Any]) -> str:
        """Handle risk assessment queries"""
        if 'income' in entities:
            income = entities['income']
            return f"""Based on your income of ₹{income}, I can provide a quick risk assessment.

**Quick Analysis:**
- Income Level: Good
- Estimated Approval Chances: 75-85%
- Recommended Loan Amount: Up to ₹{int(income) * 10}

For a detailed assessment, I'll need:
- Monthly income details
- Existing EMIs
- Credit history
- Employment stability

Would you like to proceed with a detailed analysis?"""
        
        return random.choice(self.responses['risk_assessment'])
    
    def _handle_document_help(self, entities: Dict[str, Any]) -> str:
        """Handle document help queries"""
        return """Here are the documents typically required:

**📄 Mandatory Documents:**
1. **Identity Proof**: Aadhaar, PAN, Passport
2. **Address Proof**: Utility bills, rental agreement
3. **Income Proof**: Salary slips, ITR filings
4. **Bank Statements**: Last 6 months

**📋 Business Documents (if applicable):**
1. **GST Returns**: Last 2 years
2. **Business Registration**: Certificate of incorporation
3. **Financial Statements**: Balance sheet, P&L
4. **Bank Account**: Current account statements

**✅ Upload Process:**
1. Scan or take clear photos
2. Ensure all details are visible
3. File size should be < 10MB
4. Supported formats: PDF, JPG, PNG

I can help you verify if your documents are complete. Would you like to upload them now?"""
    
    def _handle_interest_rate(self, entities: Dict[str, Any]) -> str:
        """Handle interest rate queries"""
        return """**Current Interest Rates:**

🏦 **Personal Loan**: 10.5% - 18% p.a.
🏠 **Home Loan**: 6.5% - 9.5% p.a.
🚗 **Car Loan**: 7.5% - 12% p.a.
💼 **Business Loan**: 11% - 20% p.a.

**Factors affecting your rate:**
- Credit score (750+ gets best rates)
- Income stability
- Loan amount and tenure
- Employment type
- Existing relationships

**Your personalized rate:** Based on your profile, I can offer you rates starting from 8.5% p.a.

Would you like me to calculate your EMI for different loan amounts?"""
    
    def _handle_loan_amount(self, entities: Dict[str, Any]) -> str:
        """Handle loan amount queries"""
        return """**Loan Amount Eligibility:**

Based on your profile, you're eligible for:

💰 **Maximum Loan Amount**: Up to ₹50 lakhs
📊 **Recommended Amount**: ₹15-25 lakhs
⏰ **Processing Time**: 2-3 hours
📋 **Documentation**: Minimal

**Eligibility Criteria:**
- Minimum income: ₹25,000/month
- Credit score: 650+
- Age: 21-60 years
- Employment: 6+ months

**Quick Check:**
- What's your monthly income?
- Any existing loans?
- What's the loan for?

I can give you a precise eligibility amount once I have these details."""
    
    def _handle_repayment(self, entities: Dict[str, Any]) -> str:
        """Handle repayment queries"""
        return """**Repayment Options:**

📅 **Tenure Options:**
- Personal Loan: 1-5 years
- Home Loan: 5-30 years
- Car Loan: 1-7 years
- Business Loan: 1-10 years

💳 **EMI Calculation:**
For a ₹10 lakh loan at 10% for 5 years:
- Monthly EMI: ₹21,247
- Total Interest: ₹2,74,820
- Total Payment: ₹12,74,820

**Flexible Repayment:**
- Step-up EMI (increases annually)
- Balloon payment (lower EMIs)
- Prepayment allowed (no charges after 6 months)
- Part-payment facility

**Auto-debit Benefits:**
- 0.25% interest rate discount
- Never miss payments
- Improve credit score

Would you like me to calculate EMI for your specific loan amount?"""
    
    def _handle_status_check(self, entities: Dict[str, Any]) -> str:
        """Handle status check queries"""
        return """**Track Your Application:**

📱 **Real-time Updates:**
- Application submitted
- Document verification
- Risk assessment
- Credit approval
- Disbursement

**Current Status:** 
Your application is in the document verification stage.

**Next Steps:**
1. Document verification (2-3 hours)
2. Risk assessment (1 hour)
3. Final approval (30 minutes)
4. Disbursement (same day)

**Notifications:**
- SMS updates on each stage
- Email notifications
- App push notifications
- WhatsApp updates (optional)

**Need help?**
Call: 1800-123-4567
Email: support@loancopilot.ai

Is there anything specific about your application status you'd like to know?"""
    
    def _handle_general_query(self, entities: Dict[str, Any]) -> str:
        """Handle general queries"""
        return """I'm here to help with all your loan-related questions! 

I can assist you with:
🏦 **Loan Applications**: Apply for personal, home, car, or business loans
📊 **Risk Assessment**: Check your eligibility and approval chances
📄 **Document Help**: Understand required documents and upload process
💰 **Interest Rates**: Get current rates and personalized offers
📱 **Application Tracking**: Monitor your application status in real-time
💳 **EMI Calculator**: Calculate monthly payments and total interest

Just tell me what you'd like to know, and I'll provide personalized assistance!

For example, you can ask:
- "How much loan can I get?"
- "What documents do I need?"
- "What are the current interest rates?"
- "Check my application status" """
    
    def get_conversation_summary(self) -> str:
        """Get summary of conversation"""
        if not self.conversation_history:
            return "No conversation yet"
        
        summary = "### Conversation Summary\n\n"
        
        # Extract key information
        intents = [msg['intent'] for msg in self.conversation_history]
        entities = {}
        
        for msg in self.conversation_history:
            for entity, value in msg['entities'].items():
                if entity not in entities:
                    entities[entity] = []
                entities[entity].append(value)
        
        # User profile summary
        if entities:
            summary += "**User Information:**\n"
            for entity, values in entities.items():
                if values:
                    summary += f"- {entity.replace('_', 'title').title()}: {values[-1]}\n"
        
        # Intent summary
        summary += f"\n**Topics Discussed:** {', '.join(set(intents))}\n"
        summary += f"**Messages:** {len(self.conversation_history)}\n"
        summary += f"**Last Activity:** {self.conversation_history[-1]['timestamp']}"
        
        return summary
    
    def export_conversation(self) -> str:
        """Export conversation as JSON"""
        return json.dumps({
            'conversation': self.conversation_history,
            'user_profile': self.user_profile,
            'current_application': self.current_application,
            'exported_at': datetime.now().isoformat()
        }, indent=2)

def create_chatbot_interface():
    """Create Streamlit chatbot interface"""
    st.title("🤖 AI Loan Assistant")
    st.markdown("Your personal loan underwriting copilot - available 24/7")
    
    # Initialize chatbot
    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = LoanChatbot()
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm your AI loan assistant. How can I help you today?"}
        ]
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate bot response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = st.session_state.chatbot.generate_response(prompt)
                st.markdown(response)
        
        # Add assistant message
        st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Sidebar features
    with st.sidebar:
        st.header("🔧 Quick Actions")
        
        if st.button("📊 Check Eligibility"):
            st.session_state.messages.append({
                "role": "assistant", 
                "content": "I can check your loan eligibility! What's your monthly income?"
            })
            st.rerun()
        
        if st.button("📄 Document Checklist"):
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Here's your document checklist:\n\n1. Identity Proof (Aadhaar/PAN)\n2. Address Proof\n3. Income Proof (Salary slips/ITR)\n4. Bank Statements (6 months)\n\nNeed help with any of these?"
            })
            st.rerun()
        
        if st.button("💰 EMI Calculator"):
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Let's calculate your EMI! Tell me:\n- Loan amount\n- Interest rate\n- Loan tenure\n\nOr I can show you a sample calculation."
            })
            st.rerun()
        
        st.markdown("---")
        st.subheader("📈 Conversation Summary")
        summary = st.session_state.chatbot.get_conversation_summary()
        st.markdown(summary)
        
        if st.button("📥 Export Chat"):
            conversation_json = st.session_state.chatbot.export_conversation()
            st.download_button(
                label="Download Conversation",
                data=conversation_json,
                file_name=f"loan_chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = [
                {"role": "assistant", "content": "Hello! I'm your AI loan assistant. How can I help you today?"}
            ]
            st.session_state.chatbot = LoanChatbot()
            st.rerun()

def main():
    """Main function"""
    create_chatbot_interface()

if __name__ == "__main__":
    main()
