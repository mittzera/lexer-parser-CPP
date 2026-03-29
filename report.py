"""
Geração de relatório HTML para as análises léxica, LL(1) e SLR(1).

O relatório inclui tokens, conjuntos FIRST/FOLLOW, tabela preditiva LL(1),
registro das transformações gramaticais, tabelas SLR e a árvore de derivação
obtida a partir do código analisado.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import List, Tuple

from lexer import Lexer, LexicalError, Token, TokenType
from ll1 import EPSILON, LL1Analyzer, Symbol
from parser import Parser, ParseTreeNode, SyntaxError
from slr import SLRAnalyzer


def _token_rows(tokens: List[Token]) -> str:
    rows: List[str] = []
    for token in tokens:
        lexeme = token.value or ""
        if token.type == TokenType.EOF:
            lexeme = "<EOF>"
        rows.append(
            f"<tr><td>{token.type.name}</td><td>{lexeme}</td><td>{token.line}</td><td>{token.column}</td></tr>"
        )
    return "\n".join(rows)


def _set_section(title: str, data: List[Tuple[str, List[str]]]) -> str:
    sections: List[str] = [f"<h2>{title}</h2>"]
    for name, items in data:
        items_html = ", ".join(items) if items else "&lt;vazio&gt;"
        sections.append(f"<div class='set'><span class='set-name'>{name}</span>: {items_html}</div>")
    return "\n".join(sections)


def _table_section(analyzer: LL1Analyzer) -> str:
    parts: List[str] = ["<h2>Tabela LL(1)</h2>"]
    grouped = {}
    for (non_terminal, terminal), production in analyzer.parsing_table.items():
        grouped.setdefault(non_terminal, []).append((terminal.name, production))

    for non_terminal in sorted(grouped):
        parts.append(f"<h3>{non_terminal}</h3>")
        parts.append("<table><thead><tr><th>Terminal</th><th>Produção</th></tr></thead><tbody>")
        for terminal, production in sorted(grouped[non_terminal], key=lambda item: item[0]):
            prod_text = " ".join(
                symbol.name if isinstance(symbol, TokenType) else symbol for symbol in production
            )
            parts.append(f"<tr><td>{terminal}</td><td>{prod_text}</td></tr>")
        parts.append("</tbody></table>")
    return "\n".join(parts)


def _ll1_summary_section(analyzer: LL1Analyzer) -> str:
    stats = (
        f"<div class=\"summary-grid\">"
        f"<div class=\"summary-card\"><strong>Não-terminais</strong><p>{len(analyzer.non_terminals)}</p></div>"
        f"<div class=\"summary-card\"><strong>Terminais</strong><p>{len(analyzer.terminals)}</p></div>"
        f"<div class=\"summary-card\"><strong>Entradas LL(1)</strong><p>{len(analyzer.parsing_table)}</p></div>"
        "</div>"
    )

    if analyzer.conflicts:
        status = (
            "<p class=\"status status-fail\">✗ A tabela LL(1) apresenta conflitos."
            " Consulte a lista abaixo.</p>"
        )
        conflict_items = "".join(f"<li>{conflict}</li>" for conflict in analyzer.conflicts)
        conflicts_section = f"<details open><summary>Conflitos LL(1)</summary><ul>{conflict_items}</ul></details>"
    else:
        status = "<p class=\"status status-ok\">✓ A gramática satisfaz a propriedade LL(1).</p>"
        conflicts_section = "<p>Não foram encontrados conflitos na tabela preditiva.</p>"

    checklist = (
        "<ul class=\"checklist\">"
        "<li>Gramática sem recursão à esquerda garantida pelo transformador.</li>"
        "<li>Gramática fatorada para escolhas determinísticas.</li>"
        "<li>Conjuntos FIRST/FOLLOW disjuntos para produções alternativas.</li>"
        "</ul>"
    )

    return "".join(["<h2>Resumo LL(1)</h2>", stats, status, conflicts_section, checklist])


def _grammar_steps_section(analyzer: LL1Analyzer) -> str:
    parts: List[str] = ["<h2>Transformações da Gramática</h2>"]
    for step in analyzer.steps:
        grammar_text = analyzer.transformer.format_grammar(step.grammar)
        parts.append(f"<h3>{step.title}</h3>")
        parts.append(f"<p>{step.description}</p>")
        parts.append(f"<pre>{grammar_text}</pre>")
    return "\n".join(parts)


def _format_production_for_html(production: Tuple[Symbol, ...]) -> str:
    if not production:
        return EPSILON
    return " ".join(symbol.name if isinstance(symbol, TokenType) else str(symbol) for symbol in production)


def _slr_tables_section(slr: SLRAnalyzer) -> str:
    terminals = slr.terminals
    non_terminals = [nt for nt in slr.non_terminals if nt not in {slr.augmented_start}]
    states = slr.canonical_collection()

    action_rows = ["<h3>Tabela ACTION</h3>"]
    header = "<tr><th>Estado</th>" + "".join(f"<th>{terminal.name}</th>" for terminal in terminals) + "</tr>"
    action_rows.append(f"<table><thead>{header}</thead><tbody>")
    for state_id, _ in enumerate(states):
        cells = [f"<td>{state_id}</td>"]
        for terminal in terminals:
            entry = slr.action.get((state_id, terminal))
            if entry:
                kind, payload = entry
                if kind == "shift":
                    value = f"s{payload}"
                elif kind == "reduce":
                    head, body = payload
                    value = f"r {head} → {_format_production_for_html(body)}"
                else:
                    value = "acc"
            else:
                value = ""
            cells.append(f"<td>{value}</td>")
        action_rows.append("<tr>" + "".join(cells) + "</tr>")
    action_rows.append("</tbody></table>")

    goto_rows = ["<h3>Tabela GOTO</h3>"]
    goto_header = "<tr><th>Estado</th>" + "".join(f"<th>{nt}</th>" for nt in non_terminals) + "</tr>"
    goto_rows.append(f"<table><thead>{goto_header}</thead><tbody>")
    for state_id, _ in enumerate(states):
        cells = [f"<td>{state_id}</td>"]
        for nt in non_terminals:
            target = slr.goto.get((state_id, nt))
            cells.append(f"<td>{target if target is not None else ''}</td>")
        goto_rows.append("<tr>" + "".join(cells) + "</tr>")
    goto_rows.append("</tbody></table>")

    states_section = ["<h3>Coleção Canônica LR(0)</h3>"]
    for idx, state in enumerate(states):
        lines = []
        for item in state:
            before_dot = " ".join(
                symbol.name if isinstance(symbol, TokenType) else str(symbol)
                for symbol in item.production[: item.dot]
            )
            after_dot = " ".join(
                symbol.name if isinstance(symbol, TokenType) else str(symbol)
                for symbol in item.production[item.dot :]
            )
            representation = f"{item.head} → {before_dot} · {after_dot}".strip()
            lines.append(representation)
        content = "<br/>".join(lines)
        states_section.append(f"<details><summary>I{idx}</summary><p>{content}</p></details>")

    summary = (
        f"<p><strong>Estados:</strong> {len(states)} | "
        f"<strong>Conflitos:</strong> {len(slr.conflicts)}</p>"
    )

    return "".join([summary] + action_rows + goto_rows + states_section)


def _slr_summary_section(slr: SLRAnalyzer) -> str:
    states = slr.canonical_collection()
    cards = (
        f"<div class=\"summary-grid\">"
        f"<div class=\"summary-card\"><strong>Estados LR(0)</strong><p>{len(states)}</p></div>"
        f"<div class=\"summary-card\"><strong>Terminais</strong><p>{len(slr.terminals)}</p></div>"
        f"<div class=\"summary-card\"><strong>Não-terminais</strong><p>{len(slr.non_terminals)}</p></div>"
        "</div>"
    )

    if slr.conflicts:
        status = (
            "<p class=\"status status-fail\">✗ Conflitos SLR(1) detectados.</p>"
            "<details open><summary>Conflitos</summary><ul>"
            + "".join(f"<li>{conflict}</li>" for conflict in slr.conflicts)
            + "</ul></details>"
        )
    else:
        status = "<p class=\"status status-ok\">✓ Nenhum conflito SLR(1) encontrado.</p>"

    return "".join(["<h3>Resumo SLR(1)</h3>", cards, status])


def _tree_to_html(node: ParseTreeNode) -> str:
    label: str
    if isinstance(node.symbol, TokenType):
        lexeme = node.token.value if node.token and node.token.value else node.symbol.name
        label = f"{node.symbol.name}: {lexeme}"
    else:
        label = str(node.symbol)

    children_html = "".join(_tree_to_html(child) for child in node.children)
    return f"<li><span>{label}</span><ul>{children_html}</ul></li>"


def _build_styles() -> str:
    return """
    body { font-family: Arial, sans-serif; margin: 2rem; background: #f7f9fc; color: #1f2933; }
    h1 { text-align: center; }
    h2 { margin-top: 2rem; border-bottom: 2px solid #1f2933; padding-bottom: 0.3rem; }
    h3 { margin-top: 1rem; }
    table { width: 100%; border-collapse: collapse; margin: 1rem 0; background: #fff; }
    th, td { border: 1px solid #d2d6dc; padding: 0.5rem 0.8rem; text-align: left; }
    th { background: #e4e7eb; }
    .set { margin: 0.3rem 0; }
    .set-name { font-weight: bold; }
    ul { list-style: none; padding-left: 1.2rem; }
    li { margin: 0.2rem 0; }
    span { display: inline-block; padding: 0.15rem 0.4rem; background: #e5f4ff; border-radius: 4px; }
    .tree { background: #fff; padding: 1rem; border: 1px solid #d2d6dc; border-radius: 6px; }
    .tokens-table { max-height: 25rem; overflow-y: auto; }
    .summary-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin: 1rem 0; }
    .summary-card { background: #fff; border: 1px solid #d2d6dc; border-radius: 6px; padding: 0.8rem; text-align: center; }
    .summary-card p { margin: 0.5rem 0 0; font-size: 1.3rem; font-weight: bold; }
    .status { margin: 0.5rem 0; }
    .status-ok { color: #047857; font-weight: bold; }
    .status-fail { color: #b91c1c; font-weight: bold; }
    .checklist { list-style: disc; padding-left: 1.5rem; }
    .checklist li { margin: 0.3rem 0; }
    details { margin: 0.5rem 0; }
    summary { cursor: pointer; }
    """


def generate_html_report(source_code: str, output_path: Path) -> Path:
    analyzer = LL1Analyzer()
    lexer = Lexer()

    try:
        tokens = lexer.tokenize(source_code)
    except LexicalError as error:
        raise RuntimeError(f"Erro léxico: {error}") from error

    parser = Parser(tokens, analyzer)
    try:
        parse_tree = parser.parse()
    except SyntaxError as error:
        raise RuntimeError(f"Erro sintático: {error}") from error

    if parse_tree is None:
        raise RuntimeError("Falha na análise sintática; árvore não gerada")

    slr_analyzer = SLRAnalyzer(analyzer)
    try:
        slr_analyzer.parse(tokens)
        slr_status = "✓ Parsing SLR(1) concluído"
    except SyntaxError as error:
        slr_status = f"✗ Erro SLR(1): {error}"

    first_sets = [
        (nt, sorted({symbol.name if isinstance(symbol, TokenType) else symbol for symbol in analyzer.first[nt] if symbol != EPSILON}))
        for nt in sorted(analyzer.non_terminals)
    ]
    follow_sets = [
        (nt, sorted(token.name for token in analyzer.follow[nt]))
        for nt in sorted(analyzer.non_terminals)
    ]

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    html = f"""
<!DOCTYPE html>
<html lang="pt-br">
<head>
<meta charset="utf-8" />
<title>Relatório LL(1)</title>
<style>
{_build_styles()}
</style>
</head>
<body>
<h1>Analisador LL(1) - Relatório</h1>
<p>Gerado em {timestamp}</p>

<h2>Código analisado</h2>
<pre>{source_code}</pre>

<h2>Tokens</h2>
<div class="tokens-table">
<table>
<thead><tr><th>Token</th><th>Lexema</th><th>Linha</th><th>Coluna</th></tr></thead>
<tbody>
{_token_rows(tokens)}
</tbody>
</table>
</div>

{_set_section("Conjuntos FIRST", first_sets)}
{_set_section("Conjuntos FOLLOW", follow_sets)}

{_table_section(analyzer)}

{_ll1_summary_section(analyzer)}

{_grammar_steps_section(analyzer)}

<h2>Analisador SLR(1)</h2>
<p>{slr_status}</p>
{_slr_summary_section(slr_analyzer)}
{_slr_tables_section(slr_analyzer)}

<h2>Árvore de derivação</h2>
<div class="tree">
<ul>
{_tree_to_html(parse_tree)}
</ul>
</div>

</body>
</html>
"""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return output_path


def main() -> None:
    sample_code = """
#include <iostream>

int main() {
    double media = 12.5;
    int contador = 0;

    for (int i = 0; i < 3; ++i) {
        contador = contador + i;
    }

    if (contador >= 3 && media > 10.0) {
        std::cout << "Ativo";
    } else {
        std::cout << "Inativo";
    }

    while (contador > 0) {
        --contador;
    }

    return contador;
}
"""

    output_file = Path("relatorios") / "relatorio_ll1.html"
    report_path = generate_html_report(sample_code, output_file)
    print(f"Relatório gerado em {report_path.resolve()}")


if __name__ == "__main__":
    main()
