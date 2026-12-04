package br.unicatolica.notificacoes.observer;

import br.unicatolica.notificacoes.domain.DeliveryResult;

/** Observer concreto: registra cada entrega no console (auditoria). */
public class ConsoleAuditListener implements DeliveryListener {

    @Override
    public void onDelivery(DeliveryResult r) {
        String id = r.getNotificationId().toString().substring(0, 8);
        System.out.printf("   [AUDITORIA] #%s | %-6s | %-6s | %s%n",
                id, r.getChannelType().getLabel(), r.getStatus(), r.getDetail());
    }
}
