package br.unicatolica.notificacoes;

import br.unicatolica.notificacoes.domain.ChannelType;
import br.unicatolica.notificacoes.domain.DeliveryResult;
import br.unicatolica.notificacoes.domain.Notification;
import br.unicatolica.notificacoes.domain.Recipient;
import br.unicatolica.notificacoes.factory.EmailNotificationSender;
import br.unicatolica.notificacoes.factory.PushNotificationSender;
import br.unicatolica.notificacoes.factory.SmsNotificationSender;
import br.unicatolica.notificacoes.observer.MetricsListener;
import br.unicatolica.notificacoes.service.NotificationService;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.util.ArrayList;
import java.util.List;

/**
 * Testes automatizados sem dependências externas (executados por scripts/build.*).
 * Retornam código de saída diferente de zero se algum teste falhar.
 */
public class NotificationSystemTest {

    private static int passed = 0;
    private static final List<String> failures = new ArrayList<>();

    private static final Recipient MARIA =
            new Recipient("Maria", "maria@email.com", "88999990000", "TOKEN-123");

    public static void main(String[] args) {
        // Silencia a saída dos SDKs simulados durante os testes.
        PrintStream original = System.out;
        System.setOut(new PrintStream(new ByteArrayOutputStream()));

        run("email valido e entregue", NotificationSystemTest::emailValido);
        run("email invalido e recusado pelo SMTP", NotificationSystemTest::emailInvalido);
        run("email sem endereco falha", NotificationSystemTest::emailSemEndereco);
        run("sms valido e entregue", NotificationSystemTest::smsValido);
        run("sms acima de 160 caracteres falha", NotificationSystemTest::smsLongo);
        run("push valido e entregue", NotificationSystemTest::pushValido);
        run("push com token invalido falha", NotificationSystemTest::pushTokenInvalido);
        run("sender recusa notificacao de outro canal", NotificationSystemTest::canalIncompativel);
        run("servico falha para canal nao registrado", NotificationSystemTest::canalNaoRegistrado);
        run("observer recebe cada resultado", NotificationSystemTest::observerRecebe);
        run("unsubscribe interrompe as notificacoes", NotificationSystemTest::observerCancelado);
        run("metricas contam por canal", NotificationSystemTest::metricas);

        System.setOut(original);
        System.out.printf("Testes: %d passaram, %d falharam%n", passed, failures.size());
        failures.forEach(f -> System.out.println("  FALHA: " + f));
        System.exit(failures.isEmpty() ? 0 : 1);
    }

    // ---------- cenarios ----------

    private static void emailValido() {
        DeliveryResult r = new EmailNotificationSender().send(nova(MARIA, ChannelType.EMAIL, "ok"));
        check(r.isSuccess(), "esperava sucesso");
    }

    private static void emailInvalido() {
        Recipient r = new Recipient("X", "sem-arroba", null, null);
        DeliveryResult res = new EmailNotificationSender().send(nova(r, ChannelType.EMAIL, "ok"));
        check(!res.isSuccess(), "esperava falha");
        check(res.getDetail().contains("550"), "detalhe deveria citar o codigo 550");
    }

    private static void emailSemEndereco() {
        Recipient r = new Recipient("X", null, null, null);
        check(!new EmailNotificationSender().send(nova(r, ChannelType.EMAIL, "ok")).isSuccess(), "esperava falha");
    }

    private static void smsValido() {
        check(new SmsNotificationSender().send(nova(MARIA, ChannelType.SMS, "ok")).isSuccess(), "esperava sucesso");
    }

    private static void smsLongo() {
        String texto = "a".repeat(161);
        check(!new SmsNotificationSender().send(nova(MARIA, ChannelType.SMS, texto)).isSuccess(), "esperava falha");
    }

    private static void pushValido() {
        check(new PushNotificationSender().send(nova(MARIA, ChannelType.PUSH, "ok")).isSuccess(), "esperava sucesso");
    }

    private static void pushTokenInvalido() {
        Recipient r = new Recipient("X", null, null, "INVALID-1");
        check(!new PushNotificationSender().send(nova(r, ChannelType.PUSH, "ok")).isSuccess(), "esperava falha");
    }

    private static void canalIncompativel() {
        DeliveryResult r = new SmsNotificationSender().send(nova(MARIA, ChannelType.EMAIL, "ok"));
        check(!r.isSuccess(), "esperava falha");
    }

    private static void canalNaoRegistrado() {
        NotificationService service = new NotificationService();
        DeliveryResult r = service.dispatch(nova(MARIA, ChannelType.EMAIL, "ok"));
        check(!r.isSuccess() && r.getDetail().contains("não configurado"), "esperava canal nao configurado");
    }

    private static void observerRecebe() {
        NotificationService service = servicoCompleto();
        List<DeliveryResult> recebidos = new ArrayList<>();
        service.subscribe(recebidos::add);
        service.dispatch(nova(MARIA, ChannelType.EMAIL, "a"));
        service.dispatch(nova(MARIA, ChannelType.SMS, "b"));
        check(recebidos.size() == 2, "esperava 2 resultados, veio " + recebidos.size());
    }

    private static void observerCancelado() {
        NotificationService service = servicoCompleto();
        List<DeliveryResult> recebidos = new ArrayList<>();
        br.unicatolica.notificacoes.observer.DeliveryListener l = recebidos::add;
        service.subscribe(l);
        service.dispatch(nova(MARIA, ChannelType.EMAIL, "a"));
        service.unsubscribe(l);
        service.dispatch(nova(MARIA, ChannelType.EMAIL, "b"));
        check(recebidos.size() == 1, "esperava 1 resultado, veio " + recebidos.size());
    }

    private static void metricas() {
        NotificationService service = servicoCompleto();
        MetricsListener m = new MetricsListener();
        service.subscribe(m);
        Recipient ruim = new Recipient("X", "sem-arroba", null, null);
        service.dispatch(nova(MARIA, ChannelType.EMAIL, "a"));
        service.dispatch(nova(MARIA, ChannelType.EMAIL, "b"));
        service.dispatch(nova(ruim, ChannelType.EMAIL, "c"));
        check(m.getSent(ChannelType.EMAIL) == 2, "enviadas EMAIL");
        check(m.getFailed(ChannelType.EMAIL) == 1, "falhas EMAIL");
        check(m.getSent(ChannelType.SMS) == 0, "enviadas SMS");
    }

    // ---------- utilitarios ----------

    private static NotificationService servicoCompleto() {
        NotificationService s = new NotificationService();
        s.registerSender(new EmailNotificationSender());
        s.registerSender(new SmsNotificationSender());
        s.registerSender(new PushNotificationSender());
        return s;
    }

    private static Notification nova(Recipient r, ChannelType type, String msg) {
        return new Notification(r, "Assunto", msg, type);
    }

    private static void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }

    private static void run(String name, Runnable test) {
        try {
            test.run();
            passed++;
        } catch (Throwable t) {
            failures.add(name + " -> " + t);
        }
    }
}
