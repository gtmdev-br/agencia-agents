"""
Agente Builder - Construtor de Sites
=====================================
Responsável por: Criar sites frontend responsivos automaticamente

Este agente:
- Gera sites HTML/CSS/JS responsivos (mobile-first)
- Baseia-se nas 10 perguntas do BDR + referências do cliente
- Cria sites otimizados para SEO e performance
- Exporta código pronto para hospedar
"""

import sys
sys.path.insert(0, '/Users/gustavo/agencia-agents')

import json
import os
from datetime import datetime
from typing import Optional, List
from main import AgentMemory
from jinja2 import Template


class BuilderAgent:
    """Agente de Construção de Sites"""

    def __init__(self):
        self.memory = AgentMemory(agent_id="builder")
        self.load_memory()
        self.output_dir = "generated_sites"

    def load_memory(self):
        """Carrega memória do agente"""
        try:
            with open("agent_memories/builder.json", 'r') as f:
                data = json.load(f)
                self.memory = AgentMemory(**data)
        except FileNotFoundError:
            pass

    def save_memory(self):
        """Salva memória do agente"""
        os.makedirs("agent_memories", exist_ok=True)
        self.memory.last_run = datetime.now()
        with open("agent_memories/builder.json", 'w') as f:
            json.dump(self.memory.model_dump(mode='json'), f, indent=2, default=str)

    def generate_site(self, company_info: dict, answers: dict, references: list = None) -> dict:
        """
        Gera site completo baseado nas informações

        Args:
            company_info: Dados da empresa (nome, nicho, etc)
            answers: Respostas das 10 perguntas
            references: Sites de referência (opcional)

        Returns:
            Dict com arquivos gerados
        """
        # Cria pasta do projeto
        project_name = company_info.get('company', 'site').lower().replace(' ', '_')
        project_dir = f"{self.output_dir}/{project_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        os.makedirs(project_dir, exist_ok=True)

        # Gera HTML
        html_content = self._generate_html(company_info, answers)
        with open(f"{project_dir}/index.html", 'w', encoding='utf-8') as f:
            f.write(html_content)

        # Gera CSS
        css_content = self._generate_css(company_info)
        with open(f"{project_dir}/styles.css", 'w', encoding='utf-8') as f:
            f.write(css_content)

        # Gera JS
        js_content = self._generate_js(company_info)
        with open(f"{project_dir}/script.js", 'w', encoding='utf-8') as f:
            f.write(js_content)

        # Gera README com instruções
        readme = self._generate_readme(company_info, project_dir)
        with open(f"{project_dir}/README.md", 'w', encoding='utf-8') as f:
            f.write(readme)

        self.memory.total_leads_handled += 1
        self.memory.successful_outcomes += 1
        self.save_memory()

        return {
            "success": True,
            "project_dir": project_dir,
            "files": ["index.html", "styles.css", "script.js", "README.md"],
            "message": f"Site gerado em: {project_dir}"
        }

    def _generate_html(self, company: dict, answers: dict) -> str:
        """Gera HTML do site"""

        template = Template('''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{{ description }}">
    <meta name="keywords" content="{{ keywords }}">
    <meta name="author" content="{{ company }}">
    <meta name="theme-color" content="{{ primary_color }}">

    <!-- Open Graph / Social Media -->
    <meta property="og:type" content="website">
    <meta property="og:title" content="{{ company }}">
    <meta property="og:description" content="{{ description }}">

    <title>{{ company }} - {{ tagline }}</title>

    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">

    <!-- Styles -->
    <link rel="stylesheet" href="styles.css">

    <!-- Favicon (placeholder) -->
    <link rel="icon" type="image/png" href="data:image/png;base64,iVBORw0KGgo=">
</head>
<body>
    <!-- Header -->
    <header class="header">
        <nav class="nav container">
            <a href="#" class="logo">{{ company }}</a>
            <button class="nav-toggle" aria-label="Menu">
                <span></span>
                <span></span>
                <span></span>
            </button>
            <ul class="nav-menu">
                <li><a href="#home" class="nav-link">Início</a></li>
                <li><a href="#services" class="nav-link">Serviços</a></li>
                <li><a href="#about" class="nav-link">Sobre</a></li>
                <li><a href="#contact" class="nav-link">Contato</a></li>
            </ul>
        </nav>
    </header>

    <!-- Hero Section -->
    <section id="home" class="hero">
        <div class="container">
            <h1 class="hero-title">{{ tagline }}</h1>
            <p class="hero-subtitle">{{ description }}</p>
            <div class="hero-cta">
                <a href="https://wa.me/{{ whatsapp }}" class="btn btn-primary">
                    <svg class="icon" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/>
                    </svg>
                    Falar no WhatsApp
                </a>
                <a href="#contact" class="btn btn-secondary">Orçamento</a>
            </div>
        </div>
    </section>

    <!-- Services Section -->
    <section id="services" class="services">
        <div class="container">
            <h2 class="section-title">Nossos Serviços</h2>
            <div class="services-grid">
                {% for service in services %}
                <div class="service-card">
                    <div class="service-icon">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
                        </svg>
                    </div>
                    <h3>{{ service.name }}</h3>
                    <p>{{ service.description }}</p>
                </div>
                {% endfor %}
            </div>
        </div>
    </section>

    <!-- About Section -->
    <section id="about" class="about">
        <div class="container">
            <h2 class="section-title">Sobre a {{ company }}</h2>
            <div class="about-content">
                <div class="about-text">
                    <p>{{ about }}</p>
                </div>
                <div class="about-stats">
                    <div class="stat">
                        <span class="stat-number">+{{ clients }}</span>
                        <span class="stat-label">Clientes Atendidos</span>
                    </div>
                    <div class="stat">
                        <span class="stat-number">+{{ projects }}</span>
                        <span class="stat-label">Projetos Entregues</span>
                    </div>
                    <div class="stat">
                        <span class="stat-number">{{ years }}</span>
                        <span class="stat-label">Anos de Experiência</span>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- Testimonials (placeholder) -->
    <section class="testimonials">
        <div class="container">
            <h2 class="section-title">O que Dizem Nossos Clientes</h2>
            <div class="testimonials-grid">
                <div class="testimonial-card">
                    <p class="testimonial-text">"Excelente trabalho! Superou nossas expectativas."</p>
                    <p class="testimonial-author">- Cliente Satisfeito</p>
                </div>
            </div>
        </div>
    </section>

    <!-- Contact Section -->
    <section id="contact" class="contact">
        <div class="container">
            <h2 class="section-title">Entre em Contato</h2>
            <div class="contact-content">
                <form class="contact-form" id="contactForm">
                    <div class="form-group">
                        <label for="name">Nome</label>
                        <input type="text" id="name" name="name" required>
                    </div>
                    <div class="form-group">
                        <label for="email">Email</label>
                        <input type="email" id="email" name="email" required>
                    </div>
                    <div class="form-group">
                        <label for="phone">Telefone</label>
                        <input type="tel" id="phone" name="phone" required>
                    </div>
                    <div class="form-group">
                        <label for="message">Mensagem</label>
                        <textarea id="message" name="message" rows="4" required></textarea>
                    </div>
                    <button type="submit" class="btn btn-primary">Enviar Mensagem</button>
                </form>

                <div class="contact-info">
                    <div class="contact-item">
                        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/>
                            <circle cx="12" cy="10" r="3"/>
                        </svg>
                        <span>{{ address }}</span>
                    </div>
                    <div class="contact-item">
                        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07 19.5 19.5 0 01-6-6 19.79 19.79 0 01-3.07-8.67A2 2 0 014.11 2h3a2 2 0 012 1.72 12.84 12.84 0 00.7 2.81 2 2 0 01-.45 2.11L8.09 9.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45 12.84 12.84 0 002.81.7A2 2 0 0122 16.92z"/>
                        </svg>
                        <span>{{ phone }}</span>
                    </div>
                    <div class="contact-item">
                        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                            <polyline points="22,6 12,13 2,6"/>
                        </svg>
                        <span>{{ email }}</span>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- Footer -->
    <footer class="footer">
        <div class="container">
            <p>&copy; {{ year }} {{ company }}. Todos os direitos reservados.</p>
        </div>
    </footer>

    <!-- Scripts -->
    <script src="script.js"></script>
</body>
</html>''')

        # Dados para o template
        services = [
            {"name": "Serviço Principal", "description": "Descrição do serviço principal da empresa"},
            {"name": "Consultoria", "description": "Consultoria especializada para seu negócio"},
            {"name": "Suporte Dedicado", "description": "Atendimento personalizado quando você precisar"}
        ]

        return template.render(
            company=company.get('company', 'Empresa'),
            tagline=answers.get('tagline', 'Soluções em Tecnologia'),
            description=answers.get('description', 'Especialistas em transformar seu negócio digital'),
            whatsapp=company.get('whatsapp', '5511999999999'),
            services=services,
            about=answers.get('about', 'Somos uma empresa dedicada a oferecer as melhores soluções...'),
            clients=answers.get('clients', '100'),
            projects=answers.get('projects', '500'),
            years=answers.get('years', '5'),
            address=company.get('address', 'São Paulo - SP'),
            phone=company.get('phone', '(11) 99999-9999'),
            email=company.get('email', 'contato@empresa.com'),
            primary_color=answers.get('primary_color', '#2563eb'),
            year=datetime.now().year
        )

    def _generate_css(self, company: dict) -> str:
        """Gera CSS responsivo mobile-first"""

        primary_color = company.get('primary_color', '#2563eb')

        return f'''/* Variáveis CSS */
:root {{
    --primary: {primary_color};
    --primary-dark: #1d4ed8;
    --secondary: #64748b;
    --dark: #1e293b;
    --light: #f8fafc;
    --white: #ffffff;
    --success: #10b981;
    --font-main: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --transition: all 0.3s ease;
}}

/* Reset */
* {{
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}}

html {{
    scroll-behavior: smooth;
}}

body {{
    font-family: var(--font-main);
    line-height: 1.6;
    color: var(--dark);
    background: var(--white);
}}

.container {{
    width: 100%;
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}}

/* Header */
.header {{
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    background: var(--white);
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    z-index: 1000;
}}

.nav {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1rem 20px;
}}

.logo {{
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--primary);
    text-decoration: none;
}}

.nav-menu {{
    display: flex;
    list-style: none;
    gap: 2rem;
}}

.nav-link {{
    color: var(--dark);
    text-decoration: none;
    font-weight: 500;
    transition: var(--transition);
}}

.nav-link:hover {{
    color: var(--primary);
}}

.nav-toggle {{
    display: none;
    flex-direction: column;
    background: none;
    border: none;
    cursor: pointer;
    gap: 5px;
}}

.nav-toggle span {{
    width: 25px;
    height: 3px;
    background: var(--dark);
    transition: var(--transition);
}}

/* Hero Section */
.hero {{
    padding: 150px 20px 80px;
    background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
    color: var(--white);
    text-align: center;
}}

.hero-title {{
    font-size: clamp(2rem, 5vw, 3.5rem);
    font-weight: 700;
    margin-bottom: 1rem;
}}

.hero-subtitle {{
    font-size: clamp(1rem, 2vw, 1.25rem);
    margin-bottom: 2rem;
    opacity: 0.9;
}}

.hero-cta {{
    display: flex;
    flex-wrap: wrap;
    gap: 1rem;
    justify-content: center;
}}

/* Buttons */
.btn {{
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 1rem 2rem;
    border-radius: 50px;
    font-weight: 600;
    text-decoration: none;
    transition: var(--transition);
    border: none;
    cursor: pointer;
    font-size: 1rem;
}}

.btn-primary {{
    background: var(--white);
    color: var(--primary);
}}

.btn-primary:hover {{
    transform: translateY(-2px);
    box-shadow: 0 10px 30px rgba(0,0,0,0.2);
}}

.btn-secondary {{
    background: transparent;
    color: var(--white);
    border: 2px solid var(--white);
}}

.btn-secondary:hover {{
    background: var(--white);
    color: var(--primary);
}}

.icon {{
    width: 20px;
    height: 20px;
}}

/* Services */
.services {{
    padding: 80px 20px;
    background: var(--light);
}}

.section-title {{
    text-align: center;
    font-size: clamp(1.75rem, 4vw, 2.5rem);
    margin-bottom: 3rem;
    color: var(--dark);
}}

.services-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 2rem;
}}

.service-card {{
    background: var(--white);
    padding: 2rem;
    border-radius: 15px;
    text-align: center;
    transition: var(--transition);
    box-shadow: 0 4px 15px rgba(0,0,0,0.05);
}}

.service-card:hover {{
    transform: translateY(-5px);
    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
}}

.service-icon {{
    width: 60px;
    height: 60px;
    margin: 0 auto 1.5rem;
    color: var(--primary);
}}

.service-icon svg {{
    width: 100%;
    height: 100%;
}}

.service-card h3 {{
    font-size: 1.25rem;
    margin-bottom: 1rem;
}}

.service-card p {{
    color: var(--secondary);
}}

/* About */
.about {{
    padding: 80px 20px;
}}

.about-content {{
    display: grid;
    gap: 3rem;
}}

.about-text {{
    font-size: 1.1rem;
    line-height: 1.8;
    color: var(--secondary);
}}

.about-stats {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 2rem;
}}

.stat {{
    text-align: center;
    padding: 1.5rem;
    background: var(--light);
    border-radius: 10px;
}}

.stat-number {{
    display: block;
    font-size: 2.5rem;
    font-weight: 700;
    color: var(--primary);
}}

.stat-label {{
    color: var(--secondary);
    font-size: 0.9rem;
}}

/* Testimonials */
.testimonials {{
    padding: 80px 20px;
    background: var(--light);
}}

.testimonials-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 2rem;
}}

.testimonial-card {{
    background: var(--white);
    padding: 2rem;
    border-radius: 15px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.05);
}}

.testimonial-text {{
    font-style: italic;
    color: var(--secondary);
    margin-bottom: 1rem;
}}

.testimonial-author {{
    font-weight: 600;
    color: var(--dark);
}}

/* Contact */
.contact {{
    padding: 80px 20px;
}}

.contact-content {{
    display: grid;
    gap: 3rem;
}}

.contact-form {{
    display: grid;
    gap: 1.5rem;
}}

.form-group {{
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
}}

.form-group label {{
    font-weight: 500;
    color: var(--dark);
}}

.form-group input,
.form-group textarea {{
    padding: 1rem;
    border: 2px solid #e2e8f0;
    border-radius: 10px;
    font-size: 1rem;
    font-family: inherit;
    transition: var(--transition);
}}

.form-group input:focus,
.form-group textarea:focus {{
    outline: none;
    border-color: var(--primary);
}}

.contact-info {{
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
}}

.contact-item {{
    display: flex;
    align-items: center;
    gap: 1rem;
}}

.contact-item .icon {{
    width: 24px;
    height: 24px;
    color: var(--primary);
}}

/* Footer */
.footer {{
    background: var(--dark);
    color: var(--white);
    text-align: center;
    padding: 2rem 20px;
}}

/* Mobile Responsive */
@media (max-width: 768px) {{
    .nav-menu {{
        position: fixed;
        top: 70px;
        left: -100%;
        width: 100%;
        background: var(--white);
        flex-direction: column;
        padding: 2rem;
        gap: 1rem;
        transition: var(--transition);
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    }}

    .nav-menu.active {{
        left: 0;
    }}

    .nav-toggle {{
        display: flex;
    }}

    .hero-cta {{
        flex-direction: column;
        align-items: center;
    }}

    .btn {{
        width: 100%;
        justify-content: center;
    }}
}}

/* Tablet */
@media (min-width: 768px) {{
    .about-content {{
        grid-template-columns: 1fr 1fr;
        align-items: center;
    }}

    .contact-content {{
        grid-template-columns: 1fr 1fr;
    }}
}}
'''

    def _generate_js(self, company: dict) -> str:
        """Gera JavaScript do site"""

        return '''// Menu Mobile
const navToggle = document.querySelector('.nav-toggle');
const navMenu = document.querySelector('.nav-menu');

navToggle.addEventListener('click', () => {
    navMenu.classList.toggle('active');
});

// Fechar menu ao clicar em link
document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', () => {
        navMenu.classList.remove('active');
    });
});

// Scroll suave para links internos
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Header com sombra ao scroll
const header = document.querySelector('.header');
window.addEventListener('scroll', () => {
    if (window.scrollY > 50) {
        header.style.boxShadow = '0 4px 20px rgba(0,0,0,0.15)';
    } else {
        header.style.boxShadow = '0 2px 10px rgba(0,0,0,0.1)';
    }
});

// Formulário de contato
const contactForm = document.getElementById('contactForm');
if (contactForm) {
    contactForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const formData = new FormData(contactForm);
        const data = Object.fromEntries(formData);

        // Aqui você pode integrar com seu backend ou serviço de email
        // Por enquanto, apenas simula o envio
        alert('Mensagem enviada com sucesso! Entraremos em contato em breve.');
        contactForm.reset();

        // Exemplo: enviar para WhatsApp
        // const whatsappMsg = `Olá! Me chamo ${data.name}, meu email é ${data.email}. ${data.message}`;
        // window.open(`https://wa.me/5511999999999?text=${encodeURIComponent(whatsappMsg)}`);
    });
}

// Animação de entrada dos elementos (Intersection Observer)
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Aplica animação em elementos
document.querySelectorAll('.service-card, .stat, .testimonial-card').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(30px)';
    el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    observer.observe(el);
});

// Contador animado para estatísticas
const animateCounters = () => {
    const counters = document.querySelectorAll('.stat-number');
    counters.forEach(counter => {
        const target = parseInt(counter.textContent.replace(/\D/g, ''));
        if (target && !counter.classList.contains('animated')) {
            counter.classList.add('animated');
            let current = 0;
            const increment = target / 50;
            const timer = setInterval(() => {
                current += increment;
                if (current >= target) {
                    counter.textContent = '+' + target;
                    clearInterval(timer);
                } else {
                    counter.textContent = '+' + Math.floor(current);
                }
            }, 30);
        }
    });
};

// Trigger animação quando visível
const statsSection = document.querySelector('.about-stats');
if (statsSection) {
    const statsObserver = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting) {
            animateCounters();
            statsObserver.disconnect();
        }
    });
    statsObserver.observe(statsSection);
}

console.log('Site carregado com sucesso! 🚀');
'''

    def _generate_readme(self, company: dict, project_dir: str) -> str:
        """Gera README com instruções"""

        return f'''# Site - {company.get('company', 'Empresa')}

Site gerado automaticamente pelo Builder Agent.

## 📁 Estrutura

```
{project_dir}/
├── index.html      # Página principal
├── styles.css      # Estilos (responsivo)
├── script.js       # Interatividade
└── README.md       # Este arquivo
```

## 🚀 Como Hospedar

### Opção 1: Vercel/Netlify (Grátis)
1. Crie conta em vercel.com ou netlify.com
2. Arraste a pasta do projeto
3. Site publicado em segundos!

### Opção 2: GitHub Pages
1. Crie repositório no GitHub
2. Upload dos arquivos
3. Ative GitHub Pages nas configurações

### Opção 3: Hospedagem Tradicional
1. Upload via FTP para seu servidor
2. Aponte domínio para o servidor

## 🎨 Personalização

### Cores
Edite `styles.css` e altere as variáveis:
```css
:root {{
    --primary: #2563eb;  /* Cor principal */
    --secondary: #64748b;
}}
```

### Conteúdo
Edite `index.html` para alterar textos, imagens e links.

### WhatsApp
No `index.html`, procure por `wa.me/5511999999999` e troque pelo seu número.

## 📱 Responsividade

O site é 100% responsivo:
- ✅ Mobile (celulares)
- ✅ Tablet
- ✅ Desktop

## 🛠️ Suporte

Dúvidas? Entre em contato com a equipe.

---

Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}
'''

    def analyze_reference_site(self, url: str) -> dict:
        """
        Analisa site de referência para extrair estrutura

        Args:
            url: URL do site de referência

        Returns:
            Estrutura e elementos identificados
        """
        import requests
        from bs4 import BeautifulSoup

        analysis = {
            "url": url,
            "structure": {},
            "colors": [],
            "fonts": [],
            "sections": [],
            "features": []
        }

        try:
            response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')

            # Identifica seções
            sections = soup.find_all(['section', 'div'])
            for section in sections:
                classes = section.get('class', [])
                if any('hero' in c or 'header' in c for c in classes):
                    analysis["sections"].append("hero")
                elif any('service' in c for c in classes):
                    analysis["sections"].append("services")
                elif any('about' in c for c in classes):
                    analysis["sections"].append("about")
                elif any('contact' in c for c in classes):
                    analysis["sections"].append("contact")

            # Extrai cores do style inline ou CSS
            style_tags = soup.find_all('style')
            for tag in style_tags:
                colors = re.findall(r'#[0-9a-fA-F]{{3,6}}', tag.text)
                analysis["colors"].extend(colors[:5])

            analysis["colors"] = list(set(analysis["colors"]))[:5]
            analysis["sections"] = list(set(analysis["sections"]))

        except Exception as e:
            analysis["error"] = str(e)

        return analysis


# Singleton
builder_agent = BuilderAgent()
