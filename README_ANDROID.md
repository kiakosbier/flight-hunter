# Flight Hunter — instalação e ativação pelo Android

## O que esta versão faz
- PWA responsivo, instalável na tela inicial do Android depois de publicado em HTTPS.
- Backend FastAPI integrado à API Ignav para pesquisar tarifas de ida e volta, companhias, trechos e escalas.
- Pesquisa por destino IATA ou por região, com datas flexíveis amostradas, duração de viagem, orçamento e número de adultos.
- Histórico local no banco do backend e cadastro/listagem/pausa de alertas.

## Antes de usar: obter a chave Ignav
1. Crie uma conta em https://ignav.com/ e confirme o e-mail.
2. No painel, copie a API key. Não a envie no chat e não a coloque no frontend.
3. O plano anunciado inclui 1.000 requisições bem-sucedidas gratuitas, uma única vez (não é uma franquia mensal). Depois, a página de preços informa US$ 2 por 1.000 requisições bem-sucedidas. Verifique os termos e preços atuais antes de ativar.

## Implantação
1. Envie a pasta do projeto para um repositório privado no GitHub usando o navegador do Android.
2. Implante o backend em um serviço compatível com Docker (o arquivo `backend/render.yaml` é uma referência para Render).
3. Configure no servidor: `IGNAV_API_KEY`, `APP_MARKET=BR`, `APP_CURRENCY=BRL`, `CORS_ORIGINS`, `API_KEY` e `DATABASE_URL`. A chave Ignav deve ficar somente no servidor.
4. Publique a pasta `frontend/` em hospedagem estática HTTPS.
5. No app, informe a URL HTTPS do backend e a chave de acesso configurada no servidor.
6. Faça uma pesquisa de teste com GRU e uma rota/datas conhecidas.

## Limitações importantes
- Este ZIP ainda não está hospedado nem validado contra uma conta Ignav real. É necessário configurar a chave e fazer uma pesquisa real de teste.
- A Ignav informa cobertura de milhares de aeroportos e mais de 80 mercados; isso não significa todos os aeroportos/companhias ou todas as combinações de voos.
- A pesquisa de preços pode reutilizar resultados por até 30 minutos. Preços e disponibilidade mudam; confirme no link de compra antes de pagar.
- A busca por qualquer destino usa a lista de aeroportos selecionada em `backend/app/airports.py`, não todos os aeroportos do mundo.
- Datas são amostradas para limitar o número de chamadas. Para proteger a franquia, o pacote limita por padrão cada busca ampla a até 10 destinos e 3 datas amostradas (até 30 consultas); uma rota específica usa menos chamadas.
- O código grava alertas, mas ainda não possui trabalhador agendado que os monitore continuamente nem notificações push/Telegram. Criar um alerta não significa que ele já está sendo monitorado.
- O SQLite em hospedagem com disco efêmero pode perder dados; para produção, configure PostgreSQL em `DATABASE_URL`.
- O Flight Hunter não vende nem emite passagens. Os links de compra e a confirmação final devem ser verificados com a companhia ou agência.

## Variáveis de ambiente
Consulte `backend/.env.example`. Nunca publique chaves em repositórios públicos ou no código do navegador.
