from app import create_app

app = create_app('development')

if __name__ == '__main__':
    print("Iniciando o servidor...")
    print("Acesse: http://localhost:5000")
    print("Métricas: http://localhost:5000/metrics")
    print("Teste de log: http://localhost:5000/api/test/log")
    print("Teste de erro: http://localhost:5000/api/test/error")
    app.run(debug=True)
