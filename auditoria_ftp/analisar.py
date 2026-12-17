"""Exercício local de triagem de eventos sintéticos de autenticação FTP."""
import csv
from collections import defaultdict, deque
from datetime import datetime, timedelta
from ipaddress import ip_address
from pathlib import Path

DADOS = Path(__file__).with_name("eventos_sinteticos.csv")
JANELA = timedelta(seconds=60)
LIMIAR = 3


def ler(caminho):
    eventos = []
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.reader(arquivo)
        if next(leitor, None) != ["utc", "ip", "conta", "resultado"]:
            raise ValueError("Cabeçalho CSV inesperado")
        for numero, linha in enumerate(leitor, 2):
            try:
                data, origem, conta, resultado = linha
                instante = datetime.strptime(data, "%Y-%m-%dT%H:%M:%SZ")
                ip = str(ip_address(origem))
                if not conta.strip() or resultado not in ("FALHA", "SUCESSO"):
                    raise ValueError("Conta ou resultado inválido")
            except ValueError as erro:
                raise ValueError(f"Linha {numero} inválida. {erro}") from erro
            eventos.append((instante, ip, conta.strip(), resultado))
    # A ordenação estável mantém a ordem do CSV em caso de empate.
    return sorted(eventos, key=lambda evento: evento[0])


def detectar(eventos):
    """Recebe eventos ordenados em UTC. Emite um alerta ao cruzar o limiar."""
    filas = defaultdict(deque)
    alertas = []
    for instante, ip, conta, resultado in eventos:
        fila = filas[ip, conta]
        while fila and instante - fila[0] > JANELA:
            fila.popleft()
        if resultado == "SUCESSO":
            if len(fila) >= LIMIAR:
                alertas.append((instante, ip, conta, "ALTA", len(fila)))
            fila.clear()
        else:
            fila.append(instante)
            if len(fila) == LIMIAR:
                alertas.append((instante, ip, conta, "MÉDIA", len(fila)))
    return alertas


def main():
    eventos = ler(DADOS)
    alertas = detectar(eventos)
    falhas = sum(e[3] == "FALHA" for e in eventos)
    print("FTP | DADOS SINTÉTICOS | UTC")
    print(f"{len(eventos)} eventos | {falhas} falhas | {len(eventos)-falhas} sucessos")
    print(f"Regra por IP e conta | {LIMIAR} falhas em até {JANELA.seconds} s")
    for data, ip, conta, prioridade, total in alertas:
        motivo = f"{total} falhas"
        if prioridade == "ALTA":
            motivo += " seguidas de sucesso"
        print(f"{data:%Y-%m-%d %H:%M:%S} | {prioridade} | {ip} | {conta} | {motivo}")
    print(f"Total de alertas para revisão | {len(alertas)}")


if __name__ == "__main__":
    main()
