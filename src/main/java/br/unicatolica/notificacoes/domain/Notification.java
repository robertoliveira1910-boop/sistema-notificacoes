package br.unicatolica.notificacoes.domain;

import java.time.Instant;
import java.util.Objects;
import java.util.UUID;

/** Mensagem a ser entregue a um destinatário por um canal específico. */
public final class Notification {

    private final UUID id;
    private final Recipient recipient;
    private final String subject;
    private final String message;
    private final ChannelType channelType;
    private final Instant createdAt;

    public Notification(Recipient recipient, String subject, String message, ChannelType channelType) {
        this.id = UUID.randomUUID();
        this.recipient = Objects.requireNonNull(recipient, "recipient");
        this.subject = Objects.requireNonNull(subject, "subject");
        this.message = Objects.requireNonNull(message, "message");
        this.channelType = Objects.requireNonNull(channelType, "channelType");
        this.createdAt = Instant.now();
    }

    public UUID getId() {
        return id;
    }

    public Recipient getRecipient() {
        return recipient;
    }

    public String getSubject() {
        return subject;
    }

    public String getMessage() {
        return message;
    }

    public ChannelType getChannelType() {
        return channelType;
    }

    public Instant getCreatedAt() {
        return createdAt;
    }
}
