/* Configuração do frontend. Altere a URL se o servidor rodar em outro endereço. */
window.MAIND_CONFIG = {
  // Servido pelo próprio servidor (local na porta 8000, Docker ou hospedado): mesma origem.
  // Aberto direto do disco ou por outro servidor local (ex.: Live Server): procura a API em 127.0.0.1:8000.
  API_URL: location.protocol === "file:" ||
    (["127.0.0.1", "localhost"].includes(location.hostname) && !["8000", "7860"].includes(location.port))
    ? "http://127.0.0.1:8000" : "",
  // Tempo máximo esperando o servidor começar a responder antes de usar o modo demonstração
  TIMEOUT_MS: 15000,
};
