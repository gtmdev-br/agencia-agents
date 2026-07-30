"""
Agente AE - Account Executive
=============================
Responsável por: Fechamento de vendas e negociação

Este agente:
- Conduz reuniões de proposta
- Gera propostas comerciais personalizadas
- Negocia termos e condições
- Fecha contratos e faz handoff para AM
"""

from datetime import datetime, timedelta
from typing import Optional
import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')
from main import Lead, LeadStage, AgentMemory, crm


class AEAgent:
    """Agente de Fechamento de Vendas"""

    def __init__(self):
        self.memory = AgentMemory(agent_id="ae")
        self.load_memory()

        # Templates de proposta
        self.proposal_templates = {
            "dev_team": {
                "name": "Squad Dedicado",
                "description": "Time completo de desenvolvimento alocado para seu projeto",
                "components": [
                    {"item": "1 Tech Lead", "value": 15000},
                    {"item": "2 Desenvolvedores Senior", "value": 20000},
                    {"item": "1 Designer UX/UI", "value": 8000},
                    {"item": "Gestão e Metodologia Ágil", "value": 5000}
                ],
                "total": 48000,
                "timeline": "Contrato mínimo 3 meses"
            },
            "project": {
                "name": "Projeto Sob Medida",
                "description": "Desenvolvimento completo do seu produto digital",
                "components": [
                    {"item": "Discovery e UX Research", "value": 8000},
                    {"item": "Design System e UI", "value": 12000},
                    {"item": "Desenvolvimento Frontend", "value": 25000},
                    {"item": "Desenvolvimento Backend", "value": 30000},
                    {"item": "QA e Deploy", "value": 10000}
                ],
                "total": 85000,
                "timeline": "Entrega em 8-12 semanas"
            },
            "consulting": {
                "name": "Consultoria Técnica",
                "description": "Assessoria para decisões técnicas e arquitetura",
                "components": [
                    {"item": "Diagnóstico de Arquitetura", "value": 5000},
                    {"item": "Plano de Modernização", "value": 8000},
                    {"item": "Mentoria do Time (8 sessões)", "value": 6000},
                    {"item": "Revisão de Código", "value": 4000}
                ],
                "total": 23000,
                "timeline": "Engajamento de 4-6 semanas"
            }
        }

        # Objeções comuns e respostas
        self.objection_handlers = {
            "preco": {
                "objection": "Está acima do nosso orçamento",
                "responses": [
                    "Entendo. Vamos explorar opções de escopo que se encaixem melhor?",
                    "O que seria um valor mais adequado para o budget de vocês?",
                    "Posso mostrar o ROI que outros clientes tiveram com esse investimento."
                ]
            },
            "tempo": {
                "objection": "Precisamos de algo mais rápido",
                "responses": [
                    "Vamos priorizar um MVP e entregar valor mais rápido?",
                    "Podemos alocar mais recursos para acelerar o timeline.",
                    "Qual é a data crítica? Vamos trabalhar de trás pra frente."
                ]
            },
            "concorrencia": {
                "objection": "Estamos vendo outras propostas",
                "responses": [
                    "Perfeito! O que você está comparando nas propostas?",
                    "O que te faria escolher a gente em vez dos outros?",
                    "Posso te mostrar cases específicos do seu setor."
                ]
            },
            "decisao": {
                "objection": "Preciso conversar com o sócio/CEO",
                "responses": [
                    "Faz total sentido. Quem mais precisa estar na próxima reunião?",
                    "Posso apresentar diretamente para os decisores?",
                    "Que informações você precisa levar para essa conversa?"
                ]
            }
        }

    def load_memory(self):
        """Carrega memória do agente"""
        try:
            import json
            with open("agent_memories/ae.json", 'r') as f:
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
        with open("agent_memories/ae.json", 'w') as f:
            json.dump(self.memory.model_dump(mode='json'), f, indent=2, default=str)

    def generate_proposal(self, lead: Lead, package_type: str = "project") -> str:
        """
        Gera proposta comercial personalizada

        Args:
            lead: Lead qualificado
            package_type: Tipo de pacote (dev_team, project, consulting)

        Returns:
            Proposta formatada
        """
        package = self.proposal_templates.get(package_type, self.proposal_templates["project"])

        proposal = f"""
# PROPOSTA COMERCIAL
## {package['name']}

**Cliente:** {lead.company}
**Contato:** {lead.name}
**Data:** {datetime.now().strftime('%d/%m/%Y')}
**Validade:** 15 dias

---

## SOBRE O {package['name'].upper()}

{package['description']}

### Investimento

| Item | Valor |
|------|-------|
"""
        for component in package["components"]:
            proposal += f"| {component['item']} | R$ {component['value']:,.2f} |\n"

        proposal += f"| **TOTAL** | **R$ {package['total']:,.2f}** |\n"
        proposal += f"\n**Condições:** {package['timeline']}\n"
        proposal += "\n### Forma de Pagamento\n"
        proposal += "- 40% na assinatura\n"
        proposal += "- 60% parcelado conforme marcos do projeto\n"
        proposal += "- Ou 100% à vista com 5% de desconto\n"

        proposal += f"""

---

## PRÓXIMOS PASSOS

1. **Aceite desta proposta** → Assinatura digital
2. **Kickoff meeting** → Alinhamento de expectativas
3. **Discovery** → Imersão no seu negócio
4. **Início do projeto** → Mão na massa!

---

## DÚVIDAS?

Fico à disposição para ajustar qualquer detalhe.

**Assinado:** Seu Nome
**Email:** seu.email@agencia.com
**WhatsApp:** (11) 99999-9999
"""

        return proposal

    def handle_objection(self, objection_type: str, context: str = "") -> dict:
        """
        Lida com objeções de venda

        Args:
            objection_type: Tipo de objeção (preco, tempo, concorrencia, decisao)
            context: Contexto adicional da objeção

        Returns:
            Respostas sugeridas para lidar com a objeção
        """
        handler = self.objection_handlers.get(objection_type.lower())

        if not handler:
            return {
                "success": False,
                "message": "Objeção não reconhecida. Use: preco, tempo, concorrencia, decisao"
            }

        return {
            "success": True,
            "objection": handler["objection"],
            "suggested_responses": handler["responses"],
            "tip": self._get_objection_tip(objection_type)
        }

    def _get_objection_tip(self, objection_type: str) -> str:
        """Dica para lidar com tipo de objeção"""
        tips = {
            "preco": "Foque em valor e ROI, não em preço. Mostre casos de sucesso.",
            "tempo": "Seja honesto sobre capacidade. Melhor entregar bem do que rápido e mal.",
            "concorrencia": "Não fale mal da concorrência. Diferencie-se positivamente.",
            "decisao": "Facilite o processo interno do cliente. Dê materiais de apoio."
        }
        return tips.get(objection_type, "Ouça ativamente e valide a preocupação do cliente.")

    def create_negotiation_plan(self, lead: Lead) -> str:
        """
        Cria plano de negociação para lead

        Args:
            lead: Lead em negociação

        Returns:
            Plano de negociação personalizado
        """
        # Análise do lead
        urgency = "Alta" if lead.timeline and "urgente" in lead.timeline.lower() else "Normal"
        budget_status = "Definido" if lead.budget else "A investigar"

        plan = f"""
# PLANO DE NEGOCIAÇÃO - {lead.company}

## Perfil da Negociação
- **Urgência:** {urgency}
- **Budget:** {budget_status}
- **Decisor:** {"Sim" if lead.authority else "Não identificado"}
- **Score:** {lead.score}/100

## Estratégia Recomendada
"""
        if urgency == "Alta" and lead.authority:
            plan += """
✅ **Fechamento Rápido**
- Agendar call de fechamento esta semana
- Preparar contrato prévio
- Oferecer condição especial para assinatura rápida
"""
        elif not lead.authority:
            plan += """
⚠️ **Envolvimento de Decisores**
- Solicitar reunião com todos os stakeholders
- Preparar material executivo (1-pager)
- Focar em ROI e business case
"""
        elif budget_status == "A investigar":
            plan += """
🔍 **Investigação de Budget**
- Qualificar orçamento antes de propor
- Apresentar ranges de investimento
- Explorar flexibilidade de escopo
"""
        else:
            plan += """
📋 **Abordagem Consultiva**
- Entender critérios de decisão
- Mapear processo de compra
- Alinhar expectativas de timeline
"""

        plan += f"""

## Histórico de Interações
"""
        for interaction in lead.interactions[-5:]:
            plan += f"- {interaction['timestamp'][:10]}: {interaction['action']}\n"

        return plan

    def close_deal(self, lead: Lead, package_type: str, value: float) -> dict:
        """
        Registra fechamento de venda

        Args:
            lead: Lead sendo fechado
            package_type: Pacote vendido
            value: Valor do contrato

        Returns:
            Resultado do fechamento
        """
        if lead.stage != LeadStage.QUALIFIED and lead.stage != LeadStage.NEGOTIATION:
            return {
                "success": False,
                "reason": f"Lead não está em estágio adequado (atual: {lead.stage.value})"
            }

        lead.stage = LeadStage.CLOSED_WON
        lead.add_note(f"Venda fechada: {package_type} - R$ {value:,.2f}", agent="AE Bot")
        lead.add_interaction(
            agent="AE Bot",
            action="deal_closed",
            details=f"Pacote: {package_type}, Valor: R$ {value:,.2f}"
        )

        crm.update_lead(lead)

        self.memory.total_leads_handled += 1
        self.memory.successful_outcomes += 1
        self.save_memory()

        return {
            "success": True,
            "message": f"Venda fechada com sucesso!",
            "lead_id": lead.id,
            "package": package_type,
            "value": value,
            "next_step": "Handoff para Account Manager"
        }

    def handoff_to_am(self, lead: Lead) -> dict:
        """
        Prepara handoff para Account Manager

        Args:
            lead: Lead fechado (CLOSED_WON)

        Returns:
            Pacote de handoff completo
        """
        if lead.stage != LeadStage.CLOSED_WON:
            return {
                "success": False,
                "reason": "Apenas leads CLOSED_WON podem ser transferidos para AM"
            }

        handoff_package = {
            "client_info": {
                "name": lead.name,
                "company": lead.company,
                "email": lead.email,
                "phone": lead.phone,
                "linkedin": lead.linkedin
            },
            "deal_info": {
                "package": "A definir no kickoff",
                "value": "A definir no contrato",
                "closed_date": datetime.now().isoformat()
            },
            "context": {
                "needs": lead.need,
                "timeline": lead.timeline,
                "stakeholders": "Decisor identificado" if lead.authority else "A mapear",
                "expectations": "A documentar no kickoff"
            },
            "all_interactions": lead.interactions,
            "all_notes": lead.notes
        }

        lead.add_interaction(
            agent="AE Bot",
            action="handoff_to_am",
            details="Cliente transferido para pós-venda"
        )

        crm.update_lead(lead)

        return {
            "success": True,
            "handoff": handoff_package
        }


# Singleton do agente
ae_agent = AEAgent()
