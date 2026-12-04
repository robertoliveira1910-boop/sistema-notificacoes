package br.unicatolica.notificacoes.service;

import br.unicatolica.notificacoes.domain.ChannelType;
import br.unicatolica.notificacoes.domain.DeliveryResult;
import br.unicatolica.notificacoes.domain.Notification;
import br.unicatolica.notificacoes.factory.NotificationSender;
import br.unicatolica.notificacoes.observer.DeliveryListener;

import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Ponto de entrada do sistema.
 *
 * <p>Escolhe o {@link NotificationSender} pelo tipo de canal (sem {@code if/else} ou
 * {@code switch}) e, como Subject do padrão Observer, avisa os ouvintes a cada resultado.</p>
 */
public class NotificationService {

    private final Map<ChannelType, NotificationSender> senders = new EnumMap<>(ChannelType.class);
    private final List<DeliveryListener> listeners = new CopyOnWriteArrayList<>();

    public void registerSender(NotificationSender sender) {
        senders.put(sender.getChannelType(), sender);
    }

    public void subscribe(DeliveryListener listener) {
        listeners.add(listener);
    }

    public void unsubscribe(DeliveryListener listener) {
        listeners.remove(listener);
    }

    public DeliveryResult dispatch(Notification notification) {
        NotificationSender sender = senders.get(notification.getChannelType());
        DeliveryResult result = (sender == null)
                ? DeliveryResult.failure(notification,
                        "Canal não configurado: " + notification.getChannelType().getLabel())
                : sender.send(notification);
        publish(result);
        return result;
    }

    private void publish(DeliveryResult result) {
        for (DeliveryListener listener : listeners) {
            listener.onDelivery(result);
        }
    }
}
