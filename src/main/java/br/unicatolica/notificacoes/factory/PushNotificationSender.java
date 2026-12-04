package br.unicatolica.notificacoes.factory;

import br.unicatolica.notificacoes.channel.PushChannel;
import br.unicatolica.notificacoes.channel.NotificationChannel;
import br.unicatolica.notificacoes.channel.external.PushProviderClient;
import br.unicatolica.notificacoes.domain.ChannelType;

/** Creator concreto: produz canais do tipo {@link ChannelType#PUSH}. */
public class PushNotificationSender extends NotificationSender {

    @Override
    public ChannelType getChannelType() {
        return ChannelType.PUSH;
    }

    @Override
    protected NotificationChannel createChannel() {
        return new PushChannel(new PushProviderClient());
    }
}
