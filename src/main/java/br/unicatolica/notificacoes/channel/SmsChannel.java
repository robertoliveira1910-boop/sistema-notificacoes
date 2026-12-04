package br.unicatolica.notificacoes.channel;

import br.unicatolica.notificacoes.channel.external.SmsGatewayClient;
import br.unicatolica.notificacoes.domain.ChannelType;
import br.unicatolica.notificacoes.domain.Notification;
import br.unicatolica.notificacoes.exception.DeliveryException;

/** Adapter: traduz {@link NotificationChannel} para a API do {@link SmsGatewayClient}. */
public class SmsChannel implements NotificationChannel {

    private final SmsGatewayClient gateway;

    public SmsChannel(SmsGatewayClient gateway) {
        this.gateway = gateway;
    }

    @Override
    public ChannelType getType() {
        return ChannelType.SMS;
    }

    @Override
    public void deliver(Notification n) throws DeliveryException {
        String phone = n.getRecipient().phone();
        if (phone == null || phone.isBlank()) {
            throw new DeliveryException("Destinatário sem telefone cadastrado");
        }
        if (!gateway.postMessage(phone, n.getMessage())) {
            throw new DeliveryException("Gateway recusou o SMS (número inválido ou texto acima de "
                    + SmsGatewayClient.MAX_LENGTH + " caracteres)");
        }
    }
}
