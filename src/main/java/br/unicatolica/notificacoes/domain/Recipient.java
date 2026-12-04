package br.unicatolica.notificacoes.domain;

/**
 * Destinatário de uma notificação. Cada canal usa apenas o dado de contato
 * que lhe interessa (e-mail, telefone ou token do dispositivo); os demais
 * podem ser nulos.
 */
public record Recipient(String name, String email, String phone, String deviceToken) {
}
