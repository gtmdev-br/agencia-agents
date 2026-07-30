"""
Dashboard Server - Flask com Atualização em Tempo Real
======================================================
Servidor web para visualizar agentes em ação
"""

import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from datetime import datetime
import json
import os
import threading
import time
import random

from orchestrator import orchestrator
from main import crm, LeadStage

app = Flask(__name__)
app.config['SECRET_KEY'] = 'agencia-agents-dashboard'
socketio = SocketIO(app, cors_allowed_origins="*")

# Armazena atividades em tempo real
agent_activities = {
    "bdr_pesquisa": {"status": "idle", "current_task": "", "progress": 0, "tasks_completed": 0},
    "whatsapp": {"status": "idle", "connected": False, "messages_sent": 0, "last_message": ""},
    "sdr": {"status": "idle", "messages_sent": 0, "last_contact": ""},
    "bdr_qualifica": {"status": "idle", "questions_sent": 0, "analyzing": False},
    "ae": {"status": "idle", "proposals": 0, "deals_closed": 0, "negotiating": ""},
    "builder": {"status": "idle", "sites_created": 0, "current_site": ""},
    "analyst": {"status": "idle", "sites_analyzed": 0, "last_score": 0},
    "am": {"status": "idle", "clients_onboarded": 0, "health_checks": 0}
}

# Fila de atividades recentes
activity_log = []

def add_activity(agent: str, action: str, details: str):
    """Adiciona atividade ao log"""
    activity = {
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "agent": agent,
        "action": action,
        "details": details
    }
    activity_log.insert(0, activity)
    if len(activity_log) > 50:
        activity_log.pop()
    socketio.emit('new_activity', activity)

def background_activity_simulator():
    """Simula atividades dos agentes em background"""
    while True:
        time.sleep(5)
        # Simula atividade aleatória para demonstração
        if random.random() > 0.7:
            agents_actions = [
                ("bdr_pesquisa", "Pesquisando", "Encontrando novas empresas..."),
                ("sdr", "Enviando mensagem", "Contatando lead via WhatsApp"),
                ("bdr_qualifica", "Analisando", "Processando respostas do lead"),
                ("ae", "Negociando", "Em reunião com cliente"),
                ("builder", "Criando site", "Gerando HTML/CSS..."),
                ("analyst", "Analisando", "Verificando qualidade do site"),
                ("am", "Fazendo check-in", "Verificando saúde do cliente")
            ]
            agent, action, details = random.choice(agents_actions)
            agent_activities[agent]["status"] = "working"
            agent_activities[agent]["current_task"] = action
            add_activity(agent, action, details)
            socketio.emit('agent_update', {"agent": agent, "status": "working", "task": action})

            time.sleep(3)

            agent_activities[agent]["status"] = "idle"
            agent_activities[agent]["current_task"] = ""
            socketio.emit('agent_update', {"agent": agent, "status": "idle", "task": ""})

# Inicia thread de simulação
sim_thread = threading.Thread(target=background_activity_simulator, daemon=True)
sim_thread.start()


@app.route('/')
def index():
    """Página principal do dashboard"""
    return render_template('dashboard.html')


@app.route('/api/status')
def get_status():
    """API: Status de todos os agentes"""
    pipeline = orchestrator.get_pipeline()

    return jsonify({
        "agents": agent_activities,
        "pipeline": pipeline["summary"],
        "total_leads": sum(pipeline["summary"].values()),
        "activity_log": activity_log[:20],
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/agents')
def get_agents():
    """API: Lista de agentes com status"""
    return jsonify(agent_activities)


@app.route('/api/pipeline')
def get_pipeline():
    """API: Pipeline comercial"""
    return jsonify(orchestrator.get_pipeline())


@app.route('/api/activity-log')
def get_activity_log():
    """API: Log de atividades"""
    return jsonify(activity_log)


@app.route('/api/trigger', methods=['POST'])
def trigger_agent():
    """API: Aciona um agente manualmente"""
    data = request.json
    agent = data.get('agent')
    action = data.get('action')

    if agent not in agent_activities:
        return jsonify({"error": "Agente não encontrado"}), 400

    agent_activities[agent]["status"] = "working"
    agent_activities[agent]["current_task"] = action
    add_activity(agent, "Manual trigger", action)

    socketio.emit('agent_update', {
        "agent": agent,
        "status": "working",
        "task": action,
        "triggered_by": "user"
    })

    return jsonify({"success": True, "agent": agent, "action": action})


@socketio.on('connect')
def handle_connect():
    """Cliente conectou - envia estado atual"""
    print("Cliente conectado ao dashboard")
    emit('initial_state', {
        "agents": agent_activities,
        "activity_log": activity_log[:20]
    })


@socketio.on('disconnect')
def handle_disconnect():
    """Cliente desconectou"""
    print("Cliente desconectado")


def run_dashboard(host='0.0.0.0', port=5000, debug=True):
    """Inicia o servidor do dashboard"""
    print(f"\n🚀 Dashboard disponível em: http://localhost:{port}")
    print("📊 Visualize seus agentes em tempo real!\n")
    socketio.run(app, host=host, port=port, debug=debug, allow_unsafe_werkzeug=True)


if __name__ == '__main__':
    run_dashboard()
