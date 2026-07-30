"""
Agente AM - Account Manager
===========================
Responsável por: Gestão de contas, upsell e retenção

Este agente:
- Acompanha saúde do cliente pós-venda
- Identifica oportunidades de upsell/cross-sell
- Coleta testimonials e cases
- Reativa clientes inativos ou em churn risk
"""

from datetime import datetime, timedelta
from typing import Optional
import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')
from main import Lead, LeadStage, AgentMemory, crm


class AMAgent:
    """Agente de Gestão de Contas e Retenção"""

    def __init__(self):
        self.memory = AgentMemory(agent_id="am")
        self.load_memory()

        # Templates de comunicação pós-venda
        self.onboarding_sequence = [
            {
                "day": 0,
                "subject": "🎉 Bem-vindo! Vamos começar com o pé direito",
                "template": """
Olá {name},

Seja bem-vindo à nossa agência! Estamos muito felizes em parceria com a {company}.

Nos próximos dias você vai receber:
✅ Convite para o kickoff meeting
✅ Acesso ao nosso portal do cliente
✅ Contato do seu ponto focal dedicado

Enquanto isso, já pode ir pensando em:
- Quais são suas 3 principais prioridades?
- Quem são os stakeholders do seu lado?
- Existe alguma data importante que devemos considerar?

Qualquer dúvida, estou à disposição!

Abraço,
{sender}
                """
            },
            {
                "day": 7,
                "subject": "Como está sendo a primeira semana?",
                "template": """
Olá {name},

Já faz uma semana que começamos juntos! Queria saber:

1. Como está sendo sua experiência até agora?
2. O kickoff meeting tirou suas dúvidas?
3. Tem algo que podemos melhorar?

Seu feedback é super importante para nós.

Abraço,
{sender}
                """
            },
            {
                "day": 30,
                "subject": "Primeiro mês completo! 🎯",
                "template": """
Olá {name},

Que mês incrível! Vamos celebrar as conquistas:

📊 Entregas do mês:
- {deliveries}

🎯 Próximos passos:
- {next_steps}

Tem algum feedback ou ajuste que quer compartilhar?

Abraço,
{sender}
                """
            }
        ]

        # Sinais de churn risk
        self.churn_signals = [
            "não respondeu",
            "adiou reunião",
            "reclamação",
            "atraso pagamento",
            "mudou stakeholder",
            "concorrente",
            "insatisfeito",
            "cancelamento",
            "pause",
            "reduzir escopo"
        ]

        # Gatilhos de upsell
        self.upsell_triggers = {
            "dev_team": ["projeto adicional", "novo produto", "expansão", "nova feature"],
            "project": ["manutenção", "evolução", "nova fase", "scale"],
            "consulting": ["implementação", "mão na massa", "time dedicado"]
        }

    def load_memory(self):
        """Carrega memória do agente"""
        try:
            import json
            with open("agent_memories/am.json", 'r') as f:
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
        with open("agent_memories/am.json", 'w') as f:
            json.dump(self.memory.model_dump(mode='json'), f, indent=2, default=str)

    def check_health(self, lead: Lead) -> dict:
        """
        Avalia saúde do cliente

        Args:
            lead: Cliente para avaliar

        Returns:
            Score de saúde e sinais identificados
        """
        health_score = 100
        signals = []
        recommendations = []

        # Analisa interações recentes
        if lead.interactions:
            last_interaction = lead.interactions[-1]
            days_since = (datetime.now() - datetime.fromisoformat(last_interaction["timestamp"])).days

            if days_since > 30:
                health_score -= 20
                signals.append(f"Sem interação há {days_since} dias")
                recommendations.append("Agendar check-in proativo")

            if days_since > 60:
                health_score -= 20
                signals.append("Cliente inativo há mais de 2 meses")
                recommendations.append("Ação de reativação urgente")

        # Analisa notas por sinais de churn
        for note in lead.notes:
            note_lower = note.get("content", "").lower()
            for signal in self.churn_signals:
                if signal in note_lower:
                    health_score -= 15
                    signals.append(f"Sinal de risco detectado: {signal}")

        # Analisa estágio
        if lead.stage == LeadStage.CHURNED:
            health_score = 0
            signals.append("Cliente churned")
        elif lead.stage == LeadStage.CLOSED_LOST:
            health_score = 20
            signals.append("Oportunidade perdida")

        health_score = max(0, min(100, health_score))

        # Classificação
        if health_score >= 80:
            status = "HEALTHY"
        elif health_score >= 50:
            status = "ATTENTION"
        else:
            status = "AT_RISK"

        result = {
            "health_score": health_score,
            "status": status,
            "signals": signals,
            "recommendations": recommendations if recommendations else ["Manter rotina normal de acompanhamento"]
        }

        lead.add_interaction(
            agent="AM Bot",
            action="health_check",
            details=f"Health score: {health_score}/100 - {status}"
        )

        crm.update_lead(lead)

        return result

    def identify_upsell(self, lead: Lead, current_package: str = None) -> list[dict]:
        """
        Identifica oportunidades de upsell/cross-sell

        Args:
            lead: Cliente para analisar
            current_package: Pacote atual do cliente

        Returns:
            Lista de oportunidades identificadas
        """
        opportunities = []

        # Analisa interações por gatilhos de upsell
        all_text = " ".join([
            str(i.get("details", "")) for i in lead.interactions
        ]) + " ".join([
            str(n.get("content", "")) for n in lead.notes
        ])
        all_text_lower = all_text.lower()

        # Verifica gatilhos por pacote
        if current_package:
            triggers = self.upsell_triggers.get(current_package, [])
            for trigger in triggers:
                if trigger in all_text_lower:
                    opportunities.append({
                        "type": "expansion",
                        "trigger": trigger,
                        "recommendation": f"Cliente demonstrou interesse em {trigger}",
                        "action": "Propor expansão de escopo"
                    })

        # Upsell baseado no estágio
        if lead.stage == LeadStage.CLOSED_WON:
            opportunities.append({
                "type": "retainer",
                "trigger": "pós-projeto",
                "recommendation": "Propor contrato de manutenção/evolução",
                "action": "Apresentar pacote de retainer mensal"
            })

        # Cross-sell baseado em necessidades
        if lead.need:
            need_lower = lead.need.lower()
            if "manutenção" in need_lower or "suporte" in need_lower:
                opportunities.append({
                    "type": "support",
                    "trigger": "necessidade de suporte",
                    "recommendation": "Pacote de suporte contínuo",
                    "action": "Propor SLA de suporte"
                })

        self.memory.total_leads_handled += 1
        if opportunities:
            self.memory.successful_outcomes += 1
        self.save_memory()

        return opportunities

    def generate_testimonial_request(self, lead: Lead) -> str:
        """
        Gera pedido de testimonial

        Args:
            lead: Cliente para pedir testimonial

        Returns:
            Template de pedido de testimonial
        """
        template = f"""
Assunto: {lead.name}, uma favorzinha rápida? 🙏

Olá {lead.name},

Espero que esteja tudo bem!

Estou entrando em contato porque estamos atualizando nosso portfólio e
lembrei imediatamente do trabalho que fizemos para a {company}.

Você teria 5 minutinhos para nos dar um feedback rápido?

Sei que seu tempo é valioso, então é só responder essas 3 perguntinhas:

1. Como era a situação da {company} antes de trabalhar conosco?
2. O que mudou depois do nosso projeto?
3. Você recomendaria nosso trabalho para outros negócios como o seu?

Seu feedback vai nos ajudar muito a levar nosso trabalho para mais empresas!

Como agradecimento, queremos oferecer um desconto de 10% no próximo projeto.

O que acha?

Abraço,
{sender}
        """

        return template.format(
            name=lead.name.split()[0],
            company=lead.company,
            sender="Seu Nome"
        )

    def reactivation_campaign(self, lead: Lead) -> dict:
        """
        Cria campanha de reativação para cliente inativo

        Args:
            lead: Cliente inativo

        Returns:
            Plano de reativação
        """
        health = self.check_health(lead)

        if health["status"] != "AT_RISK" and lead.stage != LeadStage.CHURNED:
            return {
                "success": False,
                "reason": "Cliente não está em risco ou churned"
            }

        campaign = {
            "lead": lead.name,
            "company": lead.company,
            "current_status": health["status"],
            "sequence": [
                {
                    "day": 1,
                    "action": "Email pessoal - 'Sentimos sua falta'",
                    "channel": "email"
                },
                {
                    "day": 3,
                    "action": "Mensagem no LinkedIn",
                    "channel": "linkedin"
                },
                {
                    "day": 7,
                    "action": "Ligação telefônica",
                    "channel": "phone"
                },
                {
                    "day": 14,
                    "action": "Email com oferta especial",
                    "channel": "email"
                },
                {
                    "day": 30,
                    "action": "Último contato - encerrar se sem resposta",
                    "channel": "email"
                }
            ],
            "offer_suggestion": "20% de desconto em novo projeto ou upgrade gratuito",
            "success_criteria": "Qualquer resposta positiva ou agendamento de reunião"
        }

        lead.add_interaction(
            agent="AM Bot",
            action="reactivation_campaign_started",
            details=f"Campanha de reativação iniciada - Status: {health['status']}"
        )

        crm.update_lead(lead)
        self.save_memory()

        return {
            "success": True,
            "campaign": campaign
        }

    def onboarding_checklist(self, lead: Lead) -> str:
        """
        Gera checklist de onboarding para novo cliente

        Args:
            lead: Cliente recém-fechado

        Returns:
            Checklist de onboarding
        """
        checklist = f"""
# CHECKLIST DE ONBOARDING - {lead.company}

## Pré-Kickoff
- [ ] Contrato assinado e arquivado
- [ ] Primeiro pagamento confirmado
- [ ] Stakeholders mapeados
- [ ] Acesso ao portal do cliente enviado
- [ ] Slack/WhatsApp de projeto criado

## Kickoff Meeting
- [ ] Agenda enviada com antecedência
- [ ] Apresentação da agência preparada
- [ ] Apresentação do cliente solicitada
- [ ] Roteiro de discovery preparado
- [ ] Gravação configurada

## Pós-Kickoff
- [ ] Ata de reunião enviada
- [ ] Próximos passos documentados
- [ ] Cronograma inicial compartilhado
- [ ] Ferramentas de gestão configuradas
- [ ] Primeiro sprint planejado

## Follow-up (30 dias)
- [ ] Check-in de satisfação agendado
- [ ] Métricas de sucesso definidas
- [ ] Próximas fases discutidas

---

**Cliente:** {lead.name} ({lead.company})
**Data de início:** {datetime.now().strftime('%d/%m/%Y')}
**Account Manager:** Seu Nome
        """

        return checklist

    def run_onboarding_sequence(self, lead: Lead) -> list[dict]:
        """
        Gera sequência completa de onboarding

        Args:
            lead: Cliente para onboarding

        Returns:
            Lista de ações de onboarding
        """
        sequence = []

        for step in self.onboarding_sequence:
            sequence.append({
                "day": step["day"],
                "subject": step["subject"],
                "content": step["template"].format(
                    name=lead.name.split()[0],
                    company=lead.company,
                    sender="Seu Nome",
                    deliveries="A definir",
                    next_steps="A definir"
                )
            })

        lead.add_interaction(
            agent="AM Bot",
            action="onboarding_sequence_generated",
            details=f"Sequência de {len(sequence)} emails gerada"
        )

        self.memory.total_leads_handled += 1
        self.save_memory()

        return sequence


# Singleton do agente
am_agent = AMAgent()
