package br.unicatolica.notificacoes;

import br.unicatolica.notificacoes.domain.ChannelType;
import br.unicatolica.notificacoes.domain.Notification;
import br.unicatolica.notificacoes.domain.Recipient;
import br.unicatolica.notificacoes.factory.EmailNotificationSender;
import br.unicatolica.notificacoes.factory.PushNotificationSender;
import br.unicatolica.notificacoes.factory.SmsNotificationSender;
import br.unicatolica.notificacoes.observer.ConsoleAuditListener;
import br.unicatolica.notificacoes.observer.MetricsListener;
import br.unicatolica.notificacoes.service.NotificationService;

import java.io.PrintStream;
import java.nio.charset.StandardCharsets;

/** Demonstração em console da prova de conceito. */
public class Main {

    public static void main(String[] args) {
        System.setOut(new PrintStream(System.out, true, StandardCharsets.UTF_8));

        NotificationService service = new NotificationService();
        service.registerSender(new EmailNotificationSender());
        service.registerSender(new SmsNotificationSender());
        service.registerSender(new PushNotificationSender());

        MetricsListener metrics = new MetricsListener();
        service.subscribe(new ConsoleAuditListener());
        service.subscribe(metrics);

        Recipient maria = new Recipient("Maria Silva", "maria@email.com", "88999990000", "TOKEN-ABC-123");
        Recipient joao = new Recipient("João Souza", "joao-sem-arroba", null, "INVALID-TOKEN");

        System.out.println("=== Sistema de Notificações: prova de conceito (Factory Method) ===\n");

        enviar(service, "1) E-mail para Maria (válido)",
                new Notification(maria, "Matrícula confirmada", "Sua matrícula foi confirmada.", ChannelType.EMAIL));
        enviar(service, "2) SMS para Maria (válido)",
                new Notification(maria, "Aviso", "Sua prova será na sexta-feira.", ChannelType.SMS));
        enviar(service, "3) Push para Maria (válido)",
                new Notification(maria, "Nova nota", "Sua nota foi publicada.", ChannelType.PUSH));
        enviar(service, "4) E-mail para João (endereço inválido)",
                new Notification(joao, "Boas-vindas", "Seja bem-vindo!", ChannelType.EMAIL));
        enviar(service, "5) SMS para João (sem telefone)",
                new Notification(joao, "Aviso", "Teste.", ChannelType.SMS));
        enviar(service, "6) Push para João (token inválido)",
                new Notification(joao, "Aviso", "Teste.", ChannelType.PUSH));

        System.out.println("=== Métricas (Observer) ===");
        System.out.print(metrics.summary());
    }

    private static void enviar(NotificationService service, String titulo, Notification n) {
        System.out.println(titulo);
        service.dispatch(n);
        System.out.println();
    }
}
