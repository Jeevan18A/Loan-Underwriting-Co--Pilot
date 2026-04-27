#!/usr/bin/env python3
"""
Mobile-responsive Progressive Web App for Loan Underwriting Copilot
"""

import streamlit as st
import requests
import pandas as pd
import json
from datetime import datetime
import time
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from PIL import Image
import io
import base64

# Mobile-responsive configuration
st.set_page_config(
    page_title="Loan Underwriting Copilot",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="auto",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': "AI-powered loan underwriting system"
    }
)

# PWA Configuration
def register_service_worker():
    """Register service worker for PWA functionality"""
    st.markdown("""
    <script>
    if ('serviceWorker' in navigator) {
        window.addEventListener('load', function() {
            navigator.serviceWorker.register('/service_worker.js')
                .then(function(registration) {
                    console.log('ServiceWorker registration successful');
                })
                .catch(function(err) {
                    console.log('ServiceWorker registration failed: ', err);
                });
        });
    }
    </script>
    """, unsafe_allow_html=True)

def add_pwa_meta_tags():
    """Add PWA meta tags"""
    st.markdown("""
    <meta name="theme-color" content="#667eea">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="default">
    <meta name="apple-mobile-web-app-title" content="Loan Copilot">
    <meta name="application-name" content="Loan Copilot">
    <link rel="manifest" href="/pwa_manifest.json">
    <link rel="apple-touch-icon" href="/icon-192.png">
    """, unsafe_allow_html=True)

# Mobile-first responsive CSS
MOBILE_CSS = """
<style>
/* Mobile-first responsive design */
@media (max-width: 768px) {
    .main-header {
        font-size: 1.8rem !important;
        text-align: center;
    }
    
    .stColumns > div {
        width: 100% !important;
        margin-bottom: 1rem;
    }
    
    .metric-card {
        padding: 1rem !important;
        margin: 0.5rem 0 !important;
    }
    
    .stButton > button {
        width: 100% !important;
        margin: 0.25rem 0 !important;
    }
    
    .dataframe {
        font-size: 0.8rem !important;
    }
    
    .plotly-graph-div {
        height: 300px !important;
    }
}

/* Touch-friendly interface */
@media (hover: none) and (pointer: coarse) {
    .stButton > button {
        padding: 1rem !important;
        font-size: 1.1rem !important;
    }
    
    .stSelectbox > div > div {
        padding: 0.75rem !important;
    }
    
    .stNumberInput > div > div {
        padding: 0.75rem !important;
    }
}

/* PWA-specific styles */
.pwa-install-prompt {
    position: fixed;
    bottom: 20px;
    left: 20px;
    right: 20px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    padding: 1.5rem;
    border-radius: 1rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
    z-index: 1000;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.pwa-install-prompt button {
    background: white;
    color: #667eea;
    border: none;
    padding: 0.5rem 1rem;
    border-radius: 0.5rem;
    font-weight: bold;
    cursor: pointer;
}

/* Mobile navigation */
.mobile-nav {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: white;
    border-top: 1px solid #e0e0e0;
    display: flex;
    justify-content: space-around;
    padding: 0.5rem 0;
    z-index: 999;
}

.mobile-nav button {
    background: none;
    border: none;
    padding: 0.5rem;
    cursor: pointer;
    font-size: 0.8rem;
}

.mobile-nav button.active {
    color: #667eea;
}

/* Swipe gestures */
.swipe-container {
    touch-action: pan-x;
    overflow-x: auto;
    scroll-snap-type: x mandatory;
}

.swipe-item {
    scroll-snap-align: start;
    flex: 0 0 85%;
    margin: 0 2.5%;
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
    .main {
        background-color: #1a1a1a;
        color: white;
    }
    
    .metric-card {
        background: #2a2a2a !important;
        color: white !important;
    }
}

/* Loading animations */
.loading-spinner {
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 3px solid #f3f3f3;
    border-top: 3px solid #667eea;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* Offline indicator */
.offline-indicator {
    position: fixed;
    top: 20px;
    right: 20px;
    background: #ff6b6b;
    color: white;
    padding: 0.5rem 1rem;
    border-radius: 0.5rem;
    font-size: 0.8rem;
    z-index: 1001;
}

.online-indicator {
    position: fixed;
    top: 20px;
    right: 20px;
    background: #51cf66;
    color: white;
    padding: 0.5rem 1rem;
    border-radius: 0.5rem;
    font-size: 0.8rem;
    z-index: 1001;
}
</style>
"""

def check_connectivity():
    """Check internet connectivity"""
    try:
        response = requests.get('https://www.google.com', timeout=5)
        return response.status_code == 200
    except:
        return False

def create_mobile_risk_gauge(prediction):
    """Create mobile-friendly risk gauge"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = prediction * 100,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Risk %", 'font': {'size': 16}},
        delta = {'reference': 50},
        gauge = {
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "black"},
            'bar': {'color': "#667eea"},
            'steps': [
                {'range': [0, 20], 'color': "#d4edda"},
                {'range': [20, 40], 'color': "#fff3cd"},
                {'range': [40, 60], 'color': "#f8d7da"},
                {'range': [60, 80], 'color': "#f5c6cb"},
                {'range': [80, 100], 'color': "#d32f2f"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=40, b=20),
        font=dict(color="black", family="Inter")
    )
    
    return fig

def create_mobile_feature_chart(explanation_data):
    """Create mobile-friendly feature importance chart"""
    if not explanation_data:
        return None
    
    df = pd.DataFrame(explanation_data)
    df = df.sort_values('importance', ascending=True).tail(5)  # Show top 5 for mobile
    
    fig = px.bar(
        df, 
        x='importance', 
        y='feature',
        orientation='h',
        title='Key Risk Factors',
        color='importance',
        color_continuous_scale='viridis'
    )
    
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        font=dict(size=12),
        xaxis_title="Impact",
        yaxis_title="Factors"
    )
    
    return fig

def mobile_application_form():
    """Mobile-optimized application form"""
    st.header("📱 Quick Loan Application")
    
    # Mobile-friendly form with larger touch targets
    with st.form("mobile_loan_form"):
        st.subheader("👤 Applicant Details")
        
        # Single column layout for mobile
        acc_no = st.number_input("Account Number", value=27010017245, step=1, 
                                help="Your unique account identifier")
        
        investment_total = st.number_input("Total Investment (₹)", value=10000000, 
                                         step=100000, format="%d",
                                         help="Total investment portfolio value")
        
        current_balance = st.number_input("Current Balance (₹)", value=500000, 
                                        step=10000, format="%d",
                                        help="Current account balance")
        
        marital_status = st.selectbox("Marital Status", ["M", "S", "D", "W"], 
                                    help="M=Married, S=Single, D=Divorced, W=Widowed")
        
        gender = st.selectbox("Gender", ["M", "F", "O"], 
                            help="M=Male, F=Female, O=Other")
        
        st.subheader("💰 Loan Details")
        
        installment_size = st.number_input("Monthly Installment", value=50000.0, 
                                        step=1000.0, format="%.0f",
                                        help="Monthly installment amount")
        
        due_payment = st.number_input("Due Payment (₹)", value=0, 
                                    step=1000, format="%d",
                                    help="Overdue payment amount")
        
        compensation_charged = st.selectbox("Compensation Charged", ["N", "Y"], 
                                         help="Any compensation charges applied")
        
        client_type = st.selectbox("Client Type", ["Urban", "Semi-urban", "Rural"], 
                                 help="Geographic location type")
        
        repay_mode = st.selectbox("Repayment Mode", ["N", "Y"], 
                                help="Repayment history status")
        
        # Mobile-friendly submit button
        col1, col2 = st.columns(2)
        
        with col1:
            submitted = st.form_submit_button("🔮 Analyze", type="primary", use_container_width=True)
        
        with col2:
            reset_submitted = st.form_submit_button("🔄 Reset", use_container_width=True)
        
        if reset_submitted:
            st.rerun()
        
        # Create application data
        application_data = {
            "ACC_NO": int(acc_no),
            "INVESTMENT_TOTAL": int(investment_total),
            "ACCCURRENTBALANCE": int(current_balance),
            "INF_MARITAL_STATUS": marital_status,
            "INF_GENDER": gender,
            "INSTALL_SIZE": float(installment_size),
            "DUE_PAYMENT": int(due_payment),
            "COMPENSATION_CHARGED": compensation_charged,
            "CLIENT_TYPE": client_type,
            "REPAY_MODE": repay_mode
        }
        
        if submitted:
            with st.spinner("🤖 Analyzing your application..."):
                # Simulate API call
                time.sleep(2)
                
                # Mock result for demo
                mock_result = {
                    "prediction": 0.34,
                    "risk_level": "LOW RISK",
                    "recommendation": "APPROVE WITH STANDARD TERMS",
                    "explanation": [
                        {"feature": "INVESTMENT_TOTAL", "importance": 0.25, "value": 10000000},
                        {"feature": "ACCCURRENTBALANCE", "importance": 0.20, "value": 500000},
                        {"feature": "DUE_PAYMENT", "importance": 0.15, "value": 0},
                        {"feature": "CLIENT_TYPE", "importance": 0.12, "value": "Urban"},
                        {"feature": "COMPENSATION_CHARGED", "importance": 0.10, "value": "N"}
                    ]
                }
                
                st.session_state.mobile_result = mock_result
    
    # Display results
    if 'mobile_result' in st.session_state:
        result = st.session_state.mobile_result
        
        st.markdown("---")
        st.subheader("🎯 Risk Assessment")
        
        # Mobile-optimized results display
        col1, col2 = st.columns(2)
        
        with col1:
            # Risk gauge
            fig = create_mobile_risk_gauge(result['prediction'])
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Risk level and recommendation
            risk_color = "🟢" if result['risk_level'] == "LOW RISK" else "🟡" if "MEDIUM" in result['risk_level'] else "🔴"
            st.markdown(f"### {risk_color} {result['risk_level']}")
            st.markdown(f"**Recommendation:** {result['recommendation']}")
            
            # Quick actions
            if st.button("📋 Full Report", use_container_width=True):
                st.info("Full report generation coming soon!")
        
        # Feature importance
        if result.get('explanation'):
            st.subheader("🔍 Key Factors")
            fig = create_mobile_feature_chart(result['explanation'])
            if fig:
                st.plotly_chart(fig, use_container_width=True)

def mobile_document_upload():
    """Mobile-optimized document upload"""
    st.header("📸 Document Upload")
    
    # Camera upload option
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📷 Take Photo")
        st.info("📱 Use your phone camera to capture documents")
        
        # Simulated camera capture
        if st.button("📸 Open Camera", use_container_width=True):
            st.info("Camera integration coming soon!")
    
    with col2:
        st.subheader("📁 Upload File")
        uploaded_file = st.file_uploader(
            "Choose document",
            type=["pdf", "jpg", "jpeg", "png"],
            help="Upload bank statements, GST returns, etc."
        )
        
        if uploaded_file:
            st.success(f"✅ {uploaded_file.name} uploaded successfully!")
            
            # Process document
            with st.spinner("🤖 Processing document..."):
                time.sleep(2)
                st.success("✅ Document processed successfully!")
            
            # Show extracted info
            with st.expander("📋 Extracted Information", expanded=True):
                st.json({
                    "document_type": "Bank Statement",
                    "account_number": "XXXXXX1234",
                    "balance": "₹50,000",
                    "transactions": 25,
                    "confidence": 0.94
                })

def mobile_dashboard():
    """Mobile-optimized dashboard"""
    st.header("📊 Dashboard")
    
    # Quick stats
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Active Applications", "142", "12 today")
        st.metric("Approval Rate", "78%", "+5%")
    
    with col2:
        st.metric("Avg. Risk Score", "0.34", "-0.02")
        st.metric("Processing Time", "2.3 min", "-30 sec")
    
    # Recent activity
    st.subheader("📈 Recent Activity")
    
    # Mobile-friendly activity feed
    activities = [
        {"time": "2 min ago", "action": "New application received", "status": "pending"},
        {"time": "5 min ago", "action": "Document uploaded", "status": "processed"},
        {"time": "12 min ago", "action": "Loan approved", "status": "completed"},
        {"time": "1 hour ago", "action": "Risk assessment completed", "status": "completed"},
        {"time": "2 hours ago", "action": "Application submitted", "status": "pending"}
    ]
    
    for activity in activities:
        status_emoji = "🟡" if activity["status"] == "pending" else "🟢" if activity["status"] == "completed" else "🔴"
        st.markdown(f"{status_emoji} **{activity['time']}** - {activity['action']}")

def main():
    """Main mobile app"""
    # Add PWA features
    register_service_worker()
    add_pwa_meta_tags()
    st.markdown(MOBILE_CSS, unsafe_allow_html=True)
    
    # Check connectivity
    is_online = check_connectivity()
    
    if is_online:
        st.markdown('<div class="online-indicator">🟢 Online</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="offline-indicator">🔴 Offline</div>', unsafe_allow_html=True)
    
    # Mobile navigation
    tab1, tab2, tab3, tab4 = st.tabs(["🏠 Home", "📱 Apply", "📄 Upload", "📊 Dashboard"])
    
    with tab1:
        st.markdown('<h1 class="main-header">🏦 Loan Copilot</h1>', unsafe_allow_html=True)
        st.markdown("### AI-Powered Loan Underwriting")
        
        # Quick actions
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🚀 Quick Apply", type="primary", use_container_width=True):
                st.session_state.selected_tab = 1
        
        with col2:
            if st.button("📸 Upload Document", use_container_width=True):
                st.session_state.selected_tab = 2
        
        # Features
        st.subheader("✨ Features")
        features = [
            "🤖 AI-powered risk assessment",
            "📱 Mobile-optimized interface",
            "📄 Document intelligence",
            "🔄 Real-time updates",
            "🔒 Secure & private"
        ]
        
        for feature in features:
            st.markdown(f"• {feature}")
    
    with tab2:
        mobile_application_form()
    
    with tab3:
        mobile_document_upload()
    
    with tab4:
        mobile_dashboard()
    
    # PWA install prompt
    if 'pwa_dismissed' not in st.session_state:
        st.markdown("""
        <div class="pwa-install-prompt">
            <div>
                <strong>Install App</strong><br>
                <small>Add to home screen for best experience</small>
            </div>
            <button onclick="this.parentElement.style.display='none'">Install</button>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Don't show again"):
            st.session_state.pwa_dismissed = True
            st.rerun()

if __name__ == "__main__":
    main()
