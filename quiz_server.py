#!/usr/bin/env python3
"""
Servidor de Quiz - Treinamento BD Keeta
Inicia um servidor HTTP local que serve o formulário de avaliação,
coleta pontuações e gera QR Code para acesso via celular.
"""

import http.server
import json
import socket
import socketserver
import os
import sys
from urllib.parse import urlparse

PORT = int(os.environ.get('PORT', 8080))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_FILE = os.path.join(BASE_DIR, "quiz_results.json")
KEETA_LOGO = os.path.join(BASE_DIR, "keeta_logo.png")
ATLAS_LOGO = os.path.join(BASE_DIR, "atlas_logo.png")

QUESTIONS = [
    {
        "question": "Quais são as 5 funções de um BD durante cada visita a um restaurante?",
        "options": [
            "Vendedor, Consultor, Analista, Educador, Parceiro",
            "Vendedor, Gerente, Analista, Financista, Parceiro",
            "Prospector, Vendedor, Negociador, Fechador, Suporte",
            "Vendedor, Consultor, Analista, Educador, Investidor"
        ],
        "correct": 0
    },
    {
        "question": "Qual é o perfil do restaurante \"Sobrevivente\" e qual o argumento principal para abordá-lo?",
        "options": [
            "Medo de tecnologia / Argumento: Simplicidade",
            "Sufocado pela taxa / Argumento: Economia",
            "Quer dados e retorno / Argumento: Painel e números",
            "Não faz delivery / Argumento: Crescimento"
        ],
        "correct": 1
    },
    {
        "question": "Quais são os 5 passos da visita a um restaurante (do check-in ao check-out)?",
        "options": [
            "Pesquisa, Abertura, Diagnóstico, Proposta, Fechamento",
            "Prospecção, Abordagem, Apresentação, Negociação, Fechamento",
            "Pesquisa, Contato, Apresentação, Proposta, Contrato",
            "Análise, Abordagem, Diagnóstico, Proposta, Ativação"
        ],
        "correct": 0
    },
    {
        "question": "Qual é a resposta correta para a objeção \"Tenho que pagar alguma coisa pra entrar?\"",
        "options": [
            "Não tem taxa de adesão, existe uma taxa de manutenção de R$ 150,00 que é cobrada a partir do faturamento de 4k no mês",
            "Existe uma taxa de adesão de R$ 150",
            "A taxa de adesão é cobrada apenas após o primeiro mês",
            "Existe taxa de adesão apenas para restaurantes com mais de 50 pedidos/dia"
        ],
        "correct": 0
    },
    {
        "question": "Qual é a Taxa de contrato que o restaurante paga na plataforma Keeta?",
        "options": [
            "10% de contrato + 3.2% de cartão",
            "13% de contrato + 3.2% de cartão",
            "15% de contrato + 2.5% de cartão",
            "17% de contrato + 3.2% de cartão"
        ],
        "correct": 1
    },
    {
        "question": "Quais são as Taxas de KM?",
        "options": [
            "0 a 2km: R$ 3,50 | 2 a 4km: R$ 5,50 | 4 a 6km: R$ 6,50 | Acima de 6km: R$ 7,50",
            "Zona A: R$ 3,99 | Zona B: +R$ 1 por km | Zona C: +R$ 1 por km | Zona D: +R$ 1 por km",
            "Frete único de R$ 7,99 para todas as distâncias",
            "Entrega sempre gratuita para o cliente"
        ],
        "correct": 0
    },
    {
        "question": "Como eu reivindico um restaurante?",
        "options": [
            "Ligando para o suporte da Keeta e solicitando o cadastro",
            "Através do Keeta BD App, buscando o restaurante e clicando em 'Reivindicar'",
            "Enviando um email para o City Manager com os dados do restaurante",
            "Preenchendo um formulário no site da Keeta"
        ],
        "correct": 1
    },
    {
        "question": "Quais os 4 pipeline de vendas?",
        "options": [
            "Prospecção, Visita, Contrato, Ativação",
            "Reivindicar, Verificar, Encontrar Decisor, Apresentar Keeta",
            "Contato, Negociação, Fechamento, Pós-venda",
            "Cadastro, Configuração, Contrato, Ativação"
        ],
        "correct": 1
    },
    {
        "question": "Onde ficam as lojas que eu reivindiquei?",
        "options": [
            "No menu 'Meus Pedidos' do app do cliente",
            "Na aba 'Meus Restaurantes' ou 'Pipeline' dentro do Keeta BD App",
            "Em uma planilha compartilhada no Google Drive",
            "No email enviado automaticamente pelo sistema"
        ],
        "correct": 1
    },
    {
        "question": "Quantos minutos a Keeta entrega o pedido ao cliente?",
        "options": [
            "Em até 60 minutos",
            "Em até 45 minutos",
            "Em até 30 minutos",
            "Em até 28 minutos"
        ],
        "correct": 2
    },
    {
        "question": "Qual percentagem o restaurante paga se quiser adiantar o valor dos recebíveis?",
        "options": [
            "1,71%",
            "1,59%",
            "1,39%",
            "1,69%"
        ],
        "correct": 1
    },
    {
        "question": "Quais são as porcentagens de contrato Keeta?",
        "options": [
            "10% | 12% | 15%",
            "13% | 16% | 18%",
            "12% | 14% | 17%",
            "11% | 13% | 16%"
        ],
        "correct": 1
    },
    {
        "question": "Qual é a taxa que praticamos em must have?",
        "options": [
            "10%",
            "13%",
            "15%",
            "16%"
        ],
        "correct": 1
    }
]

def get_local_ip():
    """Obtém o IP local da máquina."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def load_results():
    """Carrega resultados salvos."""
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def save_results(results):
    """Salva resultados em arquivo."""
    with open(RESULTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

def generate_quiz_html():
    """Gera o HTML do quiz."""
    questions_js = json.dumps(QUESTIONS, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Quiz - Treinamento BD Keeta</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}
        body {{
            background: #f5f5f5;
            color: #333333;
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 600px;
            margin: 0 auto;
        }}
        .header {{
            text-align: center;
            padding: 24px 20px;
            background: #ffffff;
            border-radius: 16px;
            margin-bottom: 24px;
            border: 1px solid #e0e0e0;
        }}
        .header h1 {{
            font-size: 24px;
            color: #111111;
            margin-bottom: 8px;
        }}
        .header p {{
            color: #666666;
            font-size: 14px;
        }}
        .logo {{
            margin-bottom: 10px;
        }}
        .logo img {{
            height: 40px;
            width: auto;
        }}
        .logos {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 20px;
            margin-bottom: 12px;
        }}
        .logos img {{
            height: 36px;
            width: auto;
        }}
        .form-group {{
            margin-bottom: 24px;
        }}
        .form-group label {{
            display: block;
            font-size: 14px;
            font-weight: 600;
            margin-bottom: 8px;
            color: #666666;
        }}
        .form-group input {{
            width: 100%;
            padding: 14px 16px;
            background: #ffffff;
            border: 2px solid #e0e0e0;
            border-radius: 12px;
            color: #333333;
            font-size: 16px;
            transition: border-color 0.3s;
        }}
        .form-group input:focus {{
            outline: none;
            border-color: #111111;
        }}
        .question-card {{
            background: #ffffff;
            border: 1px solid #e0e0e0;
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 20px;
            transition: border-color 0.3s;
        }}
        .question-card:hover {{
            border-color: #111111;
        }}
        .question-number {{
            display: inline-block;
            background: #111111;
            color: #fff;
            font-size: 12px;
            font-weight: 700;
            padding: 4px 12px;
            border-radius: 20px;
            margin-bottom: 12px;
        }}
        .question-text {{
            font-size: 17px;
            font-weight: 600;
            line-height: 1.5;
            margin-bottom: 16px;
            color: #333333;
        }}
        .option {{
            display: flex;
            align-items: center;
            padding: 14px 16px;
            background: #f8f8f8;
            border: 2px solid #e0e0e0;
            border-radius: 12px;
            margin-bottom: 10px;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .option:hover {{
            background: #f5f5f5;
            border-color: #111111;
        }}
        .option.selected {{
            background: rgba(17, 17, 17, 0.06);
            border-color: #111111;
        }}
        .option input[type="radio"] {{
            appearance: none;
            width: 20px;
            height: 20px;
            border: 2px solid #cccccc;
            border-radius: 50%;
            margin-right: 12px;
            position: relative;
            cursor: pointer;
            flex-shrink: 0;
        }}
        .option input[type="radio"]:checked {{
            border-color: #111111;
        }}
        .option input[type="radio"]:checked::after {{
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            width: 10px;
            height: 10px;
            background: #111111;
            border-radius: 50%;
        }}
        .option:has(input:checked) {{
            background: rgba(17, 17, 17, 0.06);
            border-color: #111111;
        }}
        .option label {{
            font-size: 15px;
            cursor: pointer;
            flex: 1;
            color: #555555;
        }}
        .submit-btn {{
            width: 100%;
            padding: 16px;
            background: #111111;
            color: #fff;
            border: none;
            border-radius: 12px;
            font-size: 18px;
            font-weight: 700;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
            margin-top: 10px;
        }}
        .submit-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
        }}
        .submit-btn:active {{
            transform: translateY(0);
        }}
        .submit-btn:disabled {{
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }}
        /* Result screen */
        .result-screen {{
            display: none;
            text-align: center;
            padding: 40px 20px;
        }}
        .result-score {{
            font-size: 72px;
            font-weight: 800;
            color: #111111;
            margin: 20px 0;
        }}
        .result-label {{
            font-size: 20px;
            color: #666666;
            margin-bottom: 30px;
        }}
        .result-message {{
            font-size: 18px;
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 30px;
        }}
        .result-excellent {{
            background: rgba(17, 17, 17, 0.06);
            border: 1px solid #111111;
            color: #111111;
        }}
        .result-good {{
            background: rgba(255, 193, 7, 0.1);
            border: 1px solid #ffc107;
            color: #c79100;
        }}
        .result-poor {{
            background: rgba(244, 67, 54, 0.08);
            border: 1px solid #f44336;
            color: #d32f2f;
        }}
        .review-section {{
            text-align: left;
            margin-top: 30px;
        }}
        .review-item {{
            background: #ffffff;
            border: 1px solid #e0e0e0;
            border-radius: 12px;
            padding: 16px;
            margin-bottom: 12px;
        }}
        .review-item.correct {{
            border-left: 4px solid #111111;
        }}
        .review-item.wrong {{
            border-left: 4px solid #f44336;
        }}
        .review-q {{
            font-size: 14px;
            font-weight: 600;
            margin-bottom: 8px;
            color: #333333;
        }}
        .review-a {{
            font-size: 13px;
            color: #666666;
        }}
        .review-a .your {{
            color: #f44336;
        }}
        .review-a .correct-a {{
            color: #111111;
        }}
        .restart-btn {{
            width: 100%;
            padding: 14px;
            background: #ffffff;
            color: #333333;
            border: 2px solid #e0e0e0;
            border-radius: 12px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            margin-top: 20px;
            transition: all 0.2s;
        }}
        .restart-btn:hover {{
            background: #f5f5f5;
            border-color: #111111;
        }}
        .error-msg {{
            color: #f44336;
            font-size: 14px;
            text-align: center;
            margin-bottom: 16px;
            display: none;
        }}
        .progress-bar {{
            height: 4px;
            background: #e0e0e0;
            border-radius: 2px;
            margin-bottom: 24px;
            overflow: hidden;
        }}
        .progress-fill {{
            height: 100%;
            background: #111111;
            border-radius: 2px;
            transition: width 0.3s;
            width: 0%;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Quiz Screen -->
        <div id="quizScreen">
            <div class="header">
            <div class="logos"><img src="/keeta_logo.png" alt="Keeta"><img src="/atlas_logo.png" alt="Atlas Log"></div>
            <h1>Quiz de Avaliação</h1>
                <p>Treinamento BD - Desenvolvimento de Negócios</p>
            </div>

            <div class="progress-bar">
                <div class="progress-fill" id="progressFill"></div>
            </div>

            <div class="error-msg" id="errorMsg">Por favor, preencha seu nome e responda todas as perguntas!</div>

            <div class="form-group" id="nameGroup">
                <label for="participantName">Seu Nome Completo</label>
                <input type="text" id="participantName" placeholder="Digite seu nome..." autocomplete="off">
            </div>

            <div id="questionsContainer"></div>

            <button class="submit-btn" id="submitBtn" onclick="submitQuiz()">Enviar Respostas</button>
        </div>

        <!-- Result Screen -->
        <div id="resultScreen" class="result-screen">
            <div class="logos" style="margin-bottom: 20px;"><img src="/keeta_logo.png" alt="Keeta"><img src="/atlas_logo.png" alt="Atlas Log"></div>
            <h2 style="font-size: 22px; color: #333333;">Resultado</h2>
            <div id="participantDisplay" style="font-size: 16px; color: #666666; margin-top: 8px;"></div>
            <div class="result-score" id="resultScore">0/13</div>
            <div class="result-label" id="resultLabel">acertos</div>
            <div id="resultMessage"></div>
            <div class="review-section" id="reviewSection"></div>
            <button class="restart-btn" onclick="location.reload()">Fazer Novamente</button>
        </div>
    </div>

    <script>
        const questions = {questions_js};
        let answers = new Array(questions.length).fill(null);

        // Render questions
        const container = document.getElementById('questionsContainer');
        questions.forEach((q, i) => {{
            const card = document.createElement('div');
            card.className = 'question-card';
            
            let optionsHtml = '';
            q.options.forEach((opt, j) => {{
                optionsHtml += `
                    <div class="option" onclick="selectOption(${{i}}, ${{j}})">
                        <input type="radio" name="q${{i}}" id="q${{i}}o${{j}}" value="${{j}}">
                        <label for="q${{i}}o${{j}}">${{opt}}</label>
                    </div>
                `;
            }});

            card.innerHTML = `
                <span class="question-number">Pergunta ${{i + 1}}</span>
                <div class="question-text">${{q.question}}</div>
                ${{optionsHtml}}
            `;
            container.appendChild(card);
        }});

        function selectOption(qIndex, optIndex) {{
            answers[qIndex] = optIndex;
            // Update visual
            const card = container.children[qIndex];
            const options = card.querySelectorAll('.option');
            options.forEach((opt, idx) => {{
                if (idx === optIndex) {{
                    opt.classList.add('selected');
                    opt.querySelector('input').checked = true;
                }} else {{
                    opt.classList.remove('selected');
                    opt.querySelector('input').checked = false;
                }}
            }});
            updateProgress();
        }}

        function updateProgress() {{
            const answered = answers.filter(a => a !== null).length;
            const pct = (answered / questions.length) * 100;
            document.getElementById('progressFill').style.width = pct + '%';
        }}

        function submitQuiz() {{
            const name = document.getElementById('participantName').value.trim();
            const errorMsg = document.getElementById('errorMsg');

            if (!name) {{
                errorMsg.style.display = 'block';
                errorMsg.textContent = 'Por favor, preencha seu nome!';
                document.getElementById('participantName').focus();
                return;
            }}

            const unanswered = answers.filter(a => a === null).length;
            if (unanswered > 0) {{
                errorMsg.style.display = 'block';
                errorMsg.textContent = `Faltam ${{unanswered}} pergunta(s) sem responder!`;
                return;
            }}

            errorMsg.style.display = 'none';

            // Calculate score
            let score = 0;
            let reviewHtml = '';
            questions.forEach((q, i) => {{
                const isCorrect = answers[i] === q.correct;
                if (isCorrect) score++;
                
                const yourAnswer = q.options[answers[i]];
                const correctAnswer = q.options[q.correct];
                
                reviewHtml += `
                    <div class="review-item ${{isCorrect ? 'correct' : 'wrong'}}">
                        <div class="review-q">${{i + 1}}. ${{q.question}}</div>
                        <div class="review-a">
                            Sua resposta: <span class="${{isCorrect ? 'correct-a' : 'your'}}">${{yourAnswer}}</span>
                            ${{!isCorrect ? `<br>Resposta correta: <span class="correct-a">${{correctAnswer}}</span>` : ' ✓'}}
                        </div>
                    </div>
                `;
            }});

            // Send to server
            const data = {{
                name: name,
                score: score,
                total: questions.length,
                answers: answers,
                timestamp: new Date().toISOString()
            }};

            fetch('/submit', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify(data)
            }}).then(response => response.json()).then(result => {{
                if (result.status === 'duplicate') {{
                    document.getElementById('quizScreen').style.display = 'none';
                    document.getElementById('resultScreen').style.display = 'block';
                    document.getElementById('participantDisplay').textContent = name;
                    document.getElementById('resultScore').textContent = '0/13';
                    document.getElementById('resultLabel').textContent = 'tentativas restantes';
                    const msgEl = document.getElementById('resultMessage');
                    msgEl.className = 'result-message result-poor';
                    msgEl.textContent = 'Voce ja respondeu este quiz! Cada pessoa so pode responder uma vez. 🔒';
                    document.getElementById('reviewSection').innerHTML = '';
                }}
            }}).catch(err => console.log('Save error:', err));

            // Show result
            document.getElementById('quizScreen').style.display = 'none';
            document.getElementById('resultScreen').style.display = 'block';
            document.getElementById('participantDisplay').textContent = name;
            document.getElementById('resultScore').textContent = score + '/13';
            
            const pct = (score / questions.length) * 100;
            let msgClass = 'result-poor';
            let msgText = '';
            if (pct >= 80) {{
                msgClass = 'result-excellent';
                msgText = 'Excelente! Você dominou o conteúdo do treinamento! 🎉';
            }} else if (pct >= 60) {{
                msgClass = 'result-good';
                msgText = 'Bom trabalho! Revise os pontos que errou para melhorar. 👍';
            }} else {{
                msgClass = 'result-poor';
                msgText = 'Precisa revisar o material do treinamento. Não desista! 💪';
            }}
            
            const msgEl = document.getElementById('resultMessage');
            msgEl.className = 'result-message ' + msgClass;
            msgEl.textContent = msgText;
            
            document.getElementById('reviewSection').innerHTML = reviewHtml;
        }}

        // Enter key support
        document.getElementById('participantName').addEventListener('keypress', function(e) {{
            if (e.key === 'Enter') {{
                e.preventDefault();
                if (!this.value.trim()) return;
                // Focus first question
                const firstOption = document.querySelector('.option');
                if (firstOption) firstOption.scrollIntoView({{ behavior: 'smooth' }});
            }}
        }});
    </script>
</body>
</html>"""


def generate_results_html():
    """Gera a página de ranking de resultados."""
    results = load_results()
    # Sort by score descending, then by timestamp ascending (first submission wins ties)
    results.sort(key=lambda x: (-x.get('score', 0), x.get('timestamp', '')))

    rows_html = ""
    for i, r in enumerate(results):
        score = r.get('score', 0)
        total = r.get('total', 10)
        pct = int((score / total) * 100) if total > 0 else 0
        medal = ""
        if i == 0:
            medal = "🥇"
        elif i == 1:
            medal = "🥈"
        elif i == 2:
            medal = "🥉"
        
        row_class = ""
        if pct >= 80:
            row_class = "row-excellent"
        elif pct >= 60:
            row_class = "row-good"
        else:
            row_class = "row-poor"

        rows_html += f"""
            <tr class="{row_class}">
                <td class="rank-cell">{medal if medal else i+1}</td>
                <td class="name-cell">{r.get('name', 'Anônimo')}</td>
                <td class="score-cell">{score}/{total}</td>
                <td class="pct-cell">{pct}%</td>
                <td class="time-cell">{r.get('timestamp', '')[:19].replace('T', ' ')}</td>
            </tr>
        """

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ranking - Quiz Treinamento BD</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}
        body {{
            background: #f5f5f5;
            color: #333333;
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
        }}
        .header {{
            text-align: center;
            padding: 24px 20px;
            background: #ffffff;
            border-radius: 16px;
            margin-bottom: 24px;
            border: 1px solid #e0e0e0;
        }}
        .header h1 {{
            color: #111111;
            font-size: 28px;
        }}
        .header p {{
            color: #666666;
            font-size: 14px;
            margin-top: 8px;
        }}
        .stats-bar {{
            display: flex;
            gap: 16px;
            margin-bottom: 24px;
            flex-wrap: wrap;
        }}
        .stat-card {{
            flex: 1;
            min-width: 140px;
            background: #ffffff;
            border: 1px solid #e0e0e0;
            border-radius: 12px;
            padding: 20px;
            text-align: center;
        }}
        .stat-number {{
            font-size: 36px;
            font-weight: 800;
            color: #111111;
        }}
        .stat-label {{
            font-size: 13px;
            color: #666666;
            margin-top: 4px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: #ffffff;
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid #e0e0e0;
        }}
        th {{
            background: #111111;
            padding: 14px 16px;
            text-align: left;
            font-size: 13px;
            text-transform: uppercase;
            color: #ffffff;
            letter-spacing: 0.5px;
            border-bottom: 1px solid #e0e0e0;
        }}
        td {{
            padding: 14px 16px;
            border-bottom: 1px solid #f0f0f0;
            font-size: 15px;
        }}
        tr:last-child td {{
            border-bottom: none;
        }}
        .rank-cell {{
            font-size: 20px;
            font-weight: 700;
            text-align: center;
            width: 60px;
        }}
        .name-cell {{
            font-weight: 600;
        }}
        .score-cell {{
            font-weight: 700;
            color: #111111;
            text-align: center;
            width: 80px;
        }}
        .pct-cell {{
            text-align: center;
            width: 80px;
            color: #666666;
        }}
        .time-cell {{
            font-size: 12px;
            color: #999999;
            width: 180px;
        }}
        .row-excellent {{
            background: rgba(17, 17, 17, 0.04);
        }}
        .row-good {{
            background: rgba(255, 193, 7, 0.08);
        }}
        .row-poor {{
            background: rgba(244, 67, 54, 0.05);
        }}
        .empty-msg {{
            text-align: center;
            padding: 60px 20px;
            color: #999999;
            font-size: 16px;
        }}
        .actions {{
            display: flex;
            gap: 12px;
            margin-top: 24px;
            flex-wrap: wrap;
        }}
        .btn {{
            padding: 12px 24px;
            border-radius: 10px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            transition: all 0.2s;
            border: none;
        }}
        .btn-primary {{
            background: linear-gradient(135deg, #111111 0%, #333333 100%);
            color: #fff;
        }}
        .btn-primary:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
        }}
        .btn-secondary {{
            background: #ffffff;
            color: #333333;
            border: 1px solid #dddddd;
        }}
        .btn-secondary:hover {{
            background: #f0f0f0;
        }}
        .btn-danger {{
            background: rgba(244, 67, 54, 0.08);
            color: #e53935;
            border: 1px solid rgba(244, 67, 54, 0.2);
        }}
        .btn-danger:hover {{
            background: rgba(244, 67, 54, 0.15);
        }}
        .auto-refresh {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13px;
            color: #999999;
            margin-top: 16px;
        }}
        .refresh-dot {{
            width: 8px;
            height: 8px;
            background: #111111;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }}
        @keyframes pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.4; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logos" style="margin-bottom: 12px;"><img src="/keeta_logo.png" alt="Keeta"><img src="/atlas_logo.png" alt="Atlas Log"></div>
            <h1>🏆 Ranking do Quiz</h1>
            <p>Treinamento BD - Desenvolvimento de Negócios Keeta</p>
        </div>

        <div class="stats-bar">
            <div class="stat-card">
                <div class="stat-number">{len(results)}</div>
                <div class="stat-label">Participantes</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{max((r.get('score', 0) for r in results), default=0)}/13</div>
                <div class="stat-label">Melhor Nota</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">
                    {round(sum(r.get('score', 0) for r in results) / len(results), 1) if results else 0}
                </div>
                <div class="stat-label">Média</div>
            </div>
        </div>

        {'<table><thead><tr><th>#</th><th>Nome</th><th>Pontuação</th><th>%</th><th>Data/Hora</th></tr></thead><tbody>' + rows_html + '</tbody></table>' if results else '<div class="empty-msg">Nenhuma resposta registrada ainda.<br>Aguarde os participantes completarem o quiz.</div>'}

        <div class="actions">
            <a href="/" class="btn btn-primary">📋 Abrir Quiz</a>
            <button class="btn btn-secondary" onclick="location.reload()">🔄 Atualizar</button>
            <button class="btn btn-danger" onclick="clearResults()">🗑️ Limpar Resultados</button>
        </div>

        <div class="auto-refresh">
            <span class="refresh-dot"></span>
            <span>Página atualiza automaticamente a cada 15 segundos</span>
        </div>
    </div>

    <script>
        // Auto refresh
        setTimeout(() => location.reload(), 15000);

        function clearResults() {{
            if (confirm('Tem certeza que deseja limpar todos os resultados? Esta ação não pode ser desfeita.')) {{
                fetch('/clear', {{ method: 'POST' }})
                    .then(() => location.reload());
            }}
        }}
    </script>
</body>
</html>"""


def generate_admin_html(local_ip, port):
    """Gera a página admin com QR Code."""
    # Use Render URL if available, otherwise local IP
    render_url = os.environ.get('RENDER_EXTERNAL_URL', '')
    if render_url:
        quiz_url = render_url.rstrip('/') + '/'
    else:
        quiz_url = f"http://{local_ip}:{port}/"
    # Generate QR code using Google Chart API (more reliable)
    import urllib.parse
    qr_url = f"https://chart.googleapis.com/chart?cht=qr&chs=400x400&chl={urllib.parse.quote(quiz_url, safe='')}&choe=UTF-8"
    
    results = load_results()
    
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin - Quiz Treinamento BD</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}
        body {{
            background: #f5f5f5;
            color: #333333;
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
        }}
        .header {{
            text-align: center;
            padding: 24px 20px;
            background: #ffffff;
            border-radius: 16px;
            margin-bottom: 24px;
            border: 1px solid #e0e0e0;
        }}
        .header h1 {{
            color: #111111;
            font-size: 28px;
        }}
        .header p {{
            color: #666666;
            font-size: 14px;
            margin-top: 8px;
        }}
        .grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 24px;
            margin-bottom: 24px;
        }}
        @media (max-width: 700px) {{
            .grid {{
                grid-template-columns: 1fr;
            }}
        }}
        .card {{
            background: #ffffff;
            border: 1px solid #e0e0e0;
            border-radius: 16px;
            padding: 24px;
            text-align: center;
        }}
        .card h2 {{
            font-size: 18px;
            margin-bottom: 16px;
            color: #333333;
        }}
        .qr-container {{
            background: #ffffff;
            padding: 20px;
            border-radius: 12px;
            display: inline-block;
            margin-bottom: 16px;
            border: 2px solid #e0e0e0;
        }}
        .qr-container img {{
            display: block;
            width: 300px;
            height: 300px;
        }}
        .url-box {{
            background: #f5f5f5;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 12px 16px;
            font-size: 14px;
            color: #111111;
            word-break: break-all;
            margin-top: 12px;
            cursor: pointer;
        }}
        .url-box:hover {{
            background: #f5f5f5;
        }}
        .url-label {{
            font-size: 12px;
            color: #666666;
            margin-bottom: 6px;
        }}
        .info-list {{
            text-align: left;
            list-style: none;
        }}
        .info-list li {{
            padding: 10px 0;
            border-bottom: 1px solid #f0f0f0;
            font-size: 14px;
            color: #555555;
        }}
        .info-list li:last-child {{
            border-bottom: none;
        }}
        .info-list strong {{
            color: #111111;
        }}
        .btn {{
            display: inline-block;
            padding: 12px 24px;
            border-radius: 10px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            text-decoration: none;
            transition: all 0.2s;
            border: none;
            margin: 4px;
        }}
        .btn-primary {{
            background: #111111;
            color: #fff;
        }}
        .btn-primary:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
        }}
        .btn-secondary {{
            background: #ffffff;
            color: #333333;
            border: 1px solid #e0e0e0;
        }}
        .btn-secondary:hover {{
            background: #f5f5f5;
        }}
        .participants-count {{
            font-size: 48px;
            font-weight: 800;
            color: #111111;
        }}
        .participants-label {{
            font-size: 14px;
            color: #666666;
            margin-top: 4px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logos" style="margin-bottom: 12px;"><img src="/keeta_logo.png" alt="Keeta"><img src="/atlas_logo.png" alt="Atlas Log"></div>
            <h1>🔧 Painel Administrativo</h1>
            <p>Quiz Treinamento BD - Keeta</p>
        </div>

        <div class="grid">
            <div class="card">
                <h2>📱 QR Code do Quiz</h2>
                <div class="qr-container">
                    <img src="{qr_url}" alt="QR Code do Quiz">
                </div>
                <div class="url-label">URL do Quiz:</div>
                <div class="url-box" onclick="copyUrl()">{quiz_url}</div>
                <p style="font-size: 12px; color: #999999; margin-top: 8px;">Clique na URL para copiar</p>
            </div>

            <div class="card">
                <h2>📊 Status</h2>
                <div class="participants-count">{len(results)}</div>
                <div class="participants-label">Participantes que responderam</div>
                <div style="margin-top: 24px;">
                    <a href="/results" class="btn btn-primary">🏆 Ver Ranking</a>
                </div>
                <div style="margin-top: 12px;">
                    <a href="/" class="btn btn-secondary">📋 Abrir Quiz</a>
                </div>
                <ul class="info-list" style="margin-top: 24px;">
                    <li><strong>Servidor:</strong> {local_ip}:{port}</li>
                    <li><strong>Total de perguntas:</strong> 10</li>
                    <li><strong>Pontuação máxima:</strong> 10 pontos</li>
                    <li><strong>Status:</strong> 🟢 Ativo</li>
                </ul>
            </div>
        </div>

        <div class="card" style="text-align: left;">
            <h2 style="text-align: center;">💡 Como Usar</h2>
            <ul class="info-list">
                <li><strong>1.</strong> Exiba o QR Code acima em uma tela/projetor para o time escanear</li>
                <li><strong>2.</strong> Cada participante escaneia o QR Code com o celular, preenche o nome e responde as 10 perguntas</li>
                <li><strong>3.</strong> Ao final, cada participante vê sua pontuação imediatamente</li>
                <li><strong>4.</strong> Acompanhe o ranking em tempo real na página <strong>/results</strong></li>
                <li><strong>5.</strong> O ranking atualiza automaticamente a cada 15 segundos</li>
            </ul>
        </div>
    </div>

    <script>
        function copyUrl() {{
            navigator.clipboard.writeText('{quiz_url}').then(() => {{
                alert('URL copiada para a área de transferência!');
            }});
        }}
    </script>
</body>
</html>"""


class QuizHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == '/' or path == '/quiz':
            html = generate_quiz_html()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html.encode('utf-8'))

        elif path == '/results':
            html = generate_results_html()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html.encode('utf-8'))

        elif path == '/admin':
            local_ip = get_local_ip()
            html = generate_admin_html(local_ip, PORT)
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html.encode('utf-8'))

        elif path == '/keeta_logo.png':
            try:
                with open(KEETA_LOGO, 'rb') as f:
                    logo_data = f.read()
                self.send_response(200)
                self.send_header('Content-Type', 'image/png')
                self.send_header('Content-Length', str(len(logo_data)))
                self.end_headers()
                self.wfile.write(logo_data)
            except FileNotFoundError:
                self.send_response(404)
                self.send_header('Content-Type', 'text/plain')
                self.end_headers()
                self.wfile.write(b'Logo not found')

        elif path == '/atlas_logo.png':
            try:
                with open(ATLAS_LOGO, 'rb') as f:
                    logo_data = f.read()
                self.send_response(200)
                self.send_header('Content-Type', 'image/png')
                self.send_header('Content-Length', str(len(logo_data)))
                self.end_headers()
                self.wfile.write(logo_data)
            except FileNotFoundError:
                self.send_response(404)
                self.send_header('Content-Type', 'text/plain')
                self.end_headers()
                self.wfile.write(b'Logo not found')

        else:
            self.send_response(404)
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'404 - Pagina nao encontrada')

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == '/submit':
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length)
            data = json.loads(body)

            results = load_results()
            
            # Check if participant already submitted
            existing_idx = None
            for i, r in enumerate(results):
                if r.get('name', '').strip().lower() == data.get('name', '').strip().lower():
                    existing_idx = i
                    break

            if existing_idx is not None:
                # Block duplicate submission
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'duplicate', 'message': 'Voce ja respondeu este quiz. Apenas uma tentativa por pessoa!'}).encode('utf-8'))
                return

            entry = {
                'name': data.get('name', ''),
                'score': data.get('score', 0),
                'total': data.get('total', 13),
                'answers': data.get('answers', []),
                'timestamp': data.get('timestamp', '')
            }

            results.append(entry)

            save_results(results)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'ok'}).encode('utf-8'))

        elif path == '/clear':
            save_results([])
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'cleared'}).encode('utf-8'))

        else:
            self.send_response(404)
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'404 - Not found')

    def log_message(self, format, *args):
        # Minimal logging
        pass


class TCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def main():
    # Fix Windows console encoding for emoji characters
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

    local_ip = get_local_ip()

    print("=" * 60)
    print("  QUIZ TREINAMENTO BD - KEETA")
    print("=" * 60)
    print()
    print(f"  Servidor ativo na porta {PORT}!")
    print()
    print(f"  Quiz: http://0.0.0.0:{PORT}/")
    print(f"  Admin: http://0.0.0.0:{PORT}/admin")
    print(f"  Ranking: http://0.0.0.0:{PORT}/results")
    print()

    # Only open browser on local Windows (not on Render)
    is_render = os.environ.get('RENDER', '') == 'true'
    if not is_render and sys.platform == 'win32':
        import webbrowser
        webbrowser.open(f"http://{local_ip}:{PORT}/admin")

    try:
        with TCPServer(("0.0.0.0", PORT), QuizHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\nServidor encerrado. Até logo!")
        sys.exit(0)
    except OSError as e:
        if e.errno == 48 or "Address already in use" in str(e):
            print(f"\nErro: A porta {PORT} já está em uso.")
            print("Tente novamente ou altere a porta no código.")
        else:
            raise


if __name__ == '__main__':
    main()
