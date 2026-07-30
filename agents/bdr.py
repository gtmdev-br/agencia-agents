"""
Agente BDR - Business Development Representative
================================================
Responsável por: Qualificação profunda e pesquisa de leads

Este agente:
- Pesquisa nichos no Google e extrai empresas com WhatsApp
- Aplica framework BANT (Budget, Authority, Need, Timeline)
- Faz 10 perguntas intuitivas para qualificação
- Transfere leads qualificados para AE
"""

import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')

import re
import json
import os
import time
from datetime import datetime
from typing import Optional, List
from main import Lead, LeadStage, AgentMemory, crm
import requests
from bs4 import BeautifulSoup


class BDRAgent:
    """Agente de Qualificação e Pesquisa de Leads"""

    def __init__(self):
        self.memory = AgentMemory(agent_id="bdr")
        self.load_memory()

        # 10 Perguntas intuitivas para qualificação
        self.discovery_questions = [
            {
                "id": 1,
                "category": "business",
                "question": "Qual é o principal produto/serviço que vocês oferecem?",
                "purpose": "Entender o core business"
            },
            {
                "id": 2,
                "category": "business",
                "question": "Como vocês conseguem novos clientes hoje?",
                "purpose": "Mapear canais de aquisição atuais"
            },
            {
                "id": 3,
                "category": "pain",
                "question": "Qual o maior desafio que vocês enfrentam atualmente com presença digital?",
                "purpose": "Identificar dor principal"
            },
            {
                "id": 4,
                "category": "pain",
                "question": "O que acontece se vocês não resolverem isso nos próximos 6 meses?",
                "purpose": "Criar urgência e entender impacto"
            },
            {
                "id": 5,
                "category": "current_state",
                "question": "Vocês já possuem site? Se sim, qual é?",
                "purpose": "Avaliar estado atual"
            },
            {
                "id": 6,
                "category": "current_state",
                "question": "O que não gostam no site atual (ou o que gostariam de ter)?",
                "purpose": "Entender expectativas"
            },
            {
                "id": 7,
                "category": "references",
                "question": "Tem algum site de referência que vocês gostam? (pode ser de concorrente ou não)",
                "purpose": "Capturar referências visuais"
            },
            {
                "id": 8,
                "category": "budget",
                "question": "Vocês têm um orçamento definido para este projeto?",
                "purpose": "Qualificar budget"
            },
            {
                "id": 9,
                "category": "timeline",
                "question": "Qual é o prazo ideal para ter o site/sistema rodando?",
                "purpose": "Entender timeline"
            },
            {
                "id": 10,
                "category": "authority",
                "question": "Além de você, quem mais participa da decisão de contratação?",
                "purpose": "Identificar decisores"
            }
        ]

        # Critérios de scoring
        self.scoring_criteria = {
            "budget_defined": 25,
            "decision_maker": 25,
            "clear_need": 25,
            "urgent_timeline": 25
        }

        # Headers para requests
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def load_memory(self):
        """Carrega memória do agente"""
        try:
            with open("agent_memories/bdr.json", 'r') as f:
                data = json.load(f)
                self.memory = AgentMemory(**data)
        except FileNotFoundError:
            pass

    def save_memory(self):
        """Salva memória do agente"""
        os.makedirs("agent_memories", exist_ok=True)
        self.memory.last_run = datetime.now()
        with open("agent_memories/bdr.json", 'w') as f:
            json.dump(self.memory.model_dump(mode='json'), f, indent=2, default=str)

    def search_google(self, query: str, num_results: int = 10) -> List[dict]:
        """
        Pesquisa no Google e extrai resultados

        Args:
            query: Termo de busca
            num_results: Número de resultados

        Returns:
            Lista de resultados com título, URL e descrição
        """
        results = []

        try:
            # Usa Google Custom Search API ou scraping
            # Para produção, use API oficial: https://developers.google.com/custom-search/v1/overview

            url = f"https://www.google.com/search?q={query.replace(' ', '+')}&num={num_results}"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')

                for result in soup.select('.g')[:num_results]:
                    title_elem = result.select_one('.tFZCXd')
                    url_elem = result.select_one('a')
                    desc_elem = result.select_one('.VwiC3b')

                    if title_elem and url_elem:
                        results.append({
                            "title": title_elem.get_text(),
                            "url": url_elem.get('href'),
                            "description": desc_elem.get_text() if desc_elem else ""
                        })
        except Exception as e:
            results.append({"error": str(e), "fallback": True})

        return results

    def extract_company_info(self, url: str) -> dict:
        """
        Extrai informações de uma URL (site da empresa)

        Args:
            url: URL do site

        Returns:
            Informações extraídas
        """
        info = {
            "name": "",
            "phone": "",
            "whatsapp": "",
            "email": "",
            "address": "",
            "services": [],
            "about": ""
        }

        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')

            # Extrai nome
            title = soup.find('title')
            if title:
                info["name"] = title.get_text()[:100]

            # Extrai telefones (padrão brasileiro)
            phone_patterns = [
                r'\(?\d{2}\)?\s*\d{4,5}-?\d{4}',
                r'\d{2}\s\d{4,5}-?\d{4}',
                r'\+55\s?\d{2}\s?\d{4,5}-?\d{4}'
            ]
            text = soup.get_text()
            for pattern in phone_patterns:
                phones = re.findall(pattern, text)
                if phones:
                    info["phone"] = phones[0]
                    # Verifica se é WhatsApp (celular)
                    if len(phones[0].replace('-', '').replace(' ', '').replace('(', '').replace(')', '').replace('+', '').replace('55', '')) >= 10:
                        info["whatsapp"] = phones[0]
                    break

            # Extrai email
            email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
            emails = re.findall(email_pattern, text)
            if emails:
                info["email"] = emails[0]

            # Serviços mencionados
            service_keywords = ['desenvolvimento', 'consultoria', 'serviço', 'produto', 'solução']
            for keyword in service_keywords:
                if keyword in text.lower():
                    info["services"].append(keyword)

            info["services"] = list(set(info["services"]))[:5]

        except Exception as e:
            info["error"] = str(e)

        return info

    def search_niche(self, niche: str, location: str = "", limit: int = 20) -> List[dict]:
        """
        Pesquisa empresas de um nicho específico

        Args:
            niche: Nicho de mercado (ex: "clínica odontológica")
            location: Localização (ex: "São Paulo")
            limit: Limite de resultados

        Returns:
            Lista de empresas encontradas
        """
        query = f"{niche} {location} whatsapp contato" if location else f"{niche} whatsapp contato"

        print(f"🔍 Pesquisando no Google: {query}")
        search_results = self.search_google(query, limit)

        companies = []

        for result in search_results:
            if "error" in result:
                continue

            # Extrai informações do site
            company_info = self.extract_company_info(result["url"])

            # Só adiciona se tiver WhatsApp/telefone
            if company_info.get("whatsapp") or company_info.get("phone"):
                companies.append({
                    "name": company_info.get("name", result.get("title", "Empresa")),
                    "url": result.get("url"),
                    "phone": company_info.get("phone"),
                    "whatsapp": company_info.get("whatsapp"),
                    "email": company_info.get("email"),
                    "niche": niche,
                    "services": company_info.get("services", []),
                    "found_at": datetime.now().isoformat()
                })

        # Salva resultados
        os.makedirs("bdr_results", exist_ok=True)
        with open(f"bdr_results/{niche.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.json", 'w') as f:
            json.dump(companies, f, indent=2, default=str)

        self.memory.total_leads_handled += len(companies)
        self.save_memory()

        return companies

    def generate_discovery_questions(self, lead: Lead, context: dict = None) -> List[dict]:
        """
        Gera as 10 perguntas personalizadas para o lead

        Args:
            lead: Lead sendo qualificado
            context: Contexto adicional

        Returns:
            Lista de perguntas
        """
        questions = []

        for q in self.discovery_questions:
            questions.append({
                "id": q["id"],
                "question": q["question"].replace("{company}", lead.company),
                "category": q["category"],
                "purpose": q["purpose"]
            })

        return questions

    def process_answers(self, lead: Lead, answers: dict) -> dict:
        """
        Processa respostas das 10 perguntas

        Args:
            lead: Lead
            answers: Dict com id da pergunta e resposta

        Returns:
            Análise das respostas e score
        """
        analysis = {
            "answers_received": len(answers),
            "completion_rate": len(answers) / 10 * 100,
            "signals": {},
            "score": 0,
            "recommendation": ""
        }

        # Analisa signals por categoria
        categories = {}
        for q in self.discovery_questions:
            answer = answers.get(str(q["id"]), "")
            if answer:
                categories[q["category"]] = answer.lower()

        # Budget signal
        if "budget" in categories:
            budget_text = categories["budget"]
            if any(x in budget_text for x in ["sim", "tenho", "definido", "aprovado", "R$", "real"]):
                analysis["signals"]["budget"] = "positive"
                analysis["score"] += 25
            else:
                analysis["signals"]["budget"] = "negative"

        # Timeline signal
        if "timeline" in categories:
            timeline_text = categories["timeline"]
            if any(x in timeline_text for x in ["urgente", "esse mês", "próximo mês", "semana", "já", "agora"]):
                analysis["signals"]["timeline"] = "urgent"
                analysis["score"] += 25
            elif any(x in timeline_text for x in ["sim", "tenho", "definido"]):
                analysis["signals"]["timeline"] = "defined"
                analysis["score"] += 15

        # Need signal
        if "pain" in str(categories):
            analysis["signals"]["need"] = "identified"
            analysis["score"] += 25

        # Authority signal
        if "authority" in categories:
            authority_text = categories["authority"]
            if any(x in authority_text for x in ["eu", "decido", "assino", "responsável", "sócio"]):
                analysis["signals"]["authority"] = "decision_maker"
                analysis["score"] += 25
            else:
                analysis["signals"]["authority"] = "multi_stakeholder"
                analysis["score"] += 15

        # Recomendação
        if analysis["score"] >= 75:
            analysis["recommendation"] = "LEAD QUENTE - Transferir para AE imediatamente"
            lead.stage = LeadStage.QUALIFIED
        elif analysis["score"] >= 50:
            analysis["recommendation"] = "Lead qualificado - Continuar qualificação"
            lead.stage = LeadStage.CONTACTED
        else:
            analysis["recommendation"] = "Lead frio - Manter em nurturing"
            lead.stage = LeadStage.NEW

        lead.score = analysis["score"]
        lead.add_interaction(
            agent="BDR Bot",
            action="discovery_completed",
            details=f"Score: {analysis['score']}/100, Respostas: {len(answers)}/10"
        )

        crm.update_lead(lead)
        self.save_memory()

        return analysis

    def apply_bant(self, lead: Lead, conversation: str) -> dict:
        """
        Aplica framework BANT na conversa

        Args:
            lead: Lead sendo qualificado
            conversation: Histórico da conversa

        Returns:
            Dict com scores de cada critério BANT
        """
        conversation_lower = conversation.lower()

        # Budget detection
        budget_patterns = [r"orçamento.*\d+", r"R\$\s*\d+", r"[\d\.]+,\d+\s*mil"]
        has_budget = any(re.search(p, conversation_lower) for p in budget_patterns)

        # Authority detection
        has_authority = any(x in conversation_lower for x in ["decido", "assino", "responsável", "sócio", "dono"])

        # Need detection
        need_keywords = ["preciso", "necessário", "urgente", "problema", "desafio", "queremos"]
        has_need = sum(1 for k in need_keywords if k in conversation_lower) >= 2

        # Timeline detection
        timeline_patterns = [r"esse.*mês", r"urgente", r"imediat", r"semana.*que.*vem"]
        has_timeline = any(re.search(p, conversation_lower) for p in timeline_patterns)

        bant_result = {
            "budget": {"identified": has_budget, "score": 25 if has_budget else 0},
            "authority": {"identified": has_authority, "score": 25 if has_authority else 0},
            "need": {"identified": has_need, "score": 25 if has_need else 0},
            "timeline": {"identified": has_timeline, "score": 25 if has_timeline else 0}
        }

        total_score = sum(v["score"] for v in bant_result.values())

        lead.score = total_score
        lead.add_interaction(
            agent="BDR Bot",
            action="bant_qualification",
            details=f"BANT Score: {total_score}/100"
        )

        return {
            "bant": bant_result,
            "total_score": total_score,
            "qualified": total_score >= 50,
            "recommendation": "Transferir para AE" if total_score >= 50 else "Continuar qualificação"
        }

    def handoff_to_ae(self, lead: Lead) -> dict:
        """Prepara handoff para AE"""
        if lead.score < 50:
            return {"success": False, "reason": f"Score insuficiente: {lead.score}"}

        lead.stage = LeadStage.QUALIFIED

        handoff_package = {
            "lead_summary": {
                "name": lead.name,
                "company": lead.company,
                "contact": f"{lead.email} | {lead.phone or 'N/A'}"
            },
            "bant_status": {
                "budget": lead.budget,
                "authority": lead.authority,
                "need": lead.need,
                "timeline": lead.timeline,
                "score": lead.score
            },
            "discovery_answers": lead.notes,
            "recommended_approach": self._get_approach(lead)
        }

        lead.add_interaction(
            agent="BDR Bot",
            action="handoff_to_ae",
            details=f"Lead transferido - Score: {lead.score}"
        )

        crm.update_lead(lead)
        self.save_memory()

        return {"success": True, "handoff": handoff_package}

    def _get_approach(self, lead: Lead) -> str:
        if lead.authority and lead.budget:
            return "Fechamento rápido - decisor com budget"
        elif lead.need:
            return "Focar na dor e criar urgência"
        else:
            return "Qualificação completa necessária"


# Singleton
bdr_agent = BDRAgent()
