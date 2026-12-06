# Registro de Uso de IA (Claude)

Este documento registra, em ordem cronológica, como o **Claude** foi utilizado durante o desenvolvimento deste projeto.

---

## Sessão 1 — Configuração de Docker e Organização do Projeto

### 1. Levantamento de pendências ("o que falta fazer")
* **Ferramenta:** Claude
* **O que foi pedido:** Análise do estado atual do projeto para listar o que ainda precisava ser feito.
* **O que a IA fez:** Leu a estrutura do repositório e organizou uma lista simples com as tarefas pendentes e os próximos passos.
* **Revisão humana:** O autor revisou a lista para definir as prioridades do que seria executado primeiro.

### 2. Revisão do Dockerfile
* **Ferramenta:** Claude
* **O que foi pedido:** Verificação do arquivo `Dockerfile` para encontrar problemas, melhorias de organização ou falhas na criação da imagem.
* **O que a IA fez:** Analisou as instruções do arquivo e apontou ajustes necessários para a imagem funcionar corretamente.
* **Revisão humana:** As sugestões foram conferidas e aplicadas no arquivo pelo autor.

### 3. Resolução de erro no `docker run`
* **Ferramenta:** Claude
* **O que foi pedido:** Ajuda para entender e corrigir uma mensagem de erro que apareceu ao tentar rodar o contêiner com `docker run`.
* **O que a IA fez:** Explicou o motivo da falha em linguagem simples e mostrou como corrigir o comando e a configuração do contêiner.
* **Revisão humana:** O autor testou a solução no terminal e confirmou que o contêiner subiu sem erros.

### 4. Remoção do `ENTRYPOINT`
* **Ferramenta:** Claude
* **O que foi pedido:** Orientação sobre como remover a instrução `ENTRYPOINT` do `Dockerfile` sem quebrar a execução do projeto.
* **O que a IA fez:** Explicou o impacto da remoção e mostrou como ajustar a inicialização do contêiner usando `CMD` ou comandos diretos.
* **Revisão humana:** O autor removeu o `ENTRYPOINT`, reconstruiu a imagem e validou o comportamento esperado.

### 5. Apoio nos 2 commits realizados
* **Ferramenta:** Claude
* **O que foi pedido:** Ajuda para organizar as alterações feitas e escrever mensagens claras para os commits no Git.
* **O que a IA fez:** Sugeriu a divisão das mudanças em 2 commits lógicos e redigiu mensagens curtas descrevendo o que foi alterado em cada etapa.
* **Revisão humana:** O autor conferiu os arquivos alterados (`git diff`), ajustou as mensagens e executou os 2 commits no repositório.
