#!/usr/bin/env python3
"""
Real-time WebSocket server for live risk monitoring
"""

import asyncio
import json
import websockets
import logging
from datetime import datetime
from typing import Set, Dict, Any
import random
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RealtimeRiskMonitor:
    """Real-time risk monitoring system"""
    
    def __init__(self):
        self.connected_clients: Set[websockets.WebSocketServerProtocol] = set()
        self.risk_data = {}
        self.portfolio_data = {}
        self.alerts = []
        
    async def register_client(self, websocket):
        """Register a new WebSocket client"""
        self.connected_clients.add(websocket)
        logger.info(f"Client connected. Total clients: {len(self.connected_clients)}")
        
    async def unregister_client(self, websocket):
        """Unregister a WebSocket client"""
        self.connected_clients.discard(websocket)
        logger.info(f"Client disconnected. Total clients: {len(self.connected_clients)}")
    
    async def broadcast_risk_update(self):
        """Broadcast risk updates to all connected clients"""
        if not self.connected_clients:
            return
            
        # Generate simulated real-time data
        risk_update = self.generate_risk_update()
        
        message = {
            "type": "risk_update",
            "timestamp": datetime.now().isoformat(),
            "data": risk_update
        }
        
        # Send to all connected clients
        disconnected_clients = set()
        for client in self.connected_clients:
            try:
                await client.send(json.dumps(message))
            except websockets.exceptions.ConnectionClosed:
                disconnected_clients.add(client)
        
        # Remove disconnected clients
        for client in disconnected_clients:
            await self.unregister_client(client)
    
    def generate_risk_update(self):
        """Generate simulated real-time risk data"""
        # Simulate portfolio risk metrics
        total_applications = random.randint(100, 500)
        high_risk_count = random.randint(10, 50)
        medium_risk_count = random.randint(30, 100)
        low_risk_count = total_applications - high_risk_count - medium_risk_count
        
        # Simulate real-time individual application risks
        applications = []
        for i in range(5):  # Show 5 recent applications
            app_id = f"APP_{random.randint(10000, 99999)}"
            risk_score = random.uniform(0.1, 0.9)
            risk_level = "HIGH" if risk_score > 0.6 else "MEDIUM" if risk_score > 0.3 else "LOW"
            
            applications.append({
                "app_id": app_id,
                "risk_score": round(risk_score, 3),
                "risk_level": risk_level,
                "timestamp": datetime.now().isoformat(),
                "amount": random.randint(100000, 10000000)
            })
        
        # Generate alerts
        if random.random() < 0.3:  # 30% chance of new alert
            alert = {
                "id": len(self.alerts) + 1,
                "type": "RISK_SPIKE" if random.random() < 0.5 else "FRAUD_DETECTION",
                "message": "Unusual activity detected in application processing",
                "severity": random.choice(["HIGH", "MEDIUM", "LOW"]),
                "timestamp": datetime.now().isoformat()
            }
            self.alerts.append(alert)
        
        return {
            "portfolio_summary": {
                "total_applications": total_applications,
                "high_risk": high_risk_count,
                "medium_risk": medium_risk_count,
                "low_risk": low_risk_count,
                "avg_risk_score": round(random.uniform(0.2, 0.6), 3)
            },
            "recent_applications": applications,
            "alerts": self.alerts[-5:],  # Last 5 alerts
            "market_indicators": {
                "interest_rate": random.uniform(6.5, 8.5),
                "inflation_rate": random.uniform(4.0, 6.0),
                "gdp_growth": random.uniform(5.0, 7.0),
                "unemployment_rate": random.uniform(3.5, 7.5)
            }
        }
    
    async def handle_client_message(self, websocket, message):
        """Handle incoming messages from clients"""
        try:
            data = json.loads(message)
            
            if data.get("type") == "subscribe_risk":
                response = {
                    "type": "subscription_confirmed",
                    "message": "Successfully subscribed to risk updates"
                }
                await websocket.send(json.dumps(response))
                
            elif data.get("type") == "get_portfolio":
                portfolio_data = self.generate_risk_update()
                response = {
                    "type": "portfolio_data",
                    "data": portfolio_data
                }
                await websocket.send(json.dumps(response))
                
        except json.JSONDecodeError:
            logger.error("Invalid JSON received from client")
        except Exception as e:
            logger.error(f"Error handling client message: {e}")

# Global monitor instance
risk_monitor = RealtimeRiskMonitor()

async def handle_client(websocket, path):
    """Handle individual WebSocket connections"""
    await risk_monitor.register_client(websocket)
    
    try:
        async for message in websocket:
            await risk_monitor.handle_client_message(websocket, message)
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        await risk_monitor.unregister_client(websocket)

async def broadcast_updates():
    """Periodically broadcast updates to all clients"""
    while True:
        await risk_monitor.broadcast_risk_update()
        await asyncio.sleep(5)  # Update every 5 seconds

async def start_websocket_server():
    """Start the WebSocket server"""
    logger.info("Starting WebSocket server on ws://localhost:8765")
    
    # Start the WebSocket server
    server = await websockets.serve(handle_client, "localhost", 8765)
    
    # Start the broadcast task
    broadcast_task = asyncio.create_task(broadcast_updates())
    
    logger.info("WebSocket server started successfully!")
    
    # Keep the server running
    await server.wait_closed()

if __name__ == "__main__":
    try:
        asyncio.run(start_websocket_server())
    except KeyboardInterrupt:
        logger.info("WebSocket server stopped by user")
    except Exception as e:
        logger.error(f"WebSocket server error: {e}")
