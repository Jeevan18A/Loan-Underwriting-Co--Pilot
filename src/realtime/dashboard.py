#!/usr/bin/env python3
"""
Real-time risk dashboard components
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import json
import asyncio
import websockets
from datetime import datetime, timedelta
import time

class RealtimeDashboard:
    """Real-time risk dashboard"""
    
    def __init__(self):
        self.websocket_url = "ws://localhost:8765"
        self.data_cache = {}
        self.connected = False
        
    def create_portfolio_overview(self, portfolio_data):
        """Create portfolio overview charts"""
        if not portfolio_data:
            return None
            
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Risk Distribution', 'Application Volume', 'Risk Trends', 'Alert Summary'),
            specs=[[{"type": "pie"}, {"type": "bar"}],
                   [{"type": "scatter"}, {"type": "bar"}]]
        )
        
        # Risk Distribution Pie Chart
        risk_data = portfolio_data.get('portfolio_summary', {})
        fig.add_trace(
            go.Pie(
                labels=['Low Risk', 'Medium Risk', 'High Risk'],
                values=[risk_data.get('low_risk', 0), 
                       risk_data.get('medium_risk', 0), 
                       risk_data.get('high_risk', 0)],
                name="Risk Distribution",
                marker_colors=['#2ecc71', '#f39c12', '#e74c3c']
            ),
            row=1, col=1
        )
        
        # Application Volume Bar Chart
        fig.add_trace(
            go.Bar(
                x=['Total', 'Low Risk', 'Medium Risk', 'High Risk'],
                y=[risk_data.get('total_applications', 0),
                   risk_data.get('low_risk', 0),
                   risk_data.get('medium_risk', 0),
                   risk_data.get('high_risk', 0)],
                name="Applications",
                marker_color=['#3498db', '#2ecc71', '#f39c12', '#e74c3c']
            ),
            row=1, col=2
        )
        
        # Risk Trends (simulated time series)
        timestamps = [datetime.now() - timedelta(hours=i) for i in range(24, 0, -1)]
        risk_scores = [risk_data.get('avg_risk_score', 0.3) * (1 + 0.1 * (i % 3 - 1)) for i in range(24)]
        
        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=risk_scores,
                mode='lines+markers',
                name='Risk Score Trend',
                line=dict(color='#e74c3c', width=2)
            ),
            row=2, col=1
        )
        
        # Alert Summary
        alerts = portfolio_data.get('alerts', [])
        alert_types = {}
        for alert in alerts:
            alert_type = alert.get('type', 'UNKNOWN')
            alert_types[alert_type] = alert_types.get(alert_type, 0) + 1
            
        if alert_types:
            fig.add_trace(
                go.Bar(
                    x=list(alert_types.keys()),
                    y=list(alert_types.values()),
                    name="Alerts",
                    marker_color=['#e67e22', '#e74c3c']
                ),
                row=2, col=2
            )
        
        fig.update_layout(
            height=800,
            showlegend=False,
            title_text="Real-Time Portfolio Risk Dashboard"
        )
        
        return fig
    
    def create_market_indicators(self, market_data):
        """Create market indicators gauge charts"""
        if not market_data:
            return None
            
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Interest Rate', 'Inflation Rate', 'GDP Growth', 'Unemployment Rate'),
            specs=[[{"type": "indicator"}, {"type": "indicator"}],
                   [{"type": "indicator"}, {"type": "indicator"}]]
        )
        
        # Interest Rate Gauge
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=market_data.get('interest_rate', 7.0),
                title={'text': "Interest Rate (%)"},
                gauge={
                    'axis': {'range': [None, 15]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 5], 'color': "lightgreen"},
                        {'range': [5, 10], 'color': "yellow"},
                        {'range': [10, 15], 'color': "lightcoral"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 12
                    }
                }
            ),
            row=1, col=1
        )
        
        # Inflation Rate Gauge
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=market_data.get('inflation_rate', 5.0),
                title={'text': "Inflation Rate (%)"},
                gauge={
                    'axis': {'range': [None, 10]},
                    'bar': {'color': "darkorange"},
                    'steps': [
                        {'range': [0, 3], 'color': "lightgreen"},
                        {'range': [3, 6], 'color': "yellow"},
                        {'range': [6, 10], 'color': "lightcoral"}
                    ]
                }
            ),
            row=1, col=2
        )
        
        # GDP Growth Gauge
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=market_data.get('gdp_growth', 6.0),
                title={'text': "GDP Growth (%)"},
                gauge={
                    'axis': {'range': [None, 10]},
                    'bar': {'color': "darkgreen"},
                    'steps': [
                        {'range': [0, 3], 'color': "lightcoral"},
                        {'range': [3, 7], 'color': "yellow"},
                        {'range': [7, 10], 'color': "lightgreen"}
                    ]
                }
            ),
            row=2, col=1
        )
        
        # Unemployment Rate Gauge
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=market_data.get('unemployment_rate', 5.0),
                title={'text': "Unemployment Rate (%)"},
                gauge={
                    'axis': {'range': [None, 10]},
                    'bar': {'color': "darkred"},
                    'steps': [
                        {'range': [0, 3], 'color': "lightgreen"},
                        {'range': [3, 6], 'color': "yellow"},
                        {'range': [6, 10], 'color': "lightcoral"}
                    ]
                }
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            height=600,
            title_text="Economic Indicators Dashboard"
        )
        
        return fig
    
    def create_recent_applications_table(self, applications):
        """Create recent applications table with risk indicators"""
        if not applications:
            return None
            
        df = pd.DataFrame(applications)
        
        # Add risk color coding
        def get_risk_emoji(risk_level):
            if risk_level == "HIGH":
                return "🔴"
            elif risk_level == "MEDIUM":
                return "🟡"
            else:
                return "🟢"
        
        df['risk_indicator'] = df['risk_level'].apply(get_risk_emoji)
        df['amount_formatted'] = df['amount'].apply(lambda x: f"₹{x:,.0f}")
        df['time_ago'] = df['timestamp'].apply(lambda x: "Just now")
        
        # Reorder columns
        df = df[['app_id', 'risk_indicator', 'risk_level', 'risk_score', 'amount_formatted', 'time_ago']]
        df.columns = ['Application ID', 'Risk', 'Risk Level', 'Risk Score', 'Amount', 'Time']
        
        return df
    
    def create_alerts_panel(self, alerts):
        """Create alerts panel"""
        if not alerts:
            return pd.DataFrame(columns=['Time', 'Type', 'Severity', 'Message'])
            
        df = pd.DataFrame(alerts)
        df['time_formatted'] = df['timestamp'].apply(lambda x: datetime.fromisoformat(x).strftime('%H:%M:%S'))
        
        # Add severity emojis
        def get_severity_emoji(severity):
            if severity == "HIGH":
                return "🚨"
            elif severity == "MEDIUM":
                return "⚠️"
            else:
                return "ℹ️"
        
        df['severity_emoji'] = df['severity'].apply(get_severity_emoji)
        df = df[['time_formatted', 'type', 'severity_emoji', 'severity', 'message']]
        df.columns = ['Time', 'Type', '', 'Severity', 'Message']
        
        return df
    
    def render_dashboard(self):
        """Render the complete dashboard"""
        st.markdown("""
        <style>
        .dashboard-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 2rem;
            border-radius: 1rem;
            text-align: center;
            margin-bottom: 2rem;
        }
        .metric-card {
            background: white;
            padding: 1.5rem;
            border-radius: 1rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            margin: 1rem 0;
            border-left: 5px solid #667eea;
        }
        .alert-high {
            border-left-color: #e74c3c;
            background-color: #fdf2f2;
        }
        .alert-medium {
            border-left-color: #f39c12;
            background-color: #fef9e7;
        }
        .alert-low {
            border-left-color: #3498db;
            background-color: #ebf5fb;
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Dashboard Header
        st.markdown("""
        <div class="dashboard-header">
            <h1>🏦 Real-Time Risk Monitoring Dashboard</h1>
            <p>Live loan portfolio risk assessment and market indicators</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Connection Status
        col1, col2, col3 = st.columns(3)
        with col1:
            st.success("🟢 WebSocket Connected" if self.connected else "🔴 WebSocket Disconnected")
        with col2:
            st.info(f"📊 Last Update: {datetime.now().strftime('%H:%M:%S')}")
        with col3:
            st.info("🔄 Auto-refresh: Every 5 seconds")
        
        # Sample data for demonstration
        sample_data = {
            'portfolio_summary': {
                'total_applications': 342,
                'high_risk': 28,
                'medium_risk': 87,
                'low_risk': 227,
                'avg_risk_score': 0.342
            },
            'market_indicators': {
                'interest_rate': 7.2,
                'inflation_rate': 5.1,
                'gdp_growth': 6.3,
                'unemployment_rate': 4.8
            },
            'recent_applications': [
                {
                    'app_id': 'APP_28473',
                    'risk_score': 0.234,
                    'risk_level': 'LOW',
                    'timestamp': datetime.now().isoformat(),
                    'amount': 2500000
                },
                {
                    'app_id': 'APP_28474',
                    'risk_score': 0.678,
                    'risk_level': 'HIGH',
                    'timestamp': datetime.now().isoformat(),
                    'amount': 1200000
                },
                {
                    'app_id': 'APP_28475',
                    'risk_score': 0.456,
                    'risk_level': 'MEDIUM',
                    'timestamp': datetime.now().isoformat(),
                    'amount': 5800000
                }
            ],
            'alerts': [
                {
                    'id': 1,
                    'type': 'RISK_SPIKE',
                    'message': 'Unusual activity detected in application processing',
                    'severity': 'HIGH',
                    'timestamp': datetime.now().isoformat()
                },
                {
                    'id': 2,
                    'type': 'FRAUD_DETECTION',
                    'message': 'Potential fraud pattern identified',
                    'severity': 'MEDIUM',
                    'timestamp': datetime.now().isoformat()
                }
            ]
        }
        
        # Portfolio Overview
        st.subheader("📊 Portfolio Overview")
        portfolio_fig = self.create_portfolio_overview(sample_data)
        if portfolio_fig:
            st.plotly_chart(portfolio_fig, use_container_width=True)
        
        # Market Indicators
        st.subheader("📈 Economic Indicators")
        market_fig = self.create_market_indicators(sample_data.get('market_indicators'))
        if market_fig:
            st.plotly_chart(market_fig, use_container_width=True)
        
        # Recent Applications and Alerts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📋 Recent Applications")
            apps_df = self.create_recent_applications_table(sample_data.get('recent_applications'))
            if apps_df is not None:
                st.dataframe(apps_df, use_container_width=True, hide_index=True)
        
        with col2:
            st.subheader("🚨 Real-Time Alerts")
            alerts_df = self.create_alerts_panel(sample_data.get('alerts'))
            if alerts_df is not None:
                st.dataframe(alerts_df, use_container_width=True, hide_index=True)
        
        # Auto-refresh simulation
        if st.button("🔄 Refresh Data"):
            st.rerun()
        
        # Auto-refresh every 30 seconds
        time.sleep(30)
        st.rerun()

def main():
    """Main function to run the dashboard"""
    dashboard = RealtimeDashboard()
    dashboard.render_dashboard()

if __name__ == "__main__":
    main()
