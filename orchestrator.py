"""
Orchestrator - Sistema Multi-Agent Comercial (6 Agentes)
=========================================================
Fluxo completo automatizado:

1. BDR pesquisa nicho no Google → extrai empresas com WhatsApp
2. SDR aborda via WhatsApp → qualifica inicial
3. BDR faz 10 perguntas → qualificação profunda
4. AE negocia e fecha venda
5. Builder cria site baseado nas respostas
6. Analyst verifica qualidade do site
7. AM geria cliente pós-venda

Fluxo:
  BDR (pesquisa) → SDR (WhatsApp) → BDR (10 perguntas) → AE (fecha)
                                                      ↓
  AM (pós-venda) ← Analyst (QA) ← Builder (cria site) ←
"""

import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')

import json
import os
from datetime import datetime
from typing import Optional, List
from main import Lead, LeadStage, LeadSource, crm, AGENT_CONFIGS
from agents.sdr import sdr_agent
from agents.bdr import bdr_agent
from agents.ae import ae_agent
from agents.am import am_agent
from agents.whatsapp_agent import whatsapp_agent, WHATSAPP_TEMPLATES
from agents.builder import builder_agent
from agents.analyst import analyst_agent


class Orchestrator:
    """Orquestra o fluxo de 6 agentes"""

    def __init__(self):
        self.agents = {
            "sdr": sdr_agent,
            "bdr": bdr_agent,
            "ae": ae_agent,
            "am": am_agent,
            "whatsapp": whatsapp_agent,
            "builder": builder_agent,
            "analyst": analyst_agent
        }

    # =========================================================================
    # FLUXO DE PESQUISA (BDR)
    # =========================================================================

    def search_niche(self, niche: str, location: str = "", limit: int = 20) -> dict:
        """
        Inicia pesquisa de nicho (BDR)

        Args:
            niche: Nicho para pesquisar (ex: "clínica odontológica")
            location: Localização (ex: "São Paulo")
            limit: Limite de resultados

        Returns:
            Lista de empresas encontradas
        """
        print(f"🔍 BDR: Iniciando pesquisa de {niche} em {location or 'todo Brasil'}...")

        companies = bdr_agent.search_niche(niche, location, limit)

        # Cria leads para cada empresa encontrada
        leads_created = []
        for company in companies:
            lead = Lead(
                name=company.get('name', 'Contato'),
                company=company.get('name', 'Empresa'),
                email=company.get('email', ''),
                phone=company.get('whatsapp') or company.get('phone'),
                source=LeadSource.OUTBOUND_PROSPECTING,
                stage=LeadStage.NEW
            )
            lead.add_note(f"Nicho: {niche}")
            lead.add_note(f"URL: {company.get('url', 'N/A')}")
            lead.add_note(f"Serviços: {', '.join(company.get('services', []))}")

            crm.add_lead(lead)
            leads_created.append({
                "lead_id": lead.id,
                "name": lead.name,
                "company": lead.company,
                "whatsapp": lead.phone
            })

        return {
            "niche": niche,
            "companies_found": len(companies),
            "leads_created": len(leads_created),
            "leads": leads_created
        }

    # =========================================================================
    # FLUXO WHATSAPP (SDR)
    # =========================================================================

    def connect_whatsapp(self) -> dict:
        """Conecta ao WhatsApp via QR Code"""
        result = whatsapp_agent.connect()
        return result

    def send_sdr_message(self, lead_id: str) -> dict:
        """
        Envia mensagem de prospecção via WhatsApp

        Args:
            lead_id: ID do lead

        Returns:
            Status do envio
        """
        lead = crm.get_lead(lead_id)
        if not lead:
            return {"error": "Lead não encontrado"}

        if not lead.phone:
            return {"error": "Lead não tem telefone/WhatsApp"}

        # Template SDR
        template = WHATSAPP_TEMPLATES["sdr_cold"]
        message = template.format(
            name=lead.name.split()[0],
            company=lead.company,
            sender="Seu Nome"
        )

        result = whatsapp_agent.send_message(lead.phone, message)

        if result.get("success"):
            lead.add_interaction(
                agent="SDR Bot (WhatsApp)",
                action="cold_message_sent",
                details=f"Mensagem enviada via WhatsApp"
            )
            lead.stage = LeadStage.CONTACTED
            crm.update_lead(lead)

        return result

    def send_bulk_sdr_messages(self, lead_ids: List[str]) -> List[dict]:
        """Envia mensagens em lote para múltiplos leads"""
        results = []

        for lead_id in lead_ids:
            result = self.send_sdr_message(lead_id)
            results.append(result)

        return results

    # =========================================================================
    # FLUXO DE QUALIFICAÇÃO (BDR - 10 PERGUNTAS)
    # =========================================================================

    def send_discovery_questions(self, lead_id: str) -> dict:
        """
        Envia 10 perguntas de descoberta

        Args:
            lead_id: ID do lead

        Returns:
            Perguntas enviadas
        """
        lead = crm.get_lead(lead_id)
        if not lead:
            return {"error": "Lead não encontrado"}

        questions = bdr_agent.generate_discovery_questions(lead)

        # Formata mensagem com as perguntas
        message = f"""
Olá {lead.name.split()[0]}! 👋

Para eu entender melhor como podemos ajudar a {company}, vou fazer algumas perguntas rápidas:

"""
        for q in questions[:5]:  # Envia primeiras 5 perguntas
            message += f"\n{q['id']}. {q['question']}"

        message += "\n\nPode responder no seu tempo! As outras 5 eu envio depois."

        return {
            "lead_id": lead_id,
            "questions": questions,
            "message_preview": message[:200] + "..."
        }

    def process_discovery_answers(self, lead_id: str, answers: dict) -> dict:
        """
        Processa respostas das 10 perguntas

        Args:
            lead_id: ID do lead
            answers: Dict com id_pergunta: resposta

        Returns:
            Análise das respostas
        """
        lead = crm.get_lead(lead_id)
        if not lead:
            return {"error": "Lead não encontrado"}

        # Salva respostas como notas
        for q_id, answer in answers.items():
            lead.add_note(f"Pergunta {q_id}: {answer}", agent="BDR Bot")

        # Processa respostas
        analysis = bdr_agent.process_answers(lead, answers)

        return {
            "lead_id": lead_id,
            "analysis": analysis,
            "qualified": analysis["score"] >= 50,
            "next_step": "Transferir para AE" if analysis["score"] >= 50 else "Continuar nurturing"
        }

    # =========================================================================
    # FLUXO DE Vendas (AE)
    # =========================================================================

    def generate_proposal(self, lead_id: str, package_type: str = "project") -> str:
        """Gera proposta comercial"""
        return ae_agent.generate_proposal(crm.get_lead(lead_id), package_type)

    def close_deal(self, lead_id: str, package_type: str, value: float) -> dict:
        """Fecha venda"""
        return ae_agent.close_deal(crm.get_lead(lead_id), package_type, value)

    # =========================================================================
    # FLUXO DE CONSTRUÇÃO (BUILDER)
    # =========================================================================

    def build_site(self, lead_id: str, answers: dict, references: list = None) -> dict:
        """
        Cria site baseado nas respostas do lead

        Args:
            lead_id: ID do lead (cliente fechado)
            answers: Respostas das 10 perguntas + informações adicionais
            references: Sites de referência (opcional)

        Returns:
            Site gerado
        """
        lead = crm.get_lead(lead_id)
        if not lead:
            return {"error": "Lead não encontrado"}

        # Coleta informações do lead
        company_info = {
            "company": lead.company,
            "name": lead.name,
            "email": lead.email,
            "phone": lead.phone,
            "whatsapp": lead.phone,
            "address": "A definir"
        }

        # Gera site
        site_result = builder_agent.generate_site(company_info, answers, references)

        if site_result.get("success"):
            lead.add_note(f"Site gerado: {site_result['project_dir']}", agent="Builder Bot")
            crm.update_lead(lead)

        return site_result

    # =========================================================================
    # FLUXO DE ANÁLISE (ANALYST)
    # =========================================================================

    def analyze_site(self, lead_id: str, site_path: str, answers: dict) -> dict:
        """
        Analisa site criado

        Args:
            lead_id: ID do lead
            site_path: Caminho do site gerado
            answers: Respostas usadas para criar o site

        Returns:
            Relatório de análise
        """
        lead = crm.get_lead(lead_id)
        if not lead:
            return {"error": "Lead não encontrado"}

        company_info = {
            "company": lead.company,
            "name": lead.name,
            "email": lead.email,
            "phone": lead.phone
        }

        report = analyst_agent.analyze_site(site_path, company_info, answers)

        # Salva análise no lead
        lead.add_interaction(
            agent="Analyst Bot",
            action="site_analyzed",
            details=f"Score: {report['total_score']}/100, Approved: {report['approved']}"
        )
        crm.update_lead(lead)

        return report

    def approve_and_deliver(self, lead_id: str, report: dict) -> dict:
        """
        Aprova site e prepara entrega

        Args:
            lead_id: ID do lead
            report: Relatório de análise

        Returns:
            Decisão de aprovação e próximos passos
        """
        decision = analyst_agent.approve_site(report)

        if decision["approved"]:
            lead = crm.get_lead(lead_id)
            lead.add_note("✅ Site aprovado e pronto para entrega", agent="Analyst Bot")
            crm.update_lead(lead)

            decision["delivery_path"] = f"Entregar site em: [caminho do projeto]"
            decision["am_handoff"] = "Pronto para AM fazer onboarding"

        return decision

    # =========================================================================
    # FLUXO PÓS-VENDA (AM)
    # =========================================================================

    def start_onboarding(self, lead_id: str) -> dict:
        """Inicia onboarding de cliente"""
        lead = crm.get_lead(lead_id)
        if not lead:
            return {"error": "Lead não encontrado"}

        # Gera sequência de onboarding
        sequence = am_agent.run_onboarding_sequence(lead)

        # Envia primeira mensagem WhatsApp
        template = WHATSAPP_TEMPLATES["am_onboarding"]
        message = template.format(
            name=lead.name.split()[0],
            company=lead.company
        )

        if lead.phone:
            whatsapp_agent.send_message(lead.phone, message)

        return {
            "lead_id": lead_id,
            "onboarding_started": True,
            "sequence_length": len(sequence),
            "first_message_sent": True
        }

    def check_client_health(self, lead_id: str) -> dict:
        """Verifica saúde do cliente"""
        return am_agent.check_health(crm.get_lead(lead_id))

    def find_upsell(self, lead_id: str, current_package: str = None) -> list:
        """Identifica oportunidades de upsell"""
        return am_agent.identify_upsell(crm.get_lead(lead_id), current_package)

    # =========================================================================
    # PIPELINE E RELATÓRIOS
    # =========================================================================

    def get_pipeline(self) -> dict:
        """Retorna pipeline completo"""
        pipeline = {
            "new": [],
            "contacted": [],
            "qualified": [],
            "proposal": [],
            "negotiation": [],
            "closed_won": [],
            "closed_lost": []
        }

        for lead in crm.leads.values():
            stage = lead.stage.value
            if stage in pipeline:
                pipeline[stage].append({
                    "id": lead.id,
                    "name": lead.name,
                    "company": lead.company,
                    "score": lead.score,
                    "whatsapp": lead.phone
                })

        return {
            "summary": {stage: len(leads) for stage, leads in pipeline.items()},
            "pipeline": pipeline
        }

    def get_full_pipeline_status(self) -> dict:
        """Status completo do pipeline com métricas"""
        pipeline = self.get_pipeline()

        total = sum(pipeline["summary"].values())
        won = pipeline["summary"].get("closed_won", 0)
        lost = pipeline["summary"].get("closed_lost", 0)

        return {
            "total_leads": total,
            "active_leads": total - won - lost,
            "conversion_rate": round(won / max(total, 1) * 100, 1),
            "by_stage": pipeline["summary"],
            "sites_generated": self._count_sites(),
            "sites_approved": self._count_approved_sites()
        }

    def _count_sites(self) -> int:
        """Conta sites gerados"""
        if not os.path.exists("generated_sites"):
            return 0
        return len(os.listdir("generated_sites"))

    def _count_approved_sites(self) -> int:
        """Conta sites aprovados"""
        if not os.path.exists("analysis_reports"):
            return 0

        approved = 0
        for report_file in os.listdir("analysis_reports"):
            try:
                with open(f"analysis_reports/{report_file}", 'r') as f:
                    report = json.load(f)
                    if report.get("approved"):
                        approved += 1
            except:
                pass
        return approved


# Singleton
orchestrator = Orchestrator()
