[Início](../README.md) · [Ambiente](01-ambiente.md) · [Recuperação](03-recuperacao.md)

# Validação de rede

## Endereços e rotas

Antes do teste, conferi se as duas interfaces eth0 estavam ativas, com endereços diferentes na mesma sub-rede e sem rota padrão IPv4. Em uma nova sessão, confira novamente os endereços antes de repetir os pings.

| VM | Consultas no terminal da VM | IPv4 observado | Rotas IPv4 |
|---|---|---|---|
| [Metasploitable 2](../images/03-rede-meta.png) | `ifconfig` e `route -n` | 192.168.57.101/24 | Apenas 192.168.57.0/24 |
| [Kali](../images/04-rede-kali.webp) | `ip -br addr` e `ip route` | 192.168.57.102/24 | Apenas 192.168.57.0/24 |

No Metasploitable, o valor 0.0.0.0 na coluna Gateway indica que a rede de destino está diretamente conectada. Para reconhecer uma rota padrão nessa tabela, é preciso olhar a coluna Destination e a máscara.

## Teste bidirecional

Adotei como critério receber quatro respostas em cada sentido. Medi o tempo entre o envio da solicitação e a chegada da resposta (RTT).

| Origem | Enviados / recebidos | Mínimo | Média | Máximo |
|---|---:|---:|---:|---:|
| Kali | 4 / 4 | 0,548 ms | 0,732 ms | 1,006 ms |
| Metasploitable 2 | 4 / 4 | 0,562 ms | 0,631 ms | 0,740 ms |

### Do Kali para o Metasploitable 2

```bash
ping -c 4 192.168.57.101
```

![Terminal do Kali com quatro respostas e perda de 0%](../images/05-ping-kali.webp)

### Do Metasploitable 2 para o Kali

```bash
ping -c 4 192.168.57.102
```

![Terminal do Metasploitable com quatro respostas e perda de 0%](../images/06-ping-meta.png)

**Conclusão.** Os dois testes atenderam ao critério. O teste inverso também demonstrou que o Metasploitable conseguia iniciar a comunicação. O próximo passo é observar eventos de autenticação separadamente, pois o ping não testa credenciais ou serviços de aplicação.
