# Sistema de Notificação Multicanal

Prova de conceito em **Java** de um módulo de notificações (e-mail, SMS e push) projetado com
**UML** e **Padrões de Projeto**: **Factory Method** (criacional), **Adapter** (estrutural) e
**Observer** (comportamental).

> Trabalho individual das Aulas 9 a 15: modelagem UML avançada e Padrões de Projeto.
> **Autor:** Robertt Ritchelly dos Santos Oliveira: Sistema de Informação, Unicatólica (Quixadá-CE).

## O problema

Cada canal de entrega usa uma biblioteca com API própria (o SMTP devolve um código numérico, o
gateway de SMS devolve `boolean`, o provedor de push lança exceção). Sem um bom design, o código
cliente fica cheio de `if/else` por canal, acoplado a bibliotecas de terceiros, e cada novo canal
obriga a alterar código que já funciona.

## A solução

| Padrão | Categoria | Para que serve aqui | Onde está |
|---|---|---|---|
| **Factory Method** | Criacional | Cada subclasse de `NotificationSender` decide qual canal criar; o fluxo de envio é único | `factory/` |
| **Adapter** | Estrutural | Traduz as APIs incompatíveis (SMTP, gateway SMS, push) para a interface `NotificationChannel` | `channel/` |
| **Observer** | Comportamental | Auditoria e métricas são avisadas de cada resultado sem acoplar o serviço a elas | `observer/` |

## Estrutura

```
src/main/java/br/unicatolica/notificacoes/
├── Main.java                 # demonstração em console
├── domain/                   # Notification, Recipient, DeliveryResult, enums
├── exception/                # DeliveryException
├── channel/                  # NotificationChannel (alvo) + Email/Sms/PushChannel (Adapters)
│   └── external/             # SDKs simulados de terceiros (APIs incompatíveis)
├── factory/                  # NotificationSender (Creator) + 3 Creators concretos
├── observer/                 # DeliveryListener + ConsoleAuditListener + MetricsListener
└── service/                  # NotificationService (cliente da fábrica e Subject do Observer)
src/test/java/...             # testes automatizados (sem dependências externas)
docs/diagrams/                # diagramas UML (PNG + fontes .dot e .py)
scripts/                      # build.sh (Linux/macOS/Git Bash) e build.bat (Windows)
```

## Como executar

Requisito: **JDK 17 ou superior** (`javac -version`).

**Windows:**

```bat
scripts\build.bat
```

**Linux / macOS / Git Bash:**

```bash
./scripts/build.sh
```

O script compila, executa os testes (12 cenários) e roda a demonstração. Para compilar manualmente:

```bash
javac -encoding UTF-8 -sourcepath src/main/java -d out/main src/main/java/br/unicatolica/notificacoes/Main.java
java -cp out/main br.unicatolica.notificacoes.Main
```

## Exemplo de saída

```
1) E-mail para Maria (válido)
   [SMTP] Para: maria@email.com | Assunto: Matrícula confirmada
   [AUDITORIA] #77174da1 | E-mail | SENT   | Entregue via E-mail
...
=== Métricas (Observer) ===
   E-mail -> enviadas: 1 | falhas: 1
   SMS    -> enviadas: 1 | falhas: 1
   Push   -> enviadas: 1 | falhas: 1
```

A saída completa está em [`docs/saida-console.txt`](docs/saida-console.txt).

## Como adicionar um novo canal

1. Adicionar o valor ao enum `ChannelType` (ex.: `WHATSAPP`).
2. Criar o Adapter `WhatsAppChannel implements NotificationChannel`.
3. Criar `WhatsAppNotificationSender extends NotificationSender` e implementar `createChannel()`.
4. Registrar: `service.registerSender(new WhatsAppNotificationSender());`

`NotificationService` e `NotificationSender` não precisam ser modificados.

## Diagramas UML

- [Diagrama de classes completo](docs/diagrams/diagrama-classes.png)
- [Diagrama de sequência (envio de e-mail)](docs/diagrams/diagrama-sequencia.png)

## Licença

[MIT](LICENSE)
