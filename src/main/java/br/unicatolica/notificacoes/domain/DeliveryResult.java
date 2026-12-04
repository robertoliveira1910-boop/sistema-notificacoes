package br.unicatolica.notificacoes.domain;

import java.time.Instant;
import java.util.UUID;

/** Resultado imutável de uma tentativa de entrega. */
public final class DeliveryResult {

    private final UUID notificationId;
    private final ChannelType channelType;
    private final DeliveryStatus status;
    private final String detail;
    private final Instant timestamp;

    private DeliveryResult(UUID notificationId, ChannelType channelType, DeliveryStatus status, String detail) {
        this.notificationId = notificationId;
        this.channelType = channelType;
        this.status = status;
        this.detail = detail;
        this.timestamp = Instant.now();
    }

    public static DeliveryResult success(Notification n, String detail) {
        return new DeliveryResult(n.getId(), n.getChannelType(), DeliveryStatus.SENT, detail);
    }

    public static DeliveryResult failure(Notification n, String detail) {
        return new DeliveryResult(n.getId(), n.getChannelType(), DeliveryStatus.FAILED, detail);
    }

    public boolean isSuccess() {
        return status == DeliveryStatus.SENT;
    }

    public UUID getNotificationId() {
        return notificationId;
    }

    public ChannelType getChannelType() {
        return channelType;
    }

    public DeliveryStatus getStatus() {
        return status;
    }

    public String getDetail() {
        return detail;
    }

    public Instant getTimestamp() {
        return timestamp;
    }
}
