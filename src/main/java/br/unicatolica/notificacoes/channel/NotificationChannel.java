package br.unicatolica.notificacoes.channel;

import br.unicatolica.notificacoes.domain.ChannelType;
import br.unicatolica.notificacoes.domain.Notification;
import br.unicatolica.notificacoes.exception.DeliveryException;

/**
 * Interface alvo (Target do Adapter e Product do Factory Method).
 * Todo canal de entrega, independentemente da biblioteca por trás, expõe este contrato.
 */
public interface NotificationChannel {

    ChannelType getType();

    void deliver(Notification notification) throws DeliveryException;
}
