package br.unicatolica.notificacoes.channel.external;

/**
 * Cliente SMTP simulado (biblioteca de terceiros).
 * API própria: devolve um código de status numérico (250 = aceito).
 */
public class SmtpClient {

    public int sendMail(String to, String subject, String body) {
        System.out.printf("   [SMTP] Para: %s | Assunto: %s%n", to, subject);
        return to.contains("@") ? 250 : 550;
    }
}
