"""
Analisador Sintático preditivo LL(1) para a linguagem C++ simplificada.

Este módulo integra a tabela gerada em ``ll1.py`` e executa o algoritmo de
parsing com pilha, produzindo uma árvore sintática correspondente à derivação
LL(1).
"""

from __future__ import annotations

from typing import List, Optional

from lexer import Lexer, Token, TokenType
from ll1 import EPSILON, LL1Analyzer, Symbol


class SyntaxError(Exception):
    """Erro sintático com contexto de linha e coluna."""

    def __init__(self, message: str, token: Token):
        self.message = message
        self.token = token
        super().__init__(f"Erro sintático na linha {token.line}, coluna {token.column}: {message}")


class ParseTreeNode:
    """Nó simples para representar a árvore de derivação LL(1)."""

    def __init__(self, symbol: Symbol) -> None:
        self.symbol = symbol
        self.token: Optional[Token] = None
        self.children: List["ParseTreeNode"] = []


class Parser:
    """Executa o parsing preditivo com base na tabela LL(1)."""

    def __init__(self, tokens: List[Token], analyzer: Optional[LL1Analyzer] = None) -> None:
        self.tokens = tokens
        self.analyzer = analyzer or LL1Analyzer()

    def parse(self) -> Optional[ParseTreeNode]:
        try:
            return self._predictive_parse()
        except SyntaxError as error:
            print(f"ERRO DE SINTAXE: {error}")
            return None

    def _predictive_parse(self) -> ParseTreeNode:
        stack: List[tuple[Symbol, Optional[ParseTreeNode]]] = [
            (TokenType.EOF, None),
            (self.analyzer.start_symbol, ParseTreeNode(self.analyzer.start_symbol)),
        ]
        root = stack[-1][1]
        assert root is not None  # Garantia para o mypy/linters

        index = 0
        while stack:
            symbol, node = stack.pop()
            current_token = self.tokens[index]

            if symbol == EPSILON:
                if node is not None:
                    node.children.append(ParseTreeNode(EPSILON))
                continue

            if isinstance(symbol, TokenType):
                if current_token.type != symbol:
                    expected = symbol.name
                    found = current_token.type.name
                    raise SyntaxError(
                        f"Esperado token {expected}, encontrado {found}", current_token
                    )
                if node is not None:
                    node.token = current_token
                index += 1
                continue

            production = self.analyzer.get_production(symbol, current_token.type)
            if production is None:
                expected_tokens = self._expected_tokens_for(symbol)
                esperado = ", ".join(expected_tokens) if expected_tokens else "entrada válida"
                raise SyntaxError(
                    f"Token inesperado {current_token.type.name} (esperado: {esperado})",
                    current_token,
                )

            if node is None:
                node = ParseTreeNode(symbol)

            child_nodes: List[tuple[Symbol, ParseTreeNode]] = []
            for prod_symbol in production:
                if prod_symbol == EPSILON:
                    epsilon_node = ParseTreeNode(EPSILON)
                    node.children.append(epsilon_node)
                    continue
                child_node = ParseTreeNode(prod_symbol)
                node.children.append(child_node)
                child_nodes.append((prod_symbol, child_node))

            for child_symbol, child_node in reversed(child_nodes):
                stack.append((child_symbol, child_node))

        if index != len(self.tokens):
            token = self.tokens[index]
            raise SyntaxError("Tokens residuais após parsing", token)

        return root

    def _expected_tokens_for(self, non_terminal: str) -> List[str]:
        expected = [
            terminal.name
            for (head, terminal) in self.analyzer.parsing_table.keys()
            if head == non_terminal
        ]
        expected.sort()
        return expected


def print_ast(node: Optional[ParseTreeNode], indent: int = 0) -> None:
    spaces = "  " * indent
    if node is None:
        print(f"{spaces}<vazio>")
        return

    if node.symbol == EPSILON:
        print(f"{spaces}ε")
        return

    if isinstance(node.symbol, TokenType):
        lexeme = node.token.value if node.token and node.token.value else node.symbol.name
        print(f"{spaces}{node.symbol.name}: {lexeme}")
    else:
        print(f"{spaces}{node.symbol}")

    for child in node.children:
        print_ast(child, indent + 1)


def main() -> None:
    exemplo_codigo = """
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

        return 0;
    }
    """

    print("ANALISADOR SINTÁTICO LL(1) - C++")
    print("=" * 60)

    lexer = Lexer()
    tokens = lexer.tokenize(exemplo_codigo)
    parser = Parser(tokens)
    parse_tree = parser.parse()

    if parse_tree:
        print("\nÁrvore de derivação:\n")
        print_ast(parse_tree)
    else:
        print("\nFalha na análise sintática.")


if __name__ == "__main__":
    main()