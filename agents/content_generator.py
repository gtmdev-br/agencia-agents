"""
Content Generator Agent - Integração com o serviço saas-ia
Gera conteúdo personalizado usando IA para melhorar o funcionamento dos outros agentes
"""

import requests
import json
from typing import Dict, Any, Optional
from datetime import datetime
import logging

# Configuração do serviço saas-ia
SAAS_IA_URL = "http://localhost:3000"
SAAS_IA_TIMEOUT = 30

class ContentGeneratorAgent:
    """Agente responsável por gerar conteúdo usando IA para suportar outros agentes"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.service_url = SAAS_IA_URL
        self.timeout = SAAS_IA_TIMEOUT
    
    def _call_saas_ia(self, nicho: str, objetivo: str, plataforma: str, estilo: str) -> Optional[str]:
        """
        Chama o serviço saas-ia para geração de conteúdo
        
        Args:
            nicho: Nicho de mercado
            objetivo: Objetivo do conteúdo
            plataforma: Plataforma onde será usado
            estilo: Estilo desejado
            
        Returns:
            Conteúdo gerado ou None em caso de erro
        """
        try:
            payload = {
                "nicho": nicho,
                "objetivo": objetivo,
                "plataforma": plataforma,
                "estilo": estilo
            }
            
            response = requests.post(
                f"{self.service_url}/generate",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("result")
            else:
                self.logger.error(f"Erro ao chamar saas-ia: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Erro de conexão com saas-ia: {str(e)}")
            return None
        except Exception as e:
            self.logger.error(f"Erro inesperado ao chamar saas-ia: {str(e)}")
            return None
    
    def generate_outreach_message(self, lead_name: str, lead_company: str, nicho: str) -> str:
        """
        Gera mensagem de abordagem personalizada para SDR/BDR
        """
        objetivo = f"Iniciar conversa com {lead_name} da {lead_company} para apresentar nossos serviços"
        plataforma = "WhatsApp"
        estilo = "profissional, amistoso e direto"
        
        content = self._call_saas_ia(nicho, objetivo, plataforma, estilo)
        if content:
            # Personalizar com nome da pessoa e empresa
            personalized_content = content.replace("{nome}", lead_name.split()[0] if lead_name else "there")
            personalized_content = personalized_content.replace("{empresa}", lead_company if lead_company else "sua empresa")
            return personalized_content
        else:
            # Fallback caso o serviço falhe
            return f"Olá {lead_name.split()[0] if lead_name else ''}! Tudo bem? Vi que vocês atuam em {nicho} e gostaria de entender como podemos ajudar {lead_company} a melhorar seus resultados online. Quando seria um bom momento para uma rápida conversa?"
    
    def generate_proposal_section(self, lead_name: str, lead_company: str, nicho: str, service_type: str) -> str:
        """
        Gera seção de proposta personalizada para AE
        """
        objetivo = f"Criar seção de proposta personalizada para {lead_company} sobre serviços de {service_type}"
        plataforma = "documento"
        estilo = "profissional, persuasivo e detalhado"
        
        content = self._call_saas_ia(nicho, objetivo, plataforma, estilo)
        if content:
            return f"""
**Proposta Personalizada para {lead_company}**

{content}

*Observação: Esta seção foi gerada com base nas características específicas do seu negócio em {nicho} e pode ser ajustada conforme suas necessidades.*
            """.strip()
        else:
            # Fallback
            return f"""
**Proposta para {lead_company}**

Entendendo que {lead_company} atua no segmento de {nicho}, propomos nossos serviços de {service_type} focados em:
- Aumentar sua visibilidade online
- Melhorar a conversão de leads
- Otimizar seus processos de marketing digital
            """.strip()
    
    def generate_website_content_suggestions(self, company_info: Dict[str, str], answers: Dict[str, Any]) -> Dict[str, str]:
        """
        Gera sugestões de conteúdo para o site baseado nas respostas do discovery
        """
        nicho = company_info.get("nicho", "negócios")
        objetivo = "Criar conteúdo persuasivo para website"
        plataforma = "website"
        estilo = "profissional, claro e orientado para conversão"
        
        # Extrair informações relevantes das respostas
        business_description = answers.get("business_description", "")
        target_audience = answers.get("target_audience", "")
        main_goal = answers.get("main_goal", "")
        
        # Gerar conteúdo para diferentes seções do site
        sections = {}
        
        # Hero section
        hero_objetivo = f"Criar título e subtítulo impactante para hero section do site"
        hero_content = self._call_saas_ia(nicho, hero_objetivo, plataforma, estilo)
        sections["hero"] = hero_content or f"Transforme seu {nicho} com soluções digitais personalizadas"
        
        # About section
        about_objetivo = f"Criar descrição da empresa baseada nas informações fornecidas"
        about_content = self._call_saas_ia(nicho, about_objetivo, plataforma, estilo)
        sections["about"] = about_content or f"{company_info.get('company', 'Nossa empresa')} especializada em {nicho}"
        
        # Services section
        services_objetivo = f"Listar serviços principais para empresa de {nicho}"
        services_content = self._call_saas_ia(nicho, services_objetivo, plataforma, estilo)
        sections["services"] = services_content or "Consultoria, desenvolvimento e otimização digital"
        
        # Call to action
        cta_objetivo = f"Criar chamada para ação persuasiva"
        cta_content = self._call_saas_ia(nicho, cta_objetivo, plataforma, estilo)
        sections["cta"] = cta_content or "Fale conosco e transforme seu negócio"
        
        return sections
    
    def generate_follow_up_sequence(self, lead_name: str, lead_company: str, nicho: str, stage: str) -> list:
        """
        Gera sequência de follow-up para o AM agente
        """
        follow_ups = []
        
        # Primeiro follow-up (3 dias após entrega)
        objetivo1 = f"Criar mensagem de follow-up inicial após entrega de projeto"
        plataforma1 = "WhatsApp"
        estilo1 = "amistoso, prestativo e proativo"
        content1 = self._call_saas_ia(nicho, objetivo1, plataforma1, estilo1)
        follow_ups.append({
            "day": 3,
            "message": content1 or f"Olá {lead_name}! Tudo bem? Espero que esteja gostando do novo site. Disponível para qualquer ajuste ou dúvida que tenha.",
            "type": "check_in"
        })
        
        # Segundo follow-up (7 dias após)
        objetivo2 = f"Criar mensagem sugerindo otimizações ou novos serviços"
        objetivo2 = f"Criar mensagem de upsell suave para serviços adicionais"
        content2 = self._call_saas_ia(nicho, objetivo2, plataforma1, estilo1)
        follow_ups.append({
            "day": 7,
            "message": content2 or f"Olá {lead_name}! Após uma semana com o site no ar, percebemos algumas oportunidades de melhoria que podem aumentar ainda mais seus resultados. Que tal uma conversa rápida?",
            "type": "upsell_opportunity"
        })
        
        # Terceiro follow-up (14 dias após)
        objetivo3 = f"Criar mensagem de check-in de performance"
        objetivo3 = f"Criar mensagem solicitando feedback e depoimento"
        content3 = self._call_saas_ia(nicho, objetivo3, plataforma1, estilo1)
        follow_ups.append({
            "day": 14,
            "message": content3 or f"Olá {lead_name}! Já faz duas semanas que seu site está no ar. Como estão os resultados? Poderíamos agendar uma reunião para revisão de performance?",
            "type": "performance_review"
        })
        
        return follow_ups

# Instância global para uso fácil
content_generator = ContentGeneratorAgent()

# Funções de conveniência para uso pelos outros agentes
def generate_sdr_message(lead_name: str, lead_company: str, nicho: str) -> str:
    """Função de conveniência para gerar mensagem SDR"""
    return content_generator.generate_outreach_message(lead_name, lead_company, nicho)

def generate_ae_proposal_section(lead_name: str, lead_company: str, nicho: str, service_type: str) -> str:
    """Função de conveniência para gerar seção de proposta AE"""
    return content_generator.generate_proposal_section(lead_name, lead_company, nicho, service_type)

def generate_website_suggestions(company_info: Dict[str, str], answers: Dict[str, Any]) -> Dict[str, str]:
    """Função de conveniência para gerar sugestões de site"""
    return content_generator.generate_website_content_suggestions(company_info, answers)

def generate_am_follow_ups(lead_name: str, lead_company: str, nicho: str, stage: str) -> list:
    """Função de conveniência para gerar follow-ups AM"""
    return content_generator.generate_follow_up_sequence(lead_name, lead_company, nicho, stage)

if __name__ == "__main__":
    # Teste rápido do agente
    print("Testando Content Generator Agent...")
    
    # Teste de mensagem SDR
    sdr_msg = generate_sdr_message("João", "Clinica Sorriso", "clinicas odontologicas")
    print("Mensagem SDR:", sdr_msg)
    print()
    
    # Teste de proposta AE
    ae_section = generate_ae_proposal_section("João", "Clinica Sorriso", "clinicas odontologicas", "marketing digital")
    print("Seção de Proposta AE:", ae_section)
    print()
    
    # Teste de sugestões de website
    company_info = {"company": "Clinica Sorriso", "nicho": "clinicas odontologicas"}
    answers = {
        "business_description": "Clinica odontológica familiar com 10 anos de experiência",
        "target_audience": "Famílias com crianças e adultos que buscam tratamento odontológico de qualidade",
        "main_goal": "Aumentar número de agendamentos online"
    }
    suggestions = generate_website_suggestions(company_info, answers)
    print("Sugestões de Website:")
    for section, content in suggestions.items():
        print(f"  {section}: {content}")
    print()
    
    # Teste de follow-ups AM
    follow_ups = generate_am_follow_ups("João", "Clinica Sorriso", "clinicas odontologicas", "pós-venda")
    print("Sequência de Follow-up AM:")
    for fu in follow_ups:
        print(f"  Dia {fu['day']}: {fu['message']}")