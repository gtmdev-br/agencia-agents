"""
Agente WhatsApp - Conector WhatsApp Web
========================================
Responsável por: Conectar ao WhatsApp via QR Code e gerenciar conversas

Este agente:
- Gera QR Code para conexão WhatsApp Web
- Envia e recebe mensagens via WhatsApp
- Rastreia conversas por lead
- Integra com SDR/BDR para abordagem automática
"""

import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')

import asyncio
import json
import os
import time
from datetime import datetime
from typing import Optional, Callable
from main import AgentMemory
import qrcode
from PIL import Image


class WhatsAppAgent:
    """Agente de Conexão WhatsApp Web"""

    def __init__(self):
        self.memory = AgentMemory(agent_id="whatsapp")
        self.load_memory()
        self.client = None
        self.connected = False
        self.message_handlers = []
        self.session_path = "whatsapp_session"

    def load_memory(self):
        """Carrega memória do agente"""
        try:
            with open("agent_memories/whatsapp.json", 'r') as f:
                data = json.load(f)
                self.memory = AgentMemory(**data)
        except FileNotFoundError:
            pass

    def save_memory(self):
        """Salva memória do agente"""
        os.makedirs("agent_memories", exist_ok=True)
        self.memory.last_run = datetime.now()
        with open("agent_memories/whatsapp.json", 'w') as f:
            json.dump(self.memory.model_dump(mode='json'), f, indent=2, default=str)

    def generate_qr_code(self, qr_data: str) -> str:
        """
        Gera QR Code para conexão WhatsApp Web

        Args:
            qr_data: Dados do QR Code (normalmente URL do WhatsApp)

        Returns:
            Caminho para imagem QR Code salva
        """
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        qr_path = f"{self.session_path}/qr_code_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        os.makedirs(self.session_path, exist_ok=True)
        img.save(qr_path)

        return qr_path

    def connect(self) -> dict:
        """
        Inicia conexão com WhatsApp Web

        Returns:
            Status da conexão e QR Code
        """
        # Simulação da conexão - na prática usaria uma lib como:
        # - pywhatkit (simples)
        # - whatsapp-api-client-python
        # - WPPConnect (mais completo)

        # Gera um QR Code simulado para demonstração
        qr_data = f"https://web.whatsapp.com/auth?token={datetime.now().timestamp()}"
        qr_path = self.generate_qr_code(qr_data)

        return {
            "status": "qr_generated",
            "qr_path": qr_path,
            "message": f"QR Code gerado em: {qr_path}\nEscaneie com seu WhatsApp",
            "connected": False
        }

    def check_connection(self) -> bool:
        """Verifica se está conectado"""
        # Na implementação real, verificaria o estado da sessão
        return self.connected

    def send_message(self, phone: str, message: str) -> dict:
        """
        Envia mensagem via WhatsApp

        Args:
            phone: Número do telefone (com código país e DDD)
            message: Mensagem a enviar

        Returns:
            Status do envio
        """
        if not self.connected:
            return {
                "success": False,
                "error": "Não conectado ao WhatsApp. Execute connect() primeiro."
            }

        # Formata número
        phone_clean = ''.join(filter(str.isdigit, phone))

        # Método 1: Usando pywhatkit (abre navegador)
        # import pywhatkit
        # pywhatkit.sendwhatmsg_instantly(phone_clean, message, wait_time=15)

        # Método 2: Usando requests com API
        # Método 3: Usando WPPConnect via subprocess

        # Para demonstração, logamos a mensagem
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "phone": phone_clean,
            "message": message,
            "direction": "outbound"
        }

        os.makedirs("whatsapp_logs", exist_ok=True)
        with open(f"whatsapp_logs/messages_{datetime.now().strftime('%Y%m%d')}.json", 'a') as f:
            f.write(json.dumps(log_entry) + "\n")

        self.memory.total_leads_handled += 1
        self.save_memory()

        return {
            "success": True,
            "phone": phone_clean,
            "message_sent": message[:100] + "..." if len(message) > 100 else message,
            "timestamp": log_entry["timestamp"]
        }

    def send_bulk_messages(self, contacts: list[dict], template: str) -> list[dict]:
        """
        Envia mensagens em lote

        Args:
            contacts: Lista de dicts com name, phone
            template: Template de mensagem com {name}

        Returns:
            Lista de resultados
        """
        results = []

        for contact in contacts:
            message = template.format(name=contact.get('name', 'Cliente'))
            result = self.send_message(contact.get('phone', ''), message)
            results.append(result)

        return results

    def register_handler(self, handler: Callable):
        """Registra handler para mensagens recebidas"""
        self.message_handlers.append(handler)

    def process_incoming_message(self, phone: str, message: str) -> dict:
        """
        Processa mensagem recebida

        Args:
            phone: Número de origem
            message: Mensagem recebida

        Returns:
            Processamento da mensagem
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "phone": phone,
            "message": message,
            "direction": "inbound"
        }

        # Log
        os.makedirs("whatsapp_logs", exist_ok=True)
        with open(f"whatsapp_logs/messages_{datetime.now().strftime('%Y%m%d')}.json", 'a') as f:
            f.write(json.dumps(log_entry) + "\n")

        # Chama handlers registrados
        responses = []
        for handler in self.message_handlers:
            try:
                response = handler(phone, message)
                if response:
                    responses.append(response)
            except Exception as e:
                responses.append({"error": str(e)})

        return {
            "phone": phone,
            "message": message,
            "handlers_triggered": len(responses),
            "responses": responses
        }

    def get_message_history(self, phone: str = None, days: int = 7) -> list[dict]:
        """
        Retorna histórico de mensagens

        Args:
            phone: Filtrar por número (opcional)
            days: Últimos X dias

        Returns:
            Lista de mensagens
        """
        messages = []
        today = datetime.now()

        for i in range(days):
            date = today
            log_file = f"whatsapp_logs/messages_{date.strftime('%Y%m%d')}.json"

            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    for line in f:
                        try:
                            msg = json.loads(line.strip())
                            if phone is None or msg.get('phone') == phone:
                                messages.append(msg)
                        except json.JSONDecodeError:
                            continue

            date = datetime.fromtimestamp(date.timestamp() - 86400)

        return messages


# Singleton do agente
whatsapp_agent = WhatsAppAgent()


# Templates de mensagens WhatsApp
WHATSAPP_TEMPLATES = {
    "sdr_cold": """
Olá {name}! 👋

Vi que a {company} está crescendo no mercado e tenho uma ideia que pode ajudar a escalar ainda mais seus resultados digitais.

Trabalho com desenvolvimento de sites e sistemas que já geraram +3x mais conversão para empresas do seu setor.

Topa uma conversa rápida de 10 minutos essa semana?

Abraço!
{sender}
    """.strip(),

    "bdr_followup": """
Oi {name}, tudo bem?

Obrigado pelo contato! 🙌

Para eu entender melhor como podemos ajudar a {company}, me conta:

1. Qual o principal objetivo vocês hoje com o site/sistema?
2. Já possuem algum site ou estão começando do zero?
3. Qual seria o prazo ideal para ter isso rodando?

Assim já consigo te dar uma orientação mais precisa!
    """.strip(),

    "ae_proposal": """
{name}, conforme conversamos! 🚀

Preparei uma proposta especial para a {company}:

✅ Site responsivo (celular/PC/tablet)
✅ Otimizado para Google
✅ Integração com WhatsApp
✅ Prazo: {timeline}
✅ Investimento: {value}

Posso te enviar o contrato formal?

Qualquer dúvida, estou à disposição!
    """.strip(),

    "am_onboarding": """
🎉 Bem-vindo(a), {name}!

Estamos muito felizes em trabalhar com a {company}!

Nos próximos dias:
✅ Kickoff meeting agendado
✅ Acesso ao portal do cliente
✅ Seu gerente dedicado vai te contactar

Enquanto isso, já pode ir pensando nas suas 3 principais prioridades!

Dúvidas? Me chama aqui! 📱
    """.strip()
}
