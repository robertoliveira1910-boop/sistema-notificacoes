package br.unicatolica.notificacoes.factory;

import br.unicatolica.notificacoes.channel.EmailChannel;
import br.unicatolica.notificacoes.channel.NotificationChannel;
import br.unicatolica.notificacoes.channel.external.SmtpClient;
import br.unicatolica.notificacoes.domain.ChannelType;

/** Creator concreto: produz canais do tipo {@link ChannelType#EMAIL}. */
public class EmailNotificationSender extends NotificationSender {

    @Override
    public ChannelType getChannelType() {
        return ChannelType.EMAIL;
    }

    @Override
    protected NotificationChannel createChannel() {
        return new EmailChannel(new SmtpClient());
    }
}
