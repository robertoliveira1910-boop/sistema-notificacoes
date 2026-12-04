package br.unicatolica.notificacoes.channel.external;

import java.util.Map;

/**
 * Provedor de push simulado (biblioteca de terceiros).
 * API própria: não devolve nada e lança exceção não verificada em caso de erro.
 */
public class PushProviderClient {

    public void pushToDevice(String token, Map<String, String> payload) {
        System.out.printf("   [PUSH-PROVIDER] Token: %s | Payload: %s%n", token, payload);
        if (token.isBlank() || token.startsWith("INVALID")) {
            throw new IllegalArgumentException("Token de dispositivo inválido");
        }
    }
}
