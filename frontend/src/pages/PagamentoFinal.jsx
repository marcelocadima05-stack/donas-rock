import IframePage from "../components/IframePage";

export default function PagamentoFinal() {
  return (
    <IframePage
      src="/pagamento-final.html"
      title="Confirmação do pedido - Rio Carnaval 2027"
      testId="pagamento-final-iframe"
      subtitle="Carregando o resumo do seu pedido"
    />
  );
}
