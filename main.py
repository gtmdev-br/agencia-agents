"""
Sistema Multi-Agent para Time Comercial de Agência de Tech
==========================================================
Arquitetura: 4 agentes especializados (SDR, BDR, AE, AM) + Orchestrator

Cada agente possui:
- Persona e especialidade definida
- Sistema de memória contextual
- Ferramentas específicas por função
- Pipeline de decisão baseado em regras
"""

import json
import uuid
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class LeadStage(Enum):
    """Estágios do funil comercial"""
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"
    CHURNED = "churned"


class LeadSource(Enum):
    """Origem dos leads"""
    INBOUND_WEBSITE = "inbound_website"
    INBOUND_LINKEDIN = "inbound_linkedin"
    OUTBOUND_PROSPECTING = "outbound_prospecting"
    REFERRAL = "referral"
    EVENT = "event"


class Lead(BaseModel):
    """Modelo de Lead compartilhado entre agentes"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    company: str
    email: str
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    source: LeadSource = LeadSource.INBOUND_WEBSITE
    stage: LeadStage = LeadStage.NEW
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # Qualificação BANT
    budget: Optional[str] = None
    authority: bool = False
    need: Optional[str] = None
    timeline: Optional[str] = None

    # Score e notas
    score: int = 0
    notes: list = Field(default_factory=list)

    # Histórico de interações
    interactions: list = Field(default_factory=list)

    def add_interaction(self, agent: str, action: str, details: str):
        """Registra interação no histórico do lead"""
        self.interactions.append({
            "timestamp": datetime.now().isoformat(),
            "agent": agent,
            "action": action,
            "details": details
        })
        self.updated_at = datetime.now()

    def add_note(self, note: str, agent: str = "system"):
        """Adiciona nota ao lead"""
        self.notes.append({
            "timestamp": datetime.now().isoformat(),
            "agent": agent,
            "content": note
        })


class AgentMemory(BaseModel):
    """Memória compartilhada entre execuções de um agente"""
    agent_id: str
    total_leads_handled: int = 0
    successful_outcomes: int = 0
    last_run: Optional[datetime] = None
    custom_data: dict = Field(default_factory=dict)


class AgentConfig(BaseModel):
    """Configuração de cada agente"""
    name: str
    role: str
    description: str
    personality: str
    tools: list[str]
    triggers: list[str]
    handoff_to: Optional[str] = None


# Configurações dos 4 agentes
AGENT_CONFIGS = {
    "sdr": AgentConfig(
        name="SDR Bot",
        role="Sales Development Representative",
        description="Prospecção ativa e qualificação inicial de leads",
        personality="Persuasivo, direto, focado em volume e velocidade",
        tools=["linkedin_scraper", "email_sender", "lead_scorer"],
        triggers=["new_outbound_lead", "cold_start"],
        handoff_to="bdr"
    ),
    "bdr": AgentConfig(
        name="BDR Bot",
        role="Business Development Representative",
        description="Qualificação profunda de leads inbound",
        personality="Analítico, metódico, focado em qualidade",
        tools=["bant_qualifier", "lead_scorer", "calendar_scheduler"],
        triggers=["new_inbound_lead", "sdr_handoff"],
        handoff_to="ae"
    ),
    "ae": AgentConfig(
        name="AE Bot",
        role="Account Executive",
        description="Fechamento de vendas e negociação",
        personality="Consultivo, confiante, focado em conversão",
        tools=["proposal_generator", "contract_creator", "meeting_scheduler"],
        triggers=["bdr_handoff", "ready_to_close"],
        handoff_to="am"
    ),
    "am": AgentConfig(
        name="AM Bot",
        role="Account Manager",
        description="Gestão de contas, upsell e retenção",
        personality="Relacional, prestativo, focado em LTV",
        tools=["health_checker", "upsell_identifier", "testimonial_collector"],
        triggers=["closed_won", "renewal_approaching", "churn_risk"],
        handoff_to=None
    )
}


class CRM:
    """Sistema simples de CRM para gerenciar leads"""

    def __init__(self, storage_path: str = "crm_data.json"):
        self.storage_path = storage_path
        self.leads: dict[str, Lead] = {}
        self.load()

    def add_lead(self, lead: Lead) -> Lead:
        """Adiciona novo lead ao CRM"""
        self.leads[lead.id] = lead
        self.save()
        return lead

    def get_lead(self, lead_id: str) -> Optional[Lead]:
        """Busca lead por ID"""
        return self.leads.get(lead_id)

    def update_lead(self, lead: Lead) -> Lead:
        """Atualiza lead existente"""
        self.leads[lead.id] = lead
        self.save()
        return lead

    def get_leads_by_stage(self, stage: LeadStage) -> list[Lead]:
        """Filtra leads por estágio"""
        return [l for l in self.leads.values() if l.stage == stage]

    def get_leads_by_agent(self, agent_name: str) -> list[Lead]:
        """Retorna leads que precisam de ação de um agente específico"""
        # Lógica simplificada - na prática seria mais complexa
        if agent_name == "SDR Bot":
            return self.get_leads_by_stage(LeadStage.NEW)
        elif agent_name == "BDR Bot":
            return [l for l in self.leads.values() if l.stage == LeadStage.CONTACTED]
        elif agent_name == "AE Bot":
            return [l for l in self.leads.values() if l.stage == LeadStage.QUALIFIED]
        elif agent_name == "AM Bot":
            return self.get_leads_by_stage(LeadStage.CLOSED_WON)
        return []

    def save(self):
        """Persiste dados em JSON"""
        data = {
            "leads": {
                k: v.model_dump(mode='json') for k, v in self.leads.items()
            }
        }
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)

    def load(self):
        """Carrega dados do JSON"""
        try:
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
                for lead_id, lead_data in data.get("leads", {}).items():
                    self.leads[lead_id] = Lead(**lead_data)
        except FileNotFoundError:
            pass  # Começa vazio


# Instância global do CRM
crm = CRM()
