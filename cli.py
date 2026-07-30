"""
CLI - Interface Multi-Agent (6 Agentes)
========================================
Interface para gerenciar time comercial completo:
- BDR: Pesquisa nichos no Google
- WhatsApp: Conexão QR Code
- SDR: Abordagem via WhatsApp
- BDR: 10 perguntas de qualificação
- AE: Fechamento
- Builder: Cria sites
- Analyst: QA de sites
- AM: Pós-venda
"""

import click
import json
from datetime import datetime

from orchestrator import orchestrator
from main import crm, LeadStage


@click.group()
def cli():
    """
    🤖 Sistema Multi-Agent para Agência de Tech

    6 Agentes especializados + WhatsApp integrado:
    - BDR: Pesquisa empresas no Google
    - WhatsApp: Conexão via QR Code
    - SDR: Abordagem automática
    - BDR: 10 perguntas de qualificação
    - AE: Fechamento de vendas
    - Builder: Cria sites automaticamente
    - Analyst: QA dos sites
    - AM: Gestão de contas
    """
    pass


# =============================================================================
# COMANDOS BDR - PESQUISA DE NICHOS
# =============================================================================

@cli.group()
def bdr():
    """BDR: Pesquisa e qualificação"""
    pass


@bdr.command()
@click.option('--niche', required=True, help='Nicho para pesquisar (ex: "clínica odontológica")')
@click.option('--location', default='', help='Localização (ex: "São Paulo")')
@click.option('--limit', default=20, help='Limite de resultados')
def search(niche, location, limit):
    """
    Pesquisa empresas de um nicho no Google

    Ex: python cli.py bdr search --niche "clínica odontológica" --location "São Paulo"
    """
    click.echo(f"\n🔍 BDR: Pesquisando {niche} em {location or 'todo Brasil'}...")
    result = orchestrator.search_niche(niche, location, limit)

    click.echo(f"\n✅ Pesquisa concluída!")
    click.echo(f"📊 Empresas encontradas: {result['companies_found']}")
    click.echo(f"📝 Leads criados: {result['leads_created']}")

    if result['leads']:
        click.echo("\n📋 Leads encontrados:")
        for lead in result['leads'][:10]:
            click.echo(f"   • {lead['name']} - {lead['company']} | WhatsApp: {lead['whatsapp']}")
        if len(result['leads']) > 10:
            click.echo(f"   ... e mais {len(result['leads']) - 10}")


# =============================================================================
# COMANDOS WHATSAPP
# =============================================================================

@cli.group()
def whatsapp():
    """WhatsApp: Conexão e mensagens"""
    pass


@whatsapp.command()
def connect():
    """Conecta ao WhatsApp via QR Code"""
    click.echo("\n📱 Conectando ao WhatsApp Web...")
    result = orchestrator.connect_whatsapp()

    if result.get('qr_path'):
        click.echo(f"\n✅ QR Code gerado!")
        click.echo(f"📍 Local: {result['qr_path']}")
        click.echo("\n📱 Escaneie o QR Code com seu WhatsApp:")
        click.echo("   1. Abra o WhatsApp no celular")
        click.echo("   2. Toque em Aparelhos conectados")
        click.echo("   3. Escaneie o QR Code")
    else:
        click.echo(f"❌ Erro: {result.get('error', 'Desconhecido')}")


@whatsapp.command()
@click.argument('lead_id')
def send_message(lead_id):
    """Envia mensagem de prospecção para lead"""
    result = orchestrator.send_sdr_message(lead_id)

    if result.get('success'):
        click.echo(f"\n✅ Mensagem enviada!")
        click.echo(f"📱 Para: {result['phone']}")
        click.echo(f"📝 Preview: {result['message_sent']}")
    else:
        click.echo(f"❌ Erro: {result.get('error', 'Desconhecido')}")


@whatsapp.command()
@click.argument('lead_ids', nargs=-1)
def bulk_send(lead_ids):
    """Envia mensagens em lote"""
    if not lead_ids:
        click.echo("❌ Passe pelo menos um lead_id")
        return

    click.echo(f"\n📱 Enviando mensagens para {len(lead_ids)} leads...")
    results = orchestrator.send_bulk_sdr_messages(list(lead_ids))

    success = sum(1 for r in results if r.get('success'))
    click.echo(f"\n✅ {success}/{len(lead_ids)} mensagens enviadas com sucesso")


# =============================================================================
# COMANDOS DE QUALIFICAÇÃO (10 PERGUNTAS)
# =============================================================================

@cli.group()
def qualification():
    """Qualificação: 10 perguntas de descoberta"""
    pass


@qualification.command()
@click.argument('lead_id')
def questions(lead_id):
    """Gera 10 perguntas para lead"""
    result = orchestrator.send_discovery_questions(lead_id)

    if 'error' in result:
        click.echo(f"❌ {result['error']}")
        return

    click.echo(f"\n❓ 10 PERGUNTAS PARA {result.get('lead_id', lead_id)}")
    click.echo("=" * 60)

    for q in result['questions']:
        click.echo(f"\n{q['id']}. {q['question']}")
        click.echo(f"   Categoria: {q['category']} | Propósito: {q['purpose']}")


@qualification.command()
@click.argument('lead_id')
@click.option('--answers', required=True, help='Respostas em JSON: {"1": "resp", "2": "resp"}')
def process(lead_id, answers):
    """Processa respostas das 10 perguntas"""
    try:
        answers_dict = json.loads(answers)
    except json.JSONDecodeError:
        click.echo("❌ JSON inválido. Use formato: {\"1\": \"resposta\", \"2\": \"resposta\"}")
        return

    result = orchestrator.process_discovery_answers(lead_id, answers_dict)

    if 'error' in result:
        click.echo(f"❌ {result['error']}")
        return

    analysis = result['analysis']
    click.echo(f"\n📊 ANÁLISE DE QUALIFICAÇÃO")
    click.echo("=" * 60)
    click.echo(f"📝 Respostas: {analysis['answers_received']}/10")
    click.echo(f"📈 Score: {analysis['score']}/100")
    click.echo(f"🎯 Status: {analysis['recommendation']}")

    if analysis.get('signals'):
        click.echo("\n📍 Sinais identificados:")
        for signal, value in analysis['signals'].items():
            click.echo(f"   • {signal}: {value}")


# =============================================================================
# COMANDOS DE VENDAS (AE)
# =============================================================================

@cli.group()
def sales():
    """Vendas: Propostas e fechamento"""
    pass


@sales.command()
@click.argument('lead_id')
@click.option('--package', default='project',
              type=click.Choice(['dev_team', 'project', 'consulting']))
def proposal(lead_id, package):
    """Gera proposta comercial"""
    proposal_text = orchestrator.generate_proposal(lead_id, package)

    if proposal_text.startswith("Lead"):
        click.echo(f"❌ {proposal_text}")
        return

    click.echo(proposal_text)


@sales.command()
@click.argument('lead_id')
@click.option('--package', required=True,
              type=click.Choice(['dev_team', 'project', 'consulting']))
@click.option('--value', required=True, type=float)
def close(lead_id, package, value):
    """Registra fechamento de venda"""
    result = orchestrator.close_deal(lead_id, package, value)

    if result.get('success'):
        click.echo(f"\n🎉 VENDA FECHADA!")
        click.echo(f"   Pacote: {package}")
        click.echo(f"   Valor: R$ {value:,.2f}")
        click.echo(f"   Próximo passo: {result['next_step']}")
    else:
        click.echo(f"❌ Erro: {result.get('reason', 'Desconhecido')}")


# =============================================================================
# COMANDOS BUILDER - CRIAÇÃO DE SITES
# =============================================================================

@cli.group()
def builder():
    """Builder: Criação automática de sites"""
    pass


@builder.command()
@click.argument('lead_id')
@click.option('--answers', required=True, help='Respostas em JSON')
@click.option('--references', default='[]', help='Sites de referência em JSON')
def build(lead_id, answers, references):
    """Cria site para lead fechado"""
    try:
        answers_dict = json.loads(answers)
        refs = json.loads(references)
    except json.JSONDecodeError:
        click.echo("❌ JSON inválido")
        return

    result = orchestrator.build_site(lead_id, answers_dict, refs)

    if result.get('success'):
        click.echo(f"\n✅ SITE GERADO!")
        click.echo(f"📁 Local: {result['project_dir']}")
        click.echo(f"📄 Arquivos: {', '.join(result['files'])}")
        click.echo("\n🚀 Próximo passo: python cli.py analyst analyze <lead_id> <site_path>")
    else:
        click.echo(f"❌ Erro: {result.get('error', 'Desconhecido')}")


# =============================================================================
# COMANDOS ANALYST - QA DE SITES
# =============================================================================

@cli.group()
def analyst():
    """Analyst: Quality Assurance de sites"""
    pass


@analyst.command()
@click.argument('lead_id')
@click.argument('site_path')
@click.option('--answers', default='{}', help='Respostas usadas para criar o site')
def analyze(lead_id, site_path, answers):
    """Analisa site criado"""
    try:
        answers_dict = json.loads(answers)
    except json.JSONDecodeError:
        answers_dict = {}

    result = orchestrator.analyze_site(lead_id, site_path, answers_dict)

    if 'error' in result:
        click.echo(f"❌ {result['error']}")
        return

    click.echo(f"\n🔍 ANÁLISE DE SITE")
    click.echo("=" * 60)
    click.echo(f"📊 Score Total: {result['total_score']}/100")
    click.echo(f"✅ Aprovado: {'SIM' if result['approved'] else 'NÃO'}")

    click.echo("\n📋 Scores por categoria:")
    for category, score in result['scores'].items():
        emoji = "✅" if score >= 80 else "⚠️" if score >= 50 else "❌"
        click.echo(f"   {emoji} {category}: {score}")

    if result['issues']:
        click.echo("\n⚠️ Issues encontradas:")
        for issue in result['issues']:
            click.echo(f"   • {issue}")

    if result['recommendations']:
        click.echo("\n💡 Recomendações:")
        for rec in result['recommendations']:
            click.echo(f"   • {rec}")


@analyst.command()
@click.argument('lead_id')
@click.argument('report_path')
def approve(lead_id, report_path):
    """Aprova/reprova site baseado em relatório"""
    try:
        with open(report_path, 'r') as f:
            report = json.load(f)
    except FileNotFoundError:
        click.echo("❌ Relatório não encontrado")
        return

    decision = orchestrator.approve_and_deliver(lead_id, report)

    if decision['approved']:
        click.echo(f"\n✅ SITE APROVADO!")
        click.echo(f"📊 Score: {decision['score']}")
        click.echo(f"📦 {decision['delivery_path']}")
        click.echo(f"🤝 {decision['am_handoff']}")
    else:
        click.echo(f"\n❌ SITE REPROVADO")
        click.echo(f"📊 Score: {decision['score']}")
        click.echo(f"⚠️ Issues: {len(decision.get('issues', []))}")


# =============================================================================
# COMANDOS AM - GESTÃO DE CONTAS
# =============================================================================

@cli.group()
def accounts():
    """AM: Gestão de contas e pós-venda"""
    pass


@accounts.command()
@click.argument('lead_id')
def onboard(lead_id):
    """Inicia onboarding de cliente"""
    result = orchestrator.start_onboarding(lead_id)

    if 'error' in result:
        click.echo(f"❌ {result['error']}")
        return

    click.echo(f"\n✅ ONBOARDING INICIADO!")
    click.echo(f"📧 Sequência: {result['sequence_length']} emails")
    click.echo(f"📱 Primeira mensagem WhatsApp: {'✅' if result['first_message_sent'] else '❌'}")


@accounts.command()
@click.argument('lead_id')
def health(lead_id):
    """Verifica saúde do cliente"""
    result = orchestrator.check_client_health(lead_id)

    if 'error' in result:
        click.echo(f"❌ {result['error']}")
        return

    status_emoji = {'HEALTHY': '✅', 'ATTENTION': '⚠️', 'AT_RISK': '🚨'}
    click.echo(f"\n🏥 SAÚDE DO CLIENTE")
    click.echo(f"Score: {result['health_score']}/100")
    click.echo(f"Status: {status_emoji.get(result['status'], '❓')} {result['status']}")

    if result.get('signals'):
        click.echo("\n📍 Sinais:")
        for signal in result['signals']:
            click.echo(f"   • {signal}")


@accounts.command()
@click.argument('lead_id')
@click.option('--package', default=None, help='Pacote atual')
def upsell(lead_id, package):
    """Identifica oportunidades de upsell"""
    opportunities = orchestrator.find_upsell(lead_id, package)

    if not opportunities:
        click.echo("\n📭 Nenhuma oportunidade de upsell identificada.")
        return

    click.echo(f"\n💰 OPORTUNIDADES DE UPSELL ({len(opportunities)})")
    for i, opp in enumerate(opportunities, 1):
        click.echo(f"\n{i}. {opp['type'].upper()}")
        click.echo(f"   Gatilho: {opp['trigger']}")
        click.echo(f"   Ação: {opp['action']}")


# =============================================================================
# COMANDOS GERAIS
# =============================================================================

@cli.command()
def pipeline():
    """Mostra pipeline completo"""
    status = orchestrator.get_full_pipeline_status()

    click.echo("\n📊 PIPELINE COMERCIAL")
    click.echo("=" * 60)
    click.echo(f"Total de leads: {status['total_leads']}")
    click.echo(f"Leads ativos: {status['active_leads']}")
    click.echo(f"Taxa de conversão: {status['conversion_rate']}%")
    click.echo(f"Sites gerados: {status['sites_generated']}")
    click.echo(f"Sites aprovados: {status['sites_approved']}")

    click.echo("\n📍 Por estágio:")
    stage_emojis = {
        'new': '🆕', 'contacted': '📞', 'qualified': '✅',
        'proposal': '📄', 'negotiation': '💰',
        'closed_won': '🎉', 'closed_lost': '❌'
    }

    for stage, count in status['by_stage'].items():
        emoji = stage_emojis.get(stage, '📍')
        bar = '█' * count if count > 0 else '─'
        click.echo(f"   {emoji} {stage}: {count:3d} {bar}")


@cli.command()
@click.argument('lead_id')
def info(lead_id):
    """Mostra detalhes de lead"""
    from main import crm
    lead = crm.get_lead(lead_id)

    if not lead:
        click.echo("❌ Lead não encontrado")
        return

    click.echo(f"\n{'='*60}")
    click.echo(f"📋 {lead.name} - {lead.company}")
    click.echo(f"{'='*60}")
    click.echo(f"📧 Email: {lead.email}")
    click.echo(f"📱 WhatsApp: {lead.phone or 'N/A'}")
    click.echo(f"📊 Score: {lead.score}/100")
    click.echo(f"📍 Estágio: {lead.stage.value}")

    if lead.interactions:
        click.echo("\n📜 Interações:")
        for interaction in lead.interactions[-10:]:
            click.echo(f"   • [{interaction['timestamp'][:10]}] {interaction['agent']}: {interaction['action']}")


@cli.command()
def agents():
    """Lista todos os agentes"""
    from main import AGENT_CONFIGS

    click.echo("\n🤖 TIME COMERCIAL - 6 AGENTES")
    click.echo("=" * 60)

    agents_info = [
        ("🔍 BDR Bot", "Pesquisa de nichos", "Google search, extração de dados"),
        ("📱 WhatsApp Bot", "Conexão WhatsApp", "QR Code, mensagens automáticas"),
        ("🎯 SDR Bot", "Prospecção", "Abordagem inicial via WhatsApp"),
        ("📊 BDR Bot", "Qualificação", "10 perguntas, framework BANT"),
        ("💼 AE Bot", "Vendas", "Propostas, negociação, fechamento"),
        ("🏗️ Builder Bot", "Sites", "Criação automática de sites"),
        ("🔍 Analyst Bot", "QA", "Análise de qualidade de sites"),
        ("🤝 AM Bot", "Contas", "Onboarding, upsell, retenção")
    ]

    for name, role, tools in agents_info:
        click.echo(f"\n{name}")
        click.echo(f"   Função: {role}")
        click.echo(f"   Tools: {tools}")


if __name__ == '__main__':
    cli()
