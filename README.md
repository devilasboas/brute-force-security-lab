# Brute Force Security Lab

Projeto prático da DIO sobre segurança de autenticação em FTP, aplicações web e SMB. Montei um laboratório com Kali Linux e Metasploitable 2, analisei registros históricos de FTP e desenvolvi um [analisador em Python](auditoria_ftp/analisar.py) para identificar falhas repetidas em dados sintéticos.

**Progresso** · Infraestrutura validada, histórico de FTP analisado e regra de detecção testada com dados sintéticos. Auditoria dos registros do Apache concluída. A análise de autenticação Web está em andamento e o cenário SMB está planejado.

## O que encontrei nos registros de FTP

O arquivo do serviço continha dez eventos de 20 de maio de 2012. Sete eram conexões, uma era uma falha de autenticação e duas eram autenticações bem-sucedidas. O primeiro sucesso ocorreu sete segundos após a falha, no mesmo IP, mas **em outra conta**. Essa diferença orientou a escolha de agrupar os eventos por IP e conta.

Também encontrei minhas próprias consultas administrativas ao procurar pelo nome do serviço no `auth.log`. Depois de excluir as linhas com `sudo:`, a busca por `vsftpd` retornou zero ocorrências no arquivo consultado. A cobertura desse arquivo para 2012 permanece desconhecida.

## O que os 30 registros do Apache mostram

As 30 respostas HTTP 200 eram de requisições `OPTIONS` com origem local e identificação de conexão interna. Os acessos se concentraram em cinco horários que coincidem com mensagens de encerramento controlado do Apache. O log operacional não exibe o fuso, por isso comparei os horários locais registrados.

A amostra é compatível com atividade do próprio servidor. Para avaliar logins, ainda preciso de registros que indiquem o resultado da autenticação na aplicação.

## Como reproduzir a detecção em Python

Na raiz do projeto, execute os dois comandos com Python 3.8 ou superior. O programa usa a biblioteca padrão e lê um [CSV sintético](auditoria_ftp/eventos_sinteticos.csv) local. As máquinas virtuais podem ficar desligadas.

```bash
python3 auditoria_ftp/analisar.py
python3 -B auditoria_ftp/test_analisar.py -v
```

A regra atribui prioridade média à terceira falha em até 60 segundos para o mesmo par de IP e conta. Se ocorrer um sucesso enquanto pelo menos três falhas ainda estiverem nessa janela, a prioridade sobe para alta.

| Validação | Resultado observado |
|---|---|
| Entrada sintética | 14 eventos em UTC, com 10 falhas e 4 sucessos |
| Alertas | 2 de prioridade média e 1 de prioridade alta |
| [Testes automatizados](auditoria_ftp/test_analisar.py) | 10 de 10 passaram no Ubuntu com Python 3.14.4 |

Os **três alertas correspondem a duas sequências**. A conta `conta_c` gerou dois alertas porque a prioridade mudou após o sucesso. A conta `conta_e` gerou um alerta ao atingir o limite exato de 60 segundos. O limiar é didático e os alertas exigem revisão.

## Conectividade entre as máquinas virtuais

As duas VMs responderam a todas as solicitações ICMP. Nos dois testes, a perda foi de **0%**. As tabelas IPv4 exibiam apenas a rota local da rede do laboratório.

| Origem → destino | Respostas | Perda | Tempo médio de ida e volta | Evidência |
|---|---:|---:|---:|---|
| Kali → Metasploitable 2 | 4 de 4 | 0% | 0,732 ms | [Terminal do Kali](images/05-ping-kali.webp) |
| Metasploitable 2 → Kali | 4 de 4 | 0% | 0,631 ms | [Terminal do Metasploitable](images/06-ping-meta.png) |

Essas oito respostas demonstram conectividade entre as VMs durante a coleta. A amostra não mede disponibilidade contínua nem confirma o funcionamento de FTP, HTTP ou SMB.

## Arquitetura

```mermaid
flowchart TB
    H["Ubuntu · VirtualBox 7.2.10 · 192.168.57.1"]
    R["Host-only · vboxnet1 · 192.168.57.0/24"]
    D["DHCP do VirtualBox · 192.168.57.100"]
    K["Kali-BruteForce · 192.168.57.102"]
    M["Metasploitable2-BruteForce · 192.168.57.101"]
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
3. [Diagnóstico e recuperação](docs/03-recuperacao.md) — registro de máquinas, conflito de UUID e snapshots.
4. [Recuperação do boot](docs/04-recuperacao-boot-initramfs.md) — comparação do initramfs, teste pelo GRUB e verificação de integridade.
5. [Preservação dos registros de FTP](docs/05-preparacao-logs-ftp.md) — ajuste do fuso horário e comparação dos hashes SHA-256.
6. [Auditoria de FTP](docs/06-auditoria-ftp.md) — sequência dos eventos, origem das mensagens e limites da correlação.
7. [Detecção com Python](docs/07-deteccao-ftp.md) — janela móvel, classificação dos alertas e resultados dos testes.
8. [Prevenção, detecção e resposta](docs/08-controles-ftp.md) — proteção do transporte, controle de acesso, triagem e mitigação.
9. [Fundamentos da autenticação Web](docs/09-autenticacao-web.md) — fontes de evidência, inventário do Apache e integridade dos arquivos.
10. [Auditoria dos registros do Apache](docs/10-auditoria-apache.md) — requisições internas, fusos horários e correlação com o encerramento do serviço.

## Recuperação da máquina virtual

Durante o ajuste do teclado ABNT2, a regeneração do initramfs emitiu um aviso sobre uma regra ausente do udev. Na inicialização seguinte, o sistema não encontrou o volume raiz. Testei a imagem anterior pelo GRUB, preservei a versão que falhou e restaurei a imagem funcional após comparar os arquivos.

Confirmei o boot automático, o funcionamento do teclado, o fuso horário, o endereço da interface e a integridade da cópia do log de FTP. A causa exata da falha permanece em aberto.

## Escopo e próximas etapas

A instalação do Medusa consta no inventário. O projeto ainda não apresenta resultados de tentativas automatizadas de autenticação nem valida a coleta de novos eventos de FTP. Os controles do documento 08 são recomendações para avaliação. Imagens de disco, credenciais e capturas brutas de tráfego ficam fora do repositório.

A próxima etapa é verificar quais eventos da aplicação permitem distinguir uma autenticação bem-sucedida de uma falha. Depois, vou comparar esses sinais com os disponíveis em SMB e consolidar as recomendações de proteção.
