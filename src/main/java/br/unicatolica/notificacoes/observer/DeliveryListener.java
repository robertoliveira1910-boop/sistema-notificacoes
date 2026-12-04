package br.unicatolica.notificacoes.observer;

import br.unicatolica.notificacoes.domain.DeliveryResult;

/** Observer: reage a cada resultado de entrega publicado pelo serviço. */
public interface DeliveryListener {

    void onDelivery(DeliveryResult result);
}
