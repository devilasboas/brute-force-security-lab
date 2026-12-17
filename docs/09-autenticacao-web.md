# Cenário 02 — Onde observar a autenticação Web

**Pergunta de investigação** · As 30 respostas HTTP 200 encontradas no Apache correspondem a logins bem-sucedidos?

Na cópia analisada, todas as requisições usaram o método `OPTIONS`. Encontrei sinais de atividade interna do servidor nas 30 linhas. Para avaliar o resultado de um login, eu precisaria de evidências sobre a decisão de autenticação da aplicação.

## Do pedido HTTP à decisão de acesso

No laboratório, o Apache está na VM Metasploitable 2. O diagrama representa o fluxo conceitual de um formulário Web. A ligação interna representa a atividade observada nos registros. A coleta ainda não demonstrou uma sessão autenticada no DVWA.

```mermaid
flowchart TB
    C["Navegador"] -->|Requisição HTTP| A["Apache"]
    A -->|Formulário| W["Aplicação Web"]
    W -->|Resposta| A
    A -->|Resposta HTTP| C
    A -->|Requisição interna| A
    A --- L["access.log e error.log"]
    W --- D["Resultado da autenticação"]
```

| Pergunta | Onde procurar | Limite da evidência |
|---|---|---|
| Qual requisição o servidor recebeu? | Método, origem e horário em `access.log` | Um mesmo IP pode representar várias pessoas ou processos. |
| Qual resposta HTTP foi enviada? | Código de status em `access.log` | Um formulário pode retornar 200 ao exibir uma mensagem de erro. |
| O que o servidor estava fazendo? | Nível e mensagem em `error.log` | O arquivo também registra avisos operacionais, como o encerramento do serviço. |
| A aplicação aceitou a autenticação? | Evento explícito de sucesso ou falha na aplicação | A disponibilidade dessa fonte ainda precisa ser verificada. |

O método `OPTIONS` consulta opções de comunicação do servidor ou de um recurso. Um código 200 indica sucesso no processamento dessa requisição. Contar cada 200 como um login criaria 30 sucessos sem evidência de autenticação.

## Quais dados preservei

Em 17/12/2026, conferi o relógio da VM e listei o diretório `/var/log/apache2/`. Os tamanhos abaixo são os valores aproximados exibidos por `ls -lah`.

| Arquivo | Tamanho | Tratamento |
|---|---:|---|
| `access.log` | 3,9 KB | Cópia para `access-original.log` |
| `error.log` | 1,1 KB | Cópia para `error-original.log` |
| `error.log.1` | 0 bytes | Registrado no inventário, sem conteúdo para análise |

O [inventário do diretório](../images/27-inventario-logs-apache.png) mostra os arquivos individualmente. O [uso de disco](../images/28-armazenamento-logs-apache.png) de 12 KB corresponde ao diretório medido por `du -h`. Essa medida inclui a alocação em disco e pode diferir da soma dos tamanhos dos arquivos.

## Como conferi as cópias

A primeira cópia de acesso ficou em `/root/backup-logs/apache-original.log`. Após conferir a listagem, movi o arquivo para `/root/backup-logs/apache/access-original.log`. Mantive as duas cópias juntas e refiz a comparação.

```bash
pasta=/root/backup-logs/apache
sudo sha256sum /var/log/apache2/access.log "$pasta/access-original.log"
sudo sha256sum /var/log/apache2/error.log "$pasta/error-original.log"
```

![29 · Comparação dos hashes SHA-256 de cada par e listagem das cópias](../images/29-integridade-backup-apache.png)

Cada cópia apresentou o mesmo SHA-256 do respectivo arquivo ativo durante a conferência. Essa verificação permite acompanhar a integridade do conteúdo preservado. Os arquivos ativos podem receber novas gravações. Usei as cópias para que todas as contagens se referissem à mesma amostra.

## Critério para a próxima coleta

Para estudar autenticação, vou procurar eventos com horário e fuso conhecidos, identificador da aplicação, resultado explícito e um identificador de correlação sem dados sensíveis. Vou manter senhas, cookies, tokens e identificadores de sessão fora das evidências públicas.

**Referências** · [RFC 9110, método OPTIONS](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.7) · [RFC 9110, código 200](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.1) · [Registros do Apache 2.2](https://httpd.apache.org/docs/2.2/logs.html)

[Voltar ao projeto](../README.md) · [Conferir a correlação temporal](10-auditoria-apache.md)
