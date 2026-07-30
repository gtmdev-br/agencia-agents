"""
Agente SDR - Sales Development Representative
=============================================
Responsável por: Prospecção ativa e abordagem inicial

Este agente:
- Identifica potenciais leads para prospecção
- Cria mensagens personalizadas de abordagem usando IA
- Faz qualificação inicial (budget básico, interesse)
- Agenda primeiras reuniões ou passa para BDR
"""

import random
from datetime import datetime
from typing import Optional, Dict
import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')
from main import Lead, LeadStage, LeadSource, AgentMemory, crm
from agents.content_generator import generate_sdr_message


class SDRAgent:
    """Agente de Prospecção e Qualificação Inicial"""

    def __init__(self):
        self.memory = AgentMemory(agent_id="sdr")
        self.load_memory()

        # Templates de abordagem
        self.cold_email_templates = [
            """
Assunto: {personalization} - Uma ideia para {company}

Olá {name},

Vi que a {company} está {trigger_event}. Parabéns pelo crescimento!

Trabalho com uma agência de tech que ajuda empresas como a {company} a
{value_prop}. Recentemente ajudamos {similar_company} a alcançar {result}.

Você teria 15 minutos esta semana para uma conversa rápida?

Abraço,
{sender}
            """.strip(),

            """
Assunto: Quick question sobre {topic}

{name},

Uma pergunta rápida: como a {company} está lidando com {pain_point} hoje?

Pergunto porque vemos muitas empresas de {industry} enfrentando esse desafio,
e desenvolvemos uma abordagem que tem gerado bons resultados.

Faz sentido trocarmos algumas ideias?

{sender}
            """.strip(),

            """
Assunto: {name}, encontrei você através de {source}

Olá {name},

Encontrei seu perfil através de {source} e fiquei impressionado com
{o que você faz na empresa}.

Estou entrando em contato porque ajudamos empresas de tech a
{proposta de valor específica}.

Topa um café virtual de 10 minutos?

{sender}
            """.strip()
        ]

        # Gatilhos de personalização
        self.trigger_events = [
            "expandindo o time de tecnologia",
            "lançando novos produtos digitais",
            "passando por transformação digital",
            "crescendo rapidamente no mercado",
            "buscando otimizar processos internos"
        ]

        # Dores comuns
        self.pain_points = [
            "a falta de devs senior no time",
            "o custo alto de desenvolvimento interno",
            "a velocidade de entrega de projetos",
            "a qualidade do código entregue",
            "os prazos que não são cumpridos"
        ]

    def load_memory(self):
        """Carrega memória do agente"""
        try:
            import json
            with open("agent_memories/sdr.json", 'r') as f:
                data = json.load(f)
                self.memory = AgentMemory(**data)
        except FileNotFoundError:
            pass

    def save_memory(self):
        """Salva memória do agente"""
        import json
        import os
        os.makedirs("agent_memories", exist_ok=True)
        self.memory.last_run = datetime.now()
        with open("agent_memories/sdr.json", 'w') as f:
            json.dump(self.memory.model_dump(mode='json'), f, indent=2, default=str)

    def prospect(self, company_info: dict) -> Lead:
        """
        Cria um novo lead a partir de informação de prospecção

        Args:
            company_info: Dict com name, company, email, linkedin, etc.

        Returns:
            Lead criado
        """
        lead = Lead(
            name=company_info.get("name", "Contato"),
            company=company_info.get("company", "Empresa"),
            email=company_info.get("email", ""),
            phone=company_info.get("phone"),
            linkedin=company_info.get("linkedin"),
            source=LeadSource.OUTBOUND_PROSPECTING,
            stage=LeadStage.NEW
        )

        lead.add_note(
            f"Lead prospectado via SDR - {company_info.get('source', 'outbound')}",
            agent="SDR Bot"
        )

        crm.add_lead(lead)
        self.memory.total_leads_handled += 1
        self.save_memory()

        return lead

    def create_cold_email(self, lead: Lead, personalization: dict = None) -> str:
        """
        Gera email de abordagem fria personalizado usando IA

        Args:
            lead: Lead a ser abordado
            personalization: Dict com dados para personalização (mantido para compatibilidade)

        Returns:
            Email formatado
        """
        # Tentar gerar mensagem personalizada via IA
        nicho = lead.company  # Usar o nome da empresa como nicho inicialmente
        # Em um cenário real, teríamos informações mais específicas sobre o nicho
        
        try:
            # Gerar mensagem de abordagem personalizada usando o content generator
            personalized_message = generate_sdr_message(
                lead_name=lead.name,
                lead_company=lead.company,
                nicho=nicho
            )
            
            # Formatar como assunto + corpo de email
            email_subject = f"Uma ideia para {lead.company}"
            email_body = personalized_message
            
            # Fallback para método tradicional se a IA falhar significativamente
            if len(email_body.strip()) < 20:  # Muito curta, provavelmente erro
                raise ValueError("Mensagem gerada muito curta")
                
            return f"Assunto: {email_subject}\n\n{email_body}"
        except Exception as e:
            # Fallback para o método tradicional em caso de erro
            # Manter templates existentes como backup
            template = random.choice(self.cold_email_templates)
            
            # Usar personalization fornecida ou valores padrão
            personalization = personalization or {
                "personalization": f"Desenvolvimento para {lead.company}",
                "trigger_event": random.choice(self.trigger_events),
                "value_prop": "escalar desenvolvimento de software com qualidade",
                "similar_company": "uma fintech em São Paulo",
                "result": "3x mais velocidade de entrega",
                "sender": "Seu Nome",
                "topic": f"tech na {lead.company}",
                "pain_point": random.choice(self.pain_points),
                "industry": "tecnologia",
                "source": "LinkedIn",
                "o que você faz na empresa": "seu trabalho",
                "proposta de valor específica": "reduzir custos de desenvolvimento em até 40%"
            }

            email = template.format(
                name=lead.name.split()[0],
                company=lead.company,
                sender=personalization.get("sender", "Seu Nome"),
                **personalization
            )

            return email

    def qualify_initial(self, lead: Lead, response: str) -> dict:
        """
        Qualificação inicial baseada na resposta do lead

        Args:
            lead: Lead que respondeu
            response: Texto da resposta

        Returns:
            Dict com qualificação e próximo passo
        """
        response_lower = response.lower()

        # Sinais de interesse
        interest_signals = [
            "interessante", "sim", "claro", "topo", "agendo",
            "reunião", "call", "conversa", "quero saber mais",
            "me explica", "como funciona", "preço", "valor"
        ]

        interest_score = sum(1 for signal in interest_signals if signal in response_lower)

        # Sinais de desinteresse
        disinterest_signals = [
            "não", "nao", "agora não", "sem interesse", "ocupado",
            "não estamos", "já temos", "fechado", "contratamos"
        ]

        is_disinterested = any(signal in response_lower for signal in disinterest_signals)

        qualification = {
            "interested": interest_score >= 2 and not is_disinterested,
            "score": min(interest_score * 10, 100),
            "next_step": "bdr_handoff" if interest_score >= 2 else "nurture",
            "recommended_action": self._get_recommended_action(interest_score, is_disinterested)
        }

        lead.add_interaction(
            agent="SDR Bot",
            action="initial_qualification",
            details=f"Interest score: {qualification['score']}, Next: {qualification['next_step']}"
        )

        if qualification["interested"]:
            lead.stage = LeadStage.CONTACTED
            self.memory.successful_outcomes += 1

        crm.update_lead(lead)
        self.save_memory()

        return qualification

    def _get_recommended_action(self, interest_score: int, is_disinterested: bool) -> str:
        """Determina ação recomendada baseada no interesse"""
        if is_disinterested:
            return "Arquivar lead e remover da sequência"
        elif interest_score >= 4:
            return "Transferir imediatamente para BDR - lead quente"
        elif interest_score >= 2:
            return "Agendar call de qualificação (15 min)"
        else:
            return "Manter em nurturing - enviar conteúdo em 7 dias"

    def run_sequence(self, leads: list[Lead]) -> list[dict]:
        """
        Executa sequência de prospecção em lote de leads

        Args:
            leads: Lista de leads para prospectar

        Returns:
            Lista de resultados da prospecção
        """
        results = []

        for lead in leads:
            # Gera email personalizado
            email = self.create_cold_email(lead)

            results.append({
                "lead_id": lead.id,
                "lead_name": lead.name,
                "email_sent": True,
                "email_preview": email[:200] + "...",
                "next_action": "await_response"
            })

            lead.add_interaction(
                agent="SDR Bot",
                action="cold_email_sent",
                details="Email de prospecção enviado"
            )

            crm.update_lead(lead)

        self.memory.total_leads_handled += len(leads)
        self.save_memory()

        return results


# Singleton do agente
sdr_agent = SDRAgent()
