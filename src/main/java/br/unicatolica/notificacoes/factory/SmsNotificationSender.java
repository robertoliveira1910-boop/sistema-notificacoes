package br.unicatolica.notificacoes.factory;

import br.unicatolica.notificacoes.channel.SmsChannel;
import br.unicatolica.notificacoes.channel.NotificationChannel;
import br.unicatolica.notificacoes.channel.external.SmsGatewayClient;
import br.unicatolica.notificacoes.domain.ChannelType;

/** Creator concreto: produz canais do tipo {@link ChannelType#SMS}. */
public class SmsNotificationSender extends NotificationSender {

    @Override
    public ChannelType getChannelType() {
        return ChannelType.SMS;
    }

    @Override
    protected NotificationChannel createChannel() {
        return new SmsChannel(new SmsGatewayClient());
    }
}
