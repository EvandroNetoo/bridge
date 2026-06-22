from abc import ABC, abstractmethod
from pathlib import Path
from html import escape

LinhaRelatorio = dict[str, object]


class FormatoRelatorio(ABC):
    """Implementador: sabe como escrever cada parte do relatório."""

    @abstractmethod
    def abrir(self) -> None:
        pass

    @abstractmethod
    def titulo(self, texto: str) -> None:
        pass

    @abstractmethod
    def subtitulo(self, texto: str) -> None:
        pass

    @abstractmethod
    def paragrafo(self, texto: str) -> None:
        pass

    @abstractmethod
    def tabela(self, dados: list[LinhaRelatorio]) -> None:
        pass

    @abstractmethod
    def rodape(self, texto: str) -> None:
        pass

    @abstractmethod
    def salvar(self, caminho_base: Path) -> Path:
        pass

    @abstractmethod
    def extensao(self) -> str:
        pass


class FormatoHTML(FormatoRelatorio):
    def abrir(self) -> None:
        self.partes = [
            "<!doctype html>",
            '<html lang="pt-BR">',
            "<head>",
            '  <meta charset="utf-8">',
            "  <title>Relatorio</title>",
            "</head>",
            "<body>",
        ]

    def titulo(self, texto: str) -> None:
        self.partes.append(f"  <h1>{escape(texto)}</h1>")

    def subtitulo(self, texto: str) -> None:
        self.partes.append(f"  <h2>{escape(texto)}</h2>")

    def paragrafo(self, texto: str) -> None:
        self.partes.append(f"  <p>{escape(texto)}</p>")

    def tabela(self, dados: list[LinhaRelatorio]) -> None:
        if not dados:
            self.partes.append("  <p>Nenhum dado encontrado.</p>")
            return

        colunas = list(dados[0].keys())
        self.partes.append('  <table border="1">')
        self.partes.append("    <thead>")
        self.partes.append(
            "      <tr>" + "".join(f"<th>{escape(str(coluna))}</th>" for coluna in colunas) + "</tr>"
        )
        self.partes.append("    </thead>")
        self.partes.append("    <tbody>")

        for item in dados:
            celulas = "".join(f"<td>{escape(str(item[coluna]))}</td>" for coluna in colunas)
            self.partes.append(f"      <tr>{celulas}</tr>")

        self.partes.append("    </tbody>")
        self.partes.append("  </table>")

    def rodape(self, texto: str) -> None:
        self.partes.append(f"  <footer>{escape(texto)}</footer>")

    def salvar(self, caminho_base: Path) -> Path:
        caminho = caminho_base.with_suffix(".html")
        self.partes.append("</body>")
        self.partes.append("</html>")
        caminho.write_text("\n".join(self.partes), encoding="utf-8")
        return caminho

    def extensao(self) -> str:
        return "html"


class FormatoCSV(FormatoRelatorio):
    def abrir(self) -> None:
        self.linhas: list[str] = []

    def titulo(self, texto: str) -> None:
        self.linhas.append(f"# {texto}")

    def subtitulo(self, texto: str) -> None:
        self.linhas.append(f"## {texto}")

    def paragrafo(self, texto: str) -> None:
        self.linhas.append(f"# {texto}")

    def tabela(self, dados: list[LinhaRelatorio]) -> None:
        if not dados:
            self.linhas.append("# Nenhum dado encontrado")
            return

        colunas = list(dados[0].keys())
        self.linhas.append(",".join(colunas))
        for item in dados:
            self.linhas.append(",".join(str(item[coluna]) for coluna in colunas))

    def rodape(self, texto: str) -> None:
        self.linhas.append(f"# {texto}")

    def salvar(self, caminho_base: Path) -> Path:
        caminho = caminho_base.with_suffix(".csv")
        caminho.write_text("\n".join(self.linhas), encoding="utf-8")
        return caminho

    def extensao(self) -> str:
        return "csv"


class FormatoPDF(FormatoRelatorio):
    def abrir(self) -> None:
        self.linhas: list[str] = []
    def titulo(self, texto: str) -> None:
        self.linhas.append(texto.upper())
        self.linhas.append("=" * len(texto))
        self.linhas.append("")
    def subtitulo(self, texto: str) -> None:
        self.linhas.append(texto)
        self.linhas.append("-" * len(texto))
    def paragrafo(self, texto: str) -> None:
        self.linhas.append(texto)
        self.linhas.append("")

    def tabela(self, dados: list[LinhaRelatorio]) -> None:
        if not dados:
            self.linhas.append("Nenhum dado encontrado.")
            self.linhas.append("")
            return

        for item in dados:
            linha = " | ".join(f"{chave}: {valor}" for chave, valor in item.items())
            self.linhas.append(linha)

        self.linhas.append("")

    def rodape(self, texto: str) -> None:
        self.linhas.append("")
        self.linhas.append(texto)

    def salvar(self, caminho_base: Path) -> Path:
        caminho = caminho_base.with_suffix(".pdf")
        caminho.write_bytes(self._montar_pdf())
        return caminho

    def extensao(self) -> str:
        return "pdf"

    def _montar_pdf(self) -> bytes:
        comandos = ["BT", "/F1 12 Tf", "50 790 Td"]

        for indice, linha in enumerate(self.linhas):
            if indice > 0:
                comandos.append("0 -18 Td")
            comandos.append(f"({self._escapar_texto(linha)}) Tj")

        comandos.append("ET")
        conteudo = "\n".join(comandos).encode("latin-1", errors="replace")

        objetos = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            b"<< /Length " + str(len(conteudo)).encode("ascii") + b" >>\nstream\n" + conteudo + b"\nendstream",
        ]

        return self._escrever_documento(objetos)

    def _escrever_documento(self, objetos: list[bytes]) -> bytes:
        documento = bytearray(b"%PDF-1.4\n")
        offsets = [0]

        for numero, objeto in enumerate(objetos, start=1):
            offsets.append(len(documento))
            documento.extend(f"{numero} 0 obj\n".encode("ascii"))
            documento.extend(objeto)
            documento.extend(b"\nendobj\n")

        inicio_xref = len(documento)
        documento.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
        documento.extend(b"0000000000 65535 f \n")

        for offset in offsets[1:]:
            documento.extend(f"{offset:010d} 00000 n \n".encode("ascii"))

        documento.extend(
            f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\n"
            f"startxref\n{inicio_xref}\n%%EOF\n".encode("ascii")
        )

        return bytes(documento)

    def _escapar_texto(self, texto: str) -> str:
        return texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


class TipoRelatorio(ABC):
    """Abstração: define o que o relatório precisa montar."""

    def __init__(self, formato: FormatoRelatorio) -> None:
        self.formato = formato

    def exportar(self, pasta_saida: Path) -> Path:
        pasta_saida.mkdir(parents=True, exist_ok=True)
        caminho_base = pasta_saida / self.nome_arquivo()

        self.formato.abrir()
        self.formato.titulo(self.obter_titulo())
        self.montar_conteudo()
        self.formato.rodape("Gerado automaticamente pelo sistema")

        return self.formato.salvar(caminho_base)

    def nome_arquivo(self) -> str:
        return self.obter_titulo().lower().replace(" ", "_")

    @abstractmethod
    def obter_titulo(self) -> str:
        pass

    @abstractmethod
    def montar_conteudo(self) -> None:
        pass


class RelatorioVendas(TipoRelatorio):
    def obter_titulo(self) -> str:
        return "Relatorio de Vendas"

    def montar_conteudo(self) -> None:
        self.formato.subtitulo("Resumo")
        self.formato.paragrafo("Vendas realizadas no periodo analisado.")

        dados = [
            {"produto": "Notebook", "quantidade": 4, "total": 12000.00},
            {"produto": "Mouse", "quantidade": 10, "total": 750.00},
        ]

        self.formato.subtitulo("Itens vendidos")
        self.formato.tabela(dados)

        total_geral = sum(item["total"] for item in dados)
        self.formato.paragrafo(f"Total geral: R$ {total_geral:,.2f}")


class RelatorioEstoque(TipoRelatorio):
    def obter_titulo(self) -> str:
        return "Relatorio de Estoque"

    def montar_conteudo(self) -> None:
        self.formato.subtitulo("Produtos abaixo do ideal")
        self.formato.paragrafo("Itens que precisam de reposicao.")

        dados = [
            {"item": "Teclado", "disponivel": 18, "minimo": 5},
            {"item": "Monitor", "disponivel": 7, "minimo": 3},
        ]

        self.formato.tabela(dados)
        self.formato.paragrafo("Revisar os itens com baixo estoque.")


class RelatorioFinanceiro(TipoRelatorio):
    def obter_titulo(self) -> str:
        return "Relatorio Financeiro"

    def montar_conteudo(self) -> None:
        self.formato.subtitulo("Fluxo consolidado")
        self.formato.paragrafo("Visao resumida das principais categorias financeiras.")

        dados = [
            {"categoria": "Receita", "valor": 38500.00},
            {"categoria": "Despesa", "valor": 22100.00},
        ]

        self.formato.tabela(dados)

        saldo = 38500.00 - 22100.00
        self.formato.paragrafo(f"Saldo: R$ {saldo:,.2f}")

def demonstrar(relatorio: TipoRelatorio, pasta_saida: Path) -> None:
    arquivo = relatorio.exportar(pasta_saida)
    print(f"Arquivo gerado: {arquivo}")


if __name__ == "__main__":
    pasta_saida = Path("saida")

    relatorios = [
        RelatorioVendas(FormatoPDF()),
        RelatorioEstoque(FormatoHTML()),
        RelatorioFinanceiro(FormatoCSV()),
    ]

    for relatorio in relatorios:
        demonstrar(relatorio, pasta_saida)

