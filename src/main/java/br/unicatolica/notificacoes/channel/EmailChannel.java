package br.unicatolica.notificacoes.channel;

import br.unicatolica.notificacoes.channel.external.SmtpClient;
import br.unicatolica.notificacoes.domain.ChannelType;
import br.unicatolica.notificacoes.domain.Notification;
import br.unicatolica.notificacoes.exception.DeliveryException;

/** Adapter: traduz {@link NotificationChannel} para a API do {@link SmtpClient}. */
public class EmailChannel implements NotificationChannel {

    private static final int SMTP_OK = 250;

    private final SmtpClient smtpClient;

    public EmailChannel(SmtpClient smtpClient) {
        this.smtpClient = smtpClient;
    }

    @Override
    public ChannelType getType() {
        return ChannelType.EMAIL;
    }

    @Override
    public void deliver(Notification n) throws DeliveryException {
        String email = n.getRecipient().email();
        if (email == null || email.isBlank()) {
            throw new DeliveryException("Destinatário sem e-mail cadastrado");
        }
        int code = smtpClient.sendMail(email, n.getSubject(), n.getMessage());
        if (code != SMTP_OK) {
            throw new DeliveryException("Servidor SMTP recusou a mensagem (código " + code + ")");
        }
    }
}
