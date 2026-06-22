# Padrao de Projeto Bridge

## 1. Titulo

- Padrao de Projeto Bridge
- Separando abstracoes de implementacoes

## 2. Problema

- Um sistema precisa gerar relatorios.
- Cada relatorio pode ter varios formatos.
- Cada formato pode ser usado com varios tipos de relatorio.
- Sem Bridge, o numero de classes cresce muito.

## 3. Exemplo do problema

- `RelatorioVendasPDF`
- `RelatorioVendasHTML`
- `RelatorioEstoquePDF`
- `RelatorioEstoqueHTML`

Cada nova combinacao entre tipo e formato exigiria uma nova classe.

## 4. Ideia do Bridge

    - Separar duas hierarquias independentes.
    - Formato do relatorio: PDF, HTML, CSV.
    - Conteudo do relatorio: vendas, estoque, financeiro.
    - A abstracao recebe uma implementacao por composicao.
    - O tipo do relatorio controla o fluxo de exportacao.
    - O formato concreto decide como abrir, montar e salvar o arquivo.

## 5. Diagrama

```mermaid
classDiagram
    direction LR

    class FormatoRelatorio {
        <<interface>>
        +abrir()
        +titulo(texto)
        +subtitulo(texto)
        +paragrafo(texto)
        +tabela(dados)
        +rodape(texto)
        +salvar(caminho_base)
        +extensao()
    }

    class FormatoPDF {
        -linhas: list[str]
        +abrir()
        +titulo(texto)
        +subtitulo(texto)
        +paragrafo(texto)
        +tabela(dados)
        +rodape(texto)
        +salvar(caminho_base)
        +extensao()
        -montar_pdf()
        -escrever_documento(objetos)
        -escapar_texto(texto)
    }

    class FormatoHTML {
        -partes: list[str]
        +abrir()
        +titulo(texto)
        +subtitulo(texto)
        +paragrafo(texto)
        +tabela(dados)
        +rodape(texto)
        +salvar(caminho_base)
        +extensao()
    }

    class FormatoCSV {
        -linhas: list[str]
        +abrir()
        +titulo(texto)
        +subtitulo(texto)
        +paragrafo(texto)
        +tabela(dados)
        +rodape(texto)
        +salvar(caminho_base)
        +extensao()
    }

    class TipoRelatorio {
        <<abstract>>
        -formato: FormatoRelatorio
        +exportar(pasta_saida)
        +nome_arquivo()
        +obter_titulo()
        +montar_conteudo()
    }

    class RelatorioVendas {
        +obter_titulo()
        +montar_conteudo()
    }

    class RelatorioEstoque {
        +obter_titulo()
        +montar_conteudo()
    }

    class RelatorioFinanceiro {
        +obter_titulo()
        +montar_conteudo()
    }

    RelatorioVendas --|> TipoRelatorio
    RelatorioEstoque --|> TipoRelatorio
    RelatorioFinanceiro --|> TipoRelatorio

    TipoRelatorio o--> FormatoRelatorio : usa

    FormatoPDF ..|> FormatoRelatorio
    FormatoHTML ..|> FormatoRelatorio
    FormatoCSV ..|> FormatoRelatorio
```

## 6. Codigo Python

O exemplo usa:

- `FormatoRelatorio`: interface da implementacao.
- `FormatoPDF`, `FormatoHTML`, `FormatoCSV`: formatos concretos.
- `TipoRelatorio`: abstracao que recebe um formato.
- `RelatorioVendas`, `RelatorioEstoque`, `RelatorioFinanceiro`: tipos concretos.
- `exportar()`: metodo da abstracao que coordena o processo.
- `salvar()`: metodo do formato concreto que grava o arquivo final.

Exemplo:

```python
pasta_saida = Path("saida")

vendas_pdf = RelatorioVendas(FormatoPDF())
vendas_pdf.exportar(pasta_saida)

financeiro_csv = RelatorioFinanceiro(FormatoCSV())
financeiro_csv.exportar(pasta_saida)
```

## 7. Beneficios

- Menos acoplamento.
- Mais flexibilidade.
- Novos formatos podem ser adicionados sem alterar os tipos de relatorio.
- Novos tipos podem ser adicionados sem alterar os formatos.
- Evita multiplicacao de classes.

## 8. Conclusao

Bridge e util quando duas dimensoes variam independentemente.

Neste exemplo:

- Uma dimensao e o formato do relatorio.
- A outra dimensao e o conteudo do relatorio.
