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
---

## Sessão 2 — Diagrama de Arquitetura e Documentação do Planejamento

### 6. Geração da imagem do diagrama de arquitetura
* **Ferramenta:** Claude
* **O que foi pedido:** Transformar o código Mermaid do fluxograma da arquitetura em imagem.
* **O que a IA fez:** Renderizou o diagrama em PNG e SVG. Trocou para o layout ELK do Mermaid, porque o layout padrão deixava as setas cruzadas e difíceis de ler.
* **Revisão humana:** O autor conferiu a imagem e notou que alguns blocos estavam sem ligação.

### 7. Correção das ligações do diagrama
* **Ferramenta:** Claude
* **O que foi pedido:** Corrigir as setas que faltavam no diagrama.
* **O que a IA fez:** Adicionou as ligações `pipeline.py → wordcount.py`, `wordcount.csv → pipeline_summary.json` e `Glue Job local → Glue Job nuvem`, ajustou o texto do bloco do pipeline e gerou a imagem e o arquivo `.mmd` de novo.
* **Revisão humana:** O autor conferiu se as novas ligações correspondem ao que o código faz.

### 8. Rascunho das seções 5, 6 e 7 do planejamento
* **Ferramenta:** Claude
* **O que foi pedido:** Conteúdo para as seções Arquitetura, Riscos e Cronograma.
* **O que a IA fez:** Escreveu a descrição da arquitetura, uma tabela de riscos (impacto, probabilidade e mitigação) e um cronograma por etapas, e gerou versões em PNG da tabela de riscos e do cronograma em formato Gantt.
* **Revisão humana:** O autor escolheu o que usar no documento e adaptou ao enunciado da prova.

### 9. Correção do link da imagem no Markdown
* **Ferramenta:** Claude
* **O que foi pedido:** Ajuda porque a imagem não aparecia no documento.
* **O que a IA fez:** Explicou a sintaxe `![texto](caminho)` e o caminho relativo, e identificou pelo print do VS Code que a imagem estava numa pasta duplicada (`docs/docs/img`). Passou os comandos para mover o arquivo para `docs/img`.
* **Revisão humana:** O autor moveu o arquivo, corrigiu o link no `planejamento.md` e verificou a imagem na pré-visualização.

### 10. Envio das alterações para o GitHub
* **Ferramenta:** Claude
* **O que foi pedido:** Comandos para mandar as alterações para o Git.
* **O que a IA fez:** Passou os comandos `git add`, `git commit` e `git push` e alertou para conferir o `git status` antes, por causa de outros arquivos modificados.
* **Revisão humana:** O autor conferiu os arquivos com `git status` e fez o commit e o push.
