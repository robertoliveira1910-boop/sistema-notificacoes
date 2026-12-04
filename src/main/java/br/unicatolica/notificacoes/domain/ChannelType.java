package br.unicatolica.notificacoes.domain;

/** Canais de entrega suportados pelo sistema de notificações. */
public enum ChannelType {
    EMAIL("E-mail"),
    SMS("SMS"),
    PUSH("Push");

    private final String label;

    ChannelType(String label) {
        this.label = label;
    }

    public String getLabel() {
        return label;
    }
}
