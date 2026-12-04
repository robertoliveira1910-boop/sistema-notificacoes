package br.unicatolica.notificacoes.factory;

import br.unicatolica.notificacoes.channel.NotificationChannel;
import br.unicatolica.notificacoes.domain.ChannelType;
import br.unicatolica.notificacoes.domain.DeliveryResult;
import br.unicatolica.notificacoes.domain.Notification;
import br.unicatolica.notificacoes.exception.DeliveryException;

import java.util.Objects;

/**
 * Creator do padrão Factory Method.
 *
 * <p>{@link #send(Notification)} contém o fluxo de envio, que é igual para todos os
 * canais, e delega às subclasses apenas a decisão de <em>qual</em> canal instanciar,
 * por meio do método fábrica {@link #createChannel()}.</p>
 */
public abstract class NotificationSender {

    /** Tipo de canal que esta fábrica atende. */
    public abstract ChannelType getChannelType();

    /** Factory Method: cada subclasse decide qual {@link NotificationChannel} criar. */
    protected abstract NotificationChannel createChannel();

    /** Fluxo comum de envio (não pode ser sobrescrito). */
    public final DeliveryResult send(Notification notification) {
        Objects.requireNonNull(notification, "notification");

        if (notification.getChannelType() != getChannelType()) {
            String reason = "Notificação de %s enviada ao remetente de %s".formatted(
                    notification.getChannelType().getLabel(), getChannelType().getLabel());
            return DeliveryResult.failure(notification, reason);
        }

        NotificationChannel channel = createChannel();
        try {
            channel.deliver(notification);
            return DeliveryResult.success(notification,
                    "Entregue via " + channel.getType().getLabel());
        } catch (DeliveryException e) {
            return DeliveryResult.failure(notification, e.getMessage());
        }
    }
}
