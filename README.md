# Brute Force Security Lab

Projeto prático da DIO sobre segurança de autenticação em FTP, aplicações web e SMB.

**Fase 1 concluída · Infraestrutura e conectividade**

Montei um laboratório separado do meu ambiente de resposta a incidentes. O objetivo desta etapa foi colocar duas máquinas virtuais na mesma rede local, conferir as rotas e registrar um ponto de restauração antes de estudar os mecanismos de autenticação.

## Resultado

As duas VMs responderam a todas as solicitações ICMP. Nos dois testes, a perda foi de **0%**. As tabelas IPv4 exibiam apenas a rota local da rede do laboratório.

| Origem → destino | Respostas | Perda | Tempo médio de ida e volta | Evidência |
|---|---:|---:|---:|---|
| Kali → Metasploitable 2 | 4 de 4 | 0% | 0,732 ms | [Terminal do Kali](images/05-ping-kali.webp) |
| Metasploitable 2 → Kali | 4 de 4 | 0% | 0,631 ms | [Terminal do Metasploitable](images/06-ping-meta.png) |

Essas oito respostas demonstram conectividade entre as VMs durante a coleta. A amostra não mede disponibilidade contínua nem confirma o funcionamento de FTP, HTTP ou SMB.

## Arquitetura

```mermaid
flowchart TB
    H["Ubuntu · VirtualBox 7.2.10<br/>Interface do hospedeiro · 192.168.57.1"]
    R["Host-only · vboxnet1<br/>192.168.57.0/24"]
    D["DHCP do VirtualBox<br/>192.168.57.100"]
    K["Kali-BruteForce<br/>192.168.57.102"]
    M["Metasploitable2-BruteForce<br/>192.168.57.101"]
    H --- R
    D --- R
    R --- K
    R --- M
```

Usei apenas o adaptador 1 de cada VM em modo Host-only. Mantive os demais desativados e preservei a configuração anterior da rede `vboxnet0`. Os endereços das VMs foram observados durante o teste e podem mudar por DHCP.

**Limite do isolamento.** O Ubuntu hospedeiro também participa da rede. A ausência de rota padrão IPv4 nas VMs não comprova isolamento total. Não registrei uma verificação do encaminhamento no hospedeiro nem um teste de saída IPv6.

## Como conferir o trabalho

1. [Ambiente e configuração](docs/01-ambiente.md) — inventário, disco virtual, adaptadores e DHCP.
2. [Validação e evidências](docs/02-validacao.md) — comandos, critérios, medidas e capturas.
3. [Diagnóstico e recuperação](docs/03-recuperacao.md) — erros de registro, conflito de UUID e snapshots.

## Próxima etapa

Estudar como identificar falhas repetidas de autenticação em registros de FTP, web e SMB, comparar os sinais observáveis e propor controles de prevenção. Nesta fase, a instalação do Medusa foi documentada apenas no inventário. Não há resultados de tentativas de autenticação automatizadas.

O escopo está restrito às duas máquinas virtuais do laboratório. Imagens de disco, credenciais e capturas brutas de tráfego ficam fora deste repositório.
