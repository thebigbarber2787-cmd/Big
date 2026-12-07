import anthropic
from dotenv import load_dotenv
from tools import FERRAMENTAS, EXECUTORES
from voz import falar, ouvir

load_dotenv()
cliente = anthropic.Anthropic()
MODELO = "claude-haiku-5-5"

SISTEMA = (
    "Você é o Jarvis, um assistente que trabalha no computador do usuário. "
    "Responda sempre em português, de forma curta e natural, pois sua resposta "
    "será lida em voz alta. Use as ferramentas quando precisar agir."
)

historico = []


def confirmar(comando: str) -> bool:
    """Pergunta por voz antes de executar um comando no terminal."""
    falar(f"Vou executar: {comando}. Posso continuar? Diga sim ou não.")
    resposta = ouvir(tempo_limite=5) or ""
    return "sim" in resposta.lower()


def conversar(mensagem: str) -> str:
    historico.append({"role": "user", "content": mensagem})

    while True:
        resposta = cliente.messages.create(
            model=MODELO,
            max_tokens=2048,
            system=SISTEMA,
            tools=FERRAMENTAS,
            messages=historico,
        )
        historico.append({"role": "assistant", "content": resposta.content})

        if resposta.stop_reason != "tool_use":
            return "".join(b.text for b in resposta.content if b.type == "text")

        resultados = []
        for bloco in resposta.content:
            if bloco.type != "tool_use":
                continue

            if bloco.name == "executar_comando" and not confirmar(
                bloco.input["comando"]
            ):
                resultados.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": bloco.id,
                        "content": "O usuário cancelou esta execução.",
                    }
                )
                continue

            print(f"  [executando {bloco.name}: {bloco.input}]")
            try:
                saida = EXECUTORES[bloco.name](**bloco.input)
            except Exception as e:
                saida = f"Erro: {e}"

            resultados.append(
                {
                    "type": "tool_result",
                    "tool_use_id": bloco.id,
                    "content": str(saida)[:10000],
                }
            )

        historico.append({"role": "user", "content": resultados})


if __name__ == "__main__":
    falar("Jarvis online. Como posso ajudar?")
    print("Jarvis online. Fale algo. Diga 'tchau' para encerrar.")

    while True:
        print("\nOuvindo...")
        entrada = ouvir()
        if not entrada:
            continue

        print(f"Você: {entrada}")

        if any(p in entrada.lower() for p in ("tchau", "sair", "encerrar")):
            falar("Até logo.")
            break

        resposta = conversar(entrada)
        print(f"Jarvis: {resposta}")
        falar(resposta)
