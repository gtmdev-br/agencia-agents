"""
Agente Analista - Quality Assurance de Sites
=============================================
Responsável por: Analisar sites criados e verificar conformidade

Este agente:
- Verifica se o site bate com as informações do cliente
- Analisa qualidade técnica (SEO, performance, acessibilidade)
- Compara com sites de referência (se fornecido)
- Gera relatório de aprovação/reprovação
"""

import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')

import json
import os
import re
from datetime import datetime
from typing import Optional, List
from main import AgentMemory
from bs4 import BeautifulSoup


class AnalystAgent:
    """Agente de Análise e Quality Assurance"""

    def __init__(self):
        self.memory = AgentMemory(agent_id="analyst")
        self.load_memory()

        # Critérios de análise
        self.analysis_criteria = {
            "content_match": {
                "weight": 30,
                "checks": [
                    "Nome da empresa presente",
                    "Informações de contato corretas",
                    "Serviços alinhados com o negócio",
                    "Descrição coerente com respostas"
                ]
            },
            "technical": {
                "weight": 25,
                "checks": [
                    "HTML semântico válido",
                    "Meta tags presentes",
                    "Responsividade implementada",
                    "JavaScript funcional"
                ]
            },
            "design": {
                "weight": 20,
                "checks": [
                    "Cores consistentes",
                    "Tipografia legível",
                    "Espaçamento adequado",
                    "Hierarquia visual clara"
                ]
            },
            "seo": {
                "weight": 15,
                "checks": [
                    "Title tag otimizada",
                    "Meta description presente",
                    "Headings estruturados (H1, H2, H3)",
                    "Alt text em imagens"
                ]
            },
            "conversion": {
                "weight": 10,
                "checks": [
                    "CTAs visíveis e claros",
                    "Link do WhatsApp funcional",
                    "Formulário de contato presente",
                    "Prova social (testimonials)"
                ]
            }
        }

    def load_memory(self):
        """Carrega memória do agente"""
        try:
            with open("agent_memories/analyst.json", 'r') as f:
                data = json.load(f)
                self.memory = AgentMemory(**data)
        except FileNotFoundError:
            pass

    def save_memory(self):
        """Salva memória do agente"""
        os.makedirs("agent_memories", exist_ok=True)
        self.memory.last_run = datetime.now()
        with open("agent_memories/analyst.json", 'w') as f:
            json.dump(self.memory.model_dump(mode='json'), f, indent=2, default=str)

    def analyze_site(self, site_path: str, client_info: dict, answers: dict) -> dict:
        """
        Analisa site criado e verifica conformidade

        Args:
            site_path: Caminho para o site gerado
            client_info: Informações do cliente
            answers: Respostas das 10 perguntas

        Returns:
            Relatório completo de análise
        """
        report = {
            "site_path": site_path,
            "analyzed_at": datetime.now().isoformat(),
            "scores": {},
            "total_score": 0,
            "approved": False,
            "issues": [],
            "recommendations": [],
            "details": {}
        }

        # Lê o HTML
        html_path = os.path.join(site_path, "index.html")
        if not os.path.exists(html_path):
            return {
                "error": "Arquivo index.html não encontrado",
                "approved": False
            }

        with open(html_path, 'r', encoding='utf-8') as f:
            html_content = f.read()

        soup = BeautifulSoup(html_content, 'html.parser')

        # 1. Content Match (30 pontos)
        content_score = self._analyze_content_match(soup, client_info, answers)
        report["scores"]["content_match"] = content_score

        # 2. Technical (25 pontos)
        technical_score = self._analyze_technical(soup, site_path)
        report["scores"]["technical"] = technical_score

        # 3. Design (20 pontos) - análise básica via CSS
        design_score = self._analyze_design(html_content)
        report["scores"]["design"] = design_score

        # 4. SEO (15 pontos)
        seo_score = self._analyze_seo(soup)
        report["scores"]["seo"] = seo_score

        # 5. Conversion (10 pontos)
        conversion_score = self._analyze_conversion(soup)
        report["scores"]["conversion"] = conversion_score

        # Calcula score total ponderado
        total = (
            content_score * 0.30 +
            technical_score * 0.25 +
            design_score * 0.20 +
            seo_score * 0.15 +
            conversion_score * 0.10
        )
        report["total_score"] = round(total, 1)
        report["approved"] = total >= 70

        # Gera issues e recomendações
        report["issues"] = self._generate_issues(report["scores"])
        report["recommendations"] = self._generate_recommendations(report["scores"])

        # Salva relatório
        os.makedirs("analysis_reports", exist_ok=True)
        report_path = f"analysis_reports/report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        self.memory.total_leads_handled += 1
        if report["approved"]:
            self.memory.successful_outcomes += 1
        self.save_memory()

        return report

    def _analyze_content_match(self, soup, client_info: dict, answers: dict) -> float:
        """Analisa se conteúdo bate com informações do cliente"""
        score = 100
        text = soup.get_text().lower()

        # Verifica nome da empresa
        company_name = client_info.get('company', '').lower()
        if company_name and company_name not in text:
            score -= 20

        # Verifica informações de contato
        if client_info.get('phone') and client_info['phone'] not in text:
            score -= 10

        if client_info.get('email') and client_info['email'] not in text:
            score -= 10

        # Verifica seções básicas
        sections_expected = ['início', 'serviços', 'sobre', 'contato']
        sections_found = sum(1 for s in sections_expected if s in text)
        if sections_found < len(sections_expected):
            score -= (len(sections_expected) - sections_found) * 5

        return max(0, score)

    def _analyze_technical(self, soup, site_path: str) -> float:
        """Analisa qualidade técnica"""
        score = 100

        # HTML semântico
        semantic_tags = ['header', 'nav', 'main', 'section', 'footer']
        found_tags = sum(1 for tag in semantic_tags if soup.find(tag))
        if found_tags < 3:
            score -= 15

        # Meta tags
        if not soup.find('meta', charset=True):
            score -= 10
        if not soup.find('meta', attrs={'name': 'viewport'}):
            score -= 10

        # CSS presente
        css_path = os.path.join(site_path, 'styles.css')
        if not os.path.exists(css_path):
            score -= 15

        # JS presente
        js_path = os.path.join(site_path, 'script.js')
        if not os.path.exists(js_path):
            score -= 10

        # DOCTYPE
        if not soup.find_all(string=re.compile(r'^DOCTYPE')):
            score -= 10

        return max(0, score)

    def _analyze_design(self, html_content: str) -> float:
        """Analisa aspectos de design"""
        score = 100

        # Verifica se tem CSS inline ou externo
        if '<link' not in html_content and '<style' not in html_content:
            score -= 30

        # Verifica variáveis CSS (organização)
        if ':root' in html_content or 'var(--' in html_content:
            score += 10  # Bônus por organização

        # Verifica classes CSS
        class_count = len(re.findall(r'class="[^"]+"', html_content))
        if class_count < 10:
            score -= 15

        return max(0, min(100, score))

    def _analyze_seo(self, soup) -> float:
        """Analisa otimização SEO"""
        score = 100

        # Title tag
        if not soup.find('title') or not soup.find('title').get_text().strip():
            score -= 25

        # Meta description
        desc = soup.find('meta', attrs={'name': 'description'})
        if not desc or not desc.get('content'):
            score -= 25

        # H1
        if not soup.find('h1'):
            score -= 20

        # Hierarchy H1 -> H2 -> H3
        h1_count = len(soup.find_all('h1'))
        if h1_count > 1:
            score -= 10  # Apenas 1 H1 por página

        # Open Graph tags
        og_tags = soup.find_all('meta', attrs={'property': re.compile(r'^og:')})
        if len(og_tags) < 3:
            score -= 10

        return max(0, score)

    def _analyze_conversion(self, soup) -> float:
        """Analisa elementos de conversão"""
        score = 100

        # WhatsApp link
        whatsapp_links = soup.find_all('a', href=re.compile(r'wa\.me|whatsapp\.com'))
        if not whatsapp_links:
            score -= 25

        # CTA buttons
        cta_buttons = soup.find_all(class_=re.compile(r'btn|button|cta', re.I))
        if not cta_buttons:
            score -= 20

        # Contact form
        form = soup.find('form')
        if not form:
            score -= 20

        # Testimonials/prova social
        testimonials = soup.find_all(class_=re.compile(r'testimonial|review|depoimento', re.I))
        if not testimonials:
            score -= 15

        return max(0, score)

    def _generate_issues(self, scores: dict) -> List[str]:
        """Gera lista de issues encontrados"""
        issues = []

        if scores.get("content_match", 100) < 80:
            issues.append("Conteúdo não está totalmente alinhado com informações do cliente")

        if scores.get("technical", 100) < 80:
            issues.append("Problemas técnicos identificados (HTML/CSS/JS)")

        if scores.get("seo", 100) < 80:
            issues.append("SEO precisa de melhorias")

        if scores.get("conversion", 100) < 80:
            issues.append("Elementos de conversão insuficientes")

        return issues

    def _generate_recommendations(self, scores: dict) -> List[str]:
        """Gera recomendações de melhoria"""
        recommendations = []

        if scores.get("seo", 100) < 90:
            recommendations.append("Adicionar mais meta tags e melhorar estrutura de headings")

        if scores.get("conversion", 100) < 90:
            recommendations.append("Incluir mais CTAs e prova social (testimonials reais)")

        if scores.get("design", 100) < 90:
            recommendations.append("Refinar espaçamento e hierarquia visual")

        recommendations.append("Testar em múltiplos dispositivos antes de publicar")
        recommendations.append("Configurar Google Analytics e Search Console")

        return recommendations

    def compare_with_reference(self, site_path: str, reference_url: str) -> dict:
        """
        Compara site criado com site de referência

        Args:
            site_path: Caminho do site gerado
            reference_url: URL do site de referência

        Returns:
            Comparação entre os sites
        """
        import requests
        from bs4 import BeautifulSoup

        comparison = {
            "similarities": [],
            "differences": [],
            "recommendations": []
        }

        try:
            # Analisa referência
            response = requests.get(reference_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
            ref_soup = BeautifulSoup(response.text, 'html.parser')

            # Compara estrutura
            ref_sections = len(ref_soup.find_all('section'))
            site_sections = 0

            html_path = os.path.join(site_path, 'index.html')
            if os.path.exists(html_path):
                with open(html_path, 'r') as f:
                    site_soup = BeautifulSoup(f.read(), 'html.parser')
                    site_sections = len(site_soup.find_all('section'))

            if ref_sections == site_sections:
                comparison["similarities"].append("Mesmo número de seções")
            else:
                comparison["differences"].append(
                    f"Número de seções: Referência={ref_sections}, Site={site_sections}"
                )

        except Exception as e:
            comparison["error"] = str(e)

        return comparison

    def approve_site(self, report: dict) -> dict:
        """
        Aprova ou reprova site baseado na análise

        Args:
            report: Relatório de análise

        Returns:
            Decisão de aprovação
        """
        if report.get("total_score", 0) >= 70:
            return {
                "approved": True,
                "message": "✅ Site aprovado! Pronto para publicação.",
                "score": report["total_score"],
                "next_step": "Enviar para cliente ou publicar"
            }
        else:
            return {
                "approved": False,
                "message": "❌ Site precisa de ajustes antes de publicar.",
                "score": report["total_score"],
                "issues": report.get("issues", []),
                "next_step": "Enviar de volta para o Builder com feedback"
            }


# Singleton
analyst_agent = AnalystAgent()
