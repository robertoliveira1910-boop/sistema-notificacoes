package br.unicatolica.notificacoes.observer;

import br.unicatolica.notificacoes.domain.ChannelType;
import br.unicatolica.notificacoes.domain.DeliveryResult;

import java.util.EnumMap;
import java.util.Map;

/** Observer concreto: contabiliza envios com sucesso e falhas por canal. */
public class MetricsListener implements DeliveryListener {

    private final Map<ChannelType, Integer> sent = new EnumMap<>(ChannelType.class);
    private final Map<ChannelType, Integer> failed = new EnumMap<>(ChannelType.class);

    @Override
    public void onDelivery(DeliveryResult r) {
        (r.isSuccess() ? sent : failed).merge(r.getChannelType(), 1, Integer::sum);
    }

    public int getSent(ChannelType type) {
        return sent.getOrDefault(type, 0);
    }

    public int getFailed(ChannelType type) {
        return failed.getOrDefault(type, 0);
    }

    public String summary() {
        StringBuilder sb = new StringBuilder();
        for (ChannelType t : ChannelType.values()) {
            sb.append(String.format("   %-6s -> enviadas: %d | falhas: %d%n", t.getLabel(), getSent(t), getFailed(t)));
        }
        return sb.toString();
    }
}
