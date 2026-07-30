"""
Sistema Multi-Agent para Time Comercial de Agência de Tech
==========================================================
Arquitetura: 7 agentes especializados (BDR, SDR, AE, Builder, Analyst, AM, WhatsApp) + Orchestrator

Cada agente possui:
- Persona e especialidade definida
- Sistema de memória contextual
- Ferramentas específicas por função
- Pipeline de decisão baseado em regras
"""

import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')

from flask import Flask, render_template
from flask_socketio import SocketIO

app = Flask(__name__)
app.config['SECRET_KEY'] = 'agencia-agents-dashboard'
socketio = SocketIO(app, cors_allowed_origins="*")

from dashboard.server import app as dashboard_app, socketio as dashboard_socketio, run_dashboard

if __name__ == '__main__':
    run_dashboard()
