package br.unicatolica.notificacoes.channel;

import br.unicatolica.notificacoes.channel.external.PushProviderClient;
import br.unicatolica.notificacoes.domain.ChannelType;
import br.unicatolica.notificacoes.domain.Notification;
import br.unicatolica.notificacoes.exception.DeliveryException;

import java.util.Map;

/** Adapter: traduz {@link NotificationChannel} para a API do {@link PushProviderClient}. */
public class PushChannel implements NotificationChannel {

    private final PushProviderClient provider;

    public PushChannel(PushProviderClient provider) {
        this.provider = provider;
    }

    @Override
    public ChannelType getType() {
        return ChannelType.PUSH;
    }

    @Override
    public void deliver(Notification n) throws DeliveryException {
        String token = n.getRecipient().deviceToken();
        if (token == null || token.isBlank()) {
            throw new DeliveryException("Destinatário sem dispositivo registrado");
        }
        try {
            provider.pushToDevice(token, Map.of("title", n.getSubject(), "body", n.getMessage()));
        } catch (IllegalArgumentException e) {
            throw new DeliveryException("Provedor de push recusou a mensagem: " + e.getMessage(), e);
        }
    }
}
