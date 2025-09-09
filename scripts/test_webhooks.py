"""
Script de teste para funcionalidades de webhook, logs e métricas.
"""
import requests
import json
import time
import os
from http import HTTPStatus

# Configuração
BASE_URL = "http://localhost:5000"
WEBHOOK_URL = f"{BASE_URL}/webhooks"
LOG_FILE = "logs/app.log"

def print_response(response, description):
    """
    Exibe os detalhes da resposta de forma formatada.
    
    Args:
        response: Objeto de resposta das requisições
        description: Descrição do teste sendo executado
    """
    # Cores para formatação
    CORES = {
        'verde': '\033[92m',
        'amarelo': '\033[93m',
        'vermelho': '\033[91m',
        'azul': '\033[94m',
        'fim': '\033[0m',
        'negrito': '\033[1m'
    }
    
    # Determina a cor com base no código de status
    if response.status_code < 300:
        cor = CORES['verde']
    elif response.status_code < 400:
        cor = CORES['azul']
    else:
        cor = CORES['vermelho']
    
    # Cabeçalho da resposta
    print(f"\n{CORES['negrito']}{'='*60}{CORES['fim']}")
    print(f"{CORES['negrito']}{description.upper()}{CORES['fim']}")
    print(f"{CORES['negrito']}{'-'*len(description)}{CORES['fim']}")
    
    # Informações básicas
    print(f"{CORES['azul']}URL:{CORES['fim']} {response.url}")
    print(f"{CORES['azul']}Status:{CORES['fim']} {cor}{response.status_code} {response.reason}{CORES['fim']}")
    
    # Cabeçalhos da resposta
    if response.headers:
        print(f"\n{CORES['amarelo']}Cabeçalhos da Resposta:{CORES['fim']}")
        for key, value in response.headers.items():
            print(f"  {key}: {value}")
    
    # Corpo da resposta
    try:
        json_data = response.json()
        print(f"\n{CORES['amarelo']}Corpo da Resposta (JSON):{CORES['fim']}")
        print(json.dumps(json_data, indent=2, ensure_ascii=False))
    except ValueError:
        if response.text:
            print(f"\n{CORES['amarelo']}Corpo da Resposta (Texto):{CORES['fim']}")
            print(response.text)
    
    # Tempo de resposta
    if hasattr(response, 'elapsed'):
        print(f"\n{CORES['azul']}Tempo de Resposta:{CORES['fim']} {response.elapsed.total_seconds():.3f}s")
    
    print(f"{CORES['negrito']}{'='*60}{CORES['fim']}\n")

def testar_metricas():
    """Testa o endpoint de métricas do Prometheus."""
    print("\nTestando métricas...")
    try:
        response = requests.get(f"{BASE_URL}/metrics", timeout=5)
        
        if response.status_code == HTTPStatus.OK:
            print("✓ Métricas estão disponíveis em /metrics")
            # Verifica se algumas métricas importantes estão presentes
            metrics = response.text
            metricas_importantes = [
                'http_request_duration_seconds_count',
                'http_requests_total',
                'process_cpu_seconds_total',
                'app_uptime_seconds',
                'memory_usage_bytes'
            ]
            
            metricas_encontradas = []
            for metrica in metricas_importantes:
                if metrica in metrics:
                    metricas_encontradas.append(metrica)
            
            if metricas_encontradas:
                print(f"  ✓ Métricas encontradas: {', '.join(metricas_encontradas)}")
            else:
                print("  ⚠️ Nenhuma métrica importante encontrada")
            
            return len(metricas_encontradas) > 0
        else:
            print(f"✗ Falha ao acessar métricas: {response.status_code}")
            return False
    except requests.RequestException as e:
        print(f"✗ Erro ao conectar ao endpoint de métricas: {str(e)}")
        return False

def _ler_linhas_do_arquivo():
    """Lê as linhas do arquivo de log."""
    try:
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            return f.readlines()
    except PermissionError:
        print(f"✗ Permissão negada ao acessar o arquivo de log: {LOG_FILE}")
        return None
    except Exception as e:
        print(f"✗ Erro ao ler o arquivo de log: {str(e)}")
        return None

def _extrair_logs_json(linhas, limite=20):
    """Extrai entradas JSON válidas das linhas do log."""
    logs_json = []
    for linha in linhas[-limite:]:
        linha = linha.strip()
        if linha and linha.startswith('{'):
            try:
                logs_json.append(json.loads(linha))
            except json.JSONDecodeError:
                continue
    return logs_json

def _verificar_campos_obrigatorios(logs_json, campos_obrigatorios):
    """Verifica se os campos obrigatórios estão presentes nos logs."""
    if not logs_json:
        return []
    
    return [
        campo for campo in campos_obrigatorios 
        if campo not in logs_json[0]
    ]

def _exemplo_entrada_log(entrada):
    """Exibe um exemplo de entrada de log formatada."""
    if not entrada:
        return
        
    print("\n  Exemplo de entrada de log:")
    print(f"  Nível: {entrada.get('level', 'N/A')}")
    print(f"  Mensagem: {entrada.get('message', 'N/A')}")
    if 'timestamp' in entrada:
        print(f"  Timestamp: {entrada['timestamp']}")

def verificar_logs():
    """Verifica se os logs estão sendo gerados corretamente."""
    print("\nVerificando logs...")
    
    if not os.path.exists(LOG_FILE):
        print(f"✗ Arquivo de log não encontrado: {LOG_FILE}")
        print("  Certifique-se de que o diretório 'logs' existe e o aplicativo tem permissão para escrever nele.")
        return False
    
    # Lê as linhas do arquivo de log
    linhas = _ler_linhas_do_arquivo()
    if linhas is None:
        return False
    
    if not linhas:
        print("✗ Arquivo de log vazio")
        print("  Verifique se a configuração de logging está correta no aplicativo.")
        return False
    
    print(f"  Encontradas {len(linhas)} linhas de log")
    
    # Extrai logs em formato JSON
    logs_json = _extrair_logs_json(linhas)
    
    if not logs_json:
        print("✗ Nenhum log estruturado em JSON encontrado")
        print("  Verifique se o formato de log está configurado corretamente.")
        return False
    
    print(f"  ✓ Logs estruturados encontrados: {len(logs_json)} entradas")
    
    # Verifica campos obrigatórios
    campos_obrigatorios = ['level', 'timestamp', 'message']
    campos_ausentes = _verificar_campos_obrigatorios(logs_json, campos_obrigatorios)
    
    if campos_ausentes:
        print(f"  ⚠️ Campos ausentes nos logs: {', '.join(campos_ausentes)}")
    
    # Exemplo de entrada de log
    _exemplo_entrada_log(logs_json[-1])
    
    return len(campos_ausentes) == 0

def testar_listagem_endpoints():
    """Testa a listagem de endpoints disponíveis."""
    print("\nTestando listagem de endpoints...")
    try:
        response = requests.get(WEBHOOK_URL, timeout=5)
        print_response(response, "Listar Endpoints")
        
        if response.status_code != HTTPStatus.OK:
            print("✗ Falha ao listar endpoints")
            return False
            
        # Verifica se a resposta contém os endpoints esperados
        data = response.json()
        endpoints_esperados = [
            'GET /webhooks/',
            'GET /webhooks/events',
            'POST /webhooks/register',
            'POST /webhooks/test/<event_type>'
        ]
        
        endpoints_ausentes = []
        for endpoint in endpoints_esperados:
            if endpoint not in data.get('endpoints', []):
                endpoints_ausentes.append(endpoint)
        
        if endpoints_ausentes:
            print(f"  ⚠️ Endpoints ausentes: {', '.join(endpoints_ausentes)}")
        else:
            print("  ✓ Todos os endpoints esperados estão presentes")
        
        return len(endpoints_ausentes) == 0
        
    except requests.RequestException as e:
        print(f"✗ Erro ao listar endpoints: {str(e)}")
        return False

def testar_listagem_tipos_eventos():
    """Testa a listagem de tipos de eventos disponíveis."""
    print("\nTestando listagem de tipos de eventos...")
    try:
        response = requests.get(f"{WEBHOOK_URL}/events", timeout=5)
        print_response(response, "Listar Tipos de Eventos")
        
        if response.status_code != HTTPStatus.OK:
            print("✗ Falha ao listar tipos de eventos")
            return False
            
        # Verifica se a resposta contém os tipos de eventos esperados
        data = response.json()
        expected_events = [
            'book_added',
            'author_updated',
            'book_updated',
            'book_deleted'
        ]
        
        missing_events = []
        for event in expected_events:
            if event not in data.get('event_types', []):
                missing_events.append(event)
        
        if missing_events:
            print(f"  ⚠️ Tipos de eventos ausentes: {', '.join(missing_events)}")
        else:
            print("  ✓ Todos os tipos de eventos esperados estão presentes")
        
        return len(missing_events) == 0
        
    except requests.RequestException as e:
        print(f"✗ Erro ao listar tipos de eventos: {str(e)}")
        return False

def testar_registro_webhook():
    """Testa o registro de um novo webhook."""
    print("\nTestando registro de webhook...")
    data = {
        "url": "https://example.com/webhook",
        "event_type": "book_added"
    }
    response = requests.post(
        f"{WEBHOOK_URL}/register",
        json=data,
        timeout=5
    )
    print_response(response, "Registrar Webhook")
    return response.status_code == HTTPStatus.CREATED

def testar_disparo_webhook():
    """Testa o disparo de um evento de webhook."""
    print("\nTestando disparo de webhook...")
    test_data = {
        "book_id": 123,
        "title": "Livro de Teste",
        "author": "Autor de Teste",
        "timestamp": time.time()
    }
    try:
        response = requests.post(
            f"{WEBHOOK_URL}/test/book_added",
            json=test_data,
            timeout=5
        )
        print_response(response, "Disparar Webhook")
        return response.status_code == HTTPStatus.OK
    except requests.RequestException as e:
        print(f"✗ Erro ao disparar webhook: {str(e)}")
        return False

def testar_webhook_invalido():
    """Testa com um tipo de evento inválido."""
    print("\nTestando evento de webhook inválido...")
    try:
        response = requests.post(
            f"{WEBHOOK_URL}/test/evento_invalido",
            json={"teste": "dados"},
            timeout=5
        )
        print_response(response, "Evento de Webhook Inválido")
        return response.status_code == HTTPStatus.BAD_REQUEST
    except requests.RequestException as e:
        print(f"✗ Erro ao testar webhook inválido: {str(e)}")
        return False

def run_tests():
    """
    Executa todos os testes de integração para webhooks, logs e métricas.
    
    Retorna:
        bool: True se todos os testes passarem, False caso contrário
    """
    # Cores para formatação
    CORES = {
        'verde': '\033[92m',
        'amarelo': '\033[93m',
        'vermelho': '\033[91m',
        'azul': '\033[94m',
        'fim': '\033[0m',
        'negrito': '\033[1m'
    }
    
    def print_header(titulo):
        """Imprime um cabeçalho formatado."""
        print(f"\n{CORES['negrito']}{CORES['azul']}{'='*80}{CORES['fim']}")
        print(f"{CORES['negrito']}{CORES['azul']}{titulo.center(80)}{CORES['fim']}")
        print(f"{CORES['negrito']}{CORES['azul']}{'='*80}{CORES['fim']}\n")
    
    def print_sucesso(mensagem):
        """Imprime uma mensagem de sucesso."""
        print(f"{CORES['verde']}✓ {mensagem}{CORES['fim']}")
    
    def print_erro(mensagem):
        """Imprime uma mensagem de erro."""
        print(f"{CORES['vermelho']}✗ {mensagem}{CORES['fim']}")
    
    # Cabeçalho inicial
    print_header("INICIANDO TESTES DE INTEGRAÇÃO")
    print(f"{CORES['negrito']}Aplicação:{CORES['fim']} {BASE_URL}")
    print(f"{CORES['negrito']}Arquivo de Log:{CORES['fim']} {os.path.abspath(LOG_FILE)}")
    print(f"{CORES['negrito']}Data/Hora:{CORES['fim']} {time.strftime('%d/%m/%Y %H:%M:%S')}\n")
    
    # Verifica se o servidor está rodando
    try:
        inicio = time.time()
        response = requests.get(f"{BASE_URL}", timeout=5)
        tempo_resposta = time.time() - inicio
        print_sucesso(f"Servidor está respondendo (Status: {response.status_code}, Tempo: {tempo_resposta:.2f}s)")
    except requests.ConnectionError:
        print_erro("Servidor não está rodando. Por favor, inicie o servidor com 'python wsgi.py'")
        return False
    except Exception as e:
        print_erro(f"Erro ao conectar ao servidor: {str(e)}")
        return False
    
    # Lista de testes a serem executados
    testes = [
        ("Verificar logs", verificar_logs, "Verifica se os logs estão sendo gerados corretamente"),
        ("Verificar métricas", testar_metricas, "Verifica se as métricas do Prometheus estão disponíveis"),
        ("Listar endpoints", testar_listagem_endpoints, "Testa a listagem de endpoints da API"),
        ("Listar tipos de eventos", testar_listagem_tipos_eventos, "Verifica os tipos de eventos disponíveis"),
        ("Registrar webhook", testar_registro_webhook, "Testa o registro de um novo webhook"),
        ("Disparar webhook", testar_disparo_webhook, "Testa o disparo de um evento de webhook"),
        ("Testar webhook inválido", testar_webhook_invalido, "Verifica o tratamento de webhooks com eventos inválidos")
    ]
    
    # Executa os testes
    resultados = []
    for nome, funcao, descricao in testes:
        print(f"\n{CORES['negrito']}{'='*60}{CORES['fim']}")
        print(f"{CORES['negrito']}TESTE: {nome.upper()}{CORES['fim']}")
        print(f"{CORES['azul']}Descrição:{CORES['fim']} {descricao}")
        print(f"{CORES['azul']}Início:{CORES['fim']} {time.strftime('%H:%M:%S')}")
        print(f"{CORES['negrito']}{'-'*60}{CORES['fim']}")
        
        try:
            inicio_teste = time.time()
            sucesso = funcao()
            tempo_decorrido = time.time() - inicio_teste
            
            status = f"{CORES['verde']}PASSOU{CORES['fim']}" if sucesso else f"{CORES['vermelho']}FALHOU{CORES['fim']}"
            resultados.append((nome, sucesso, tempo_decorrido))
            
            print(f"\n{'-'*60}")
            print(f"{CORES['negrito']}Status:{CORES['fim']} {status}")
            print(f"{CORES['negrito']}Duração:{CORES['fim']} {tempo_decorrido:.2f}s")
            print(f"{CORES['negrito']}Término:{CORES['fim']} {time.strftime('%H:%M:%S')}")
            
        except Exception as e:
            tempo_decorrido = time.time() - inicio_teste
            print_erro(f"Erro durante a execução do teste: {str(e)}")
            resultados.append((nome, False, tempo_decorrido))
            print(f"{CORES['negrito']}Duração:{CORES['fim']} {tempo_decorrido:.2f}s")
    
    # Resumo dos testes
    print_header("RESUMO DOS TESTES")
    
    # Cabeçalho da tabela
    print(f"{CORES['negrito']}{'TESTE':<30} | {'STATUS':<20} | {'DURAÇÃO':<10}{CORES['fim']}")
    print(f"{'-'*30}+{'-'*22}+{'-'*10}")
    
    # Linhas da tabela
    for nome, sucesso, tempo in resultados:
        status = f"{CORES['verde']}PASSOU{CORES['fim']}" if sucesso else f"{CORES['vermelho']}FALHOU{CORES['fim']}"
        print(f"{nome:<30} | {status:<20} | {tempo:.2f}s")
    
    # Estatísticas
    total_testes = len(resultados)
    testes_aprovados = sum(1 for _, sucesso, _ in resultados if sucesso)
    taxa_sucesso = (testes_aprovados / total_testes) * 100 if total_testes > 0 else 0
    tempo_total = sum(tempo for _, _, tempo in resultados)
    
    print(f"\n{CORES['negrito']}ESTATÍSTICAS:{CORES['fim']}")
    print(f"- Total de testes: {total_testes}")
    print(f"- Testes aprovados: {testes_aprovados}")
    print(f"- Testes reprovados: {total_testes - testes_aprovados}")
    print(f"- Taxa de sucesso: {taxa_sucesso:.1f}%")
    print(f"- Tempo total de execução: {tempo_total:.2f}s")
    
    # Próximos passos
    if testes_aprovados > 0:
        print(f"\n{CORES['verde']}{CORES['negrito']}PRÓXIMOS PASSOS:{CORES['fim']}")
        print(f"- Acesse o painel de métricas em: {BASE_URL}/metrics")
        print(f"- Verifique os logs detalhados em: {os.path.abspath(LOG_FILE)}")
        print(f"- Consulte a documentação da API em: {BASE_URL}/docs")
    
    # Rodapé
    print_header("TESTES CONCLUÍDOS")
    
    return testes_aprovados == total_testes

if __name__ == "__main__":
    run_tests()
