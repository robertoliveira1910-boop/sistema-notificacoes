package br.unicatolica.notificacoes.channel.external;

/**
 * Gateway de SMS simulado (biblioteca de terceiros).
 * API própria: devolve boolean e limita o texto a 160 caracteres.
 */
public class SmsGatewayClient {

    public static final int MAX_LENGTH = 160;

    public boolean postMessage(String phoneNumber, String text) {
        System.out.printf("   [SMS-GATEWAY] Número: %s | Texto: %s%n", phoneNumber, text);
        return phoneNumber.matches("\\d{10,13}") && text.length() <= MAX_LENGTH;
    }
}
